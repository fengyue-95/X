# Chat-First Multi-Agent Control Tower 设计文档

**日期：** 2026-03-24

**目标：** 将当前多 Agent 控制台的产品入口修正为接近 Manus 的 `chat-first` 体验：用户先通过 `邀请码注册 -> 账号登录` 进入系统，登录成功后默认进入聊天式任务页面，在对话流中持续查看计划、搜索结果、浏览器过程、审批卡片和最终结果。

**说明：** 本文档用于覆盖此前“结构化任务表单 + 独立任务详情页”为主入口的前端产品假设。底层执行内核、DAG 调度、审批、恢复、模型适配与工具抽象仍然保留，但前端信息架构和认证入口改为 chat-first。

## 1. 设计结论

本次修正后的核心结论如下：

- 产品入口改为 `登录页`，登录页同时承载 `登录` 与 `注册` 两个操作。
- 注册时必须输入 `邀请码`，邀请码通过后才允许创建账号。
- 登录成功后默认进入 `聊天式会话页面`，而不是总览页或表单页。
- 主交互形态改为：
  - 左侧 `会话列表`
  - 中间 `聊天线程`
  - 底部 `输入框`
  - 右侧 `执行检查器（Run Inspector）`
- 搜索结果、浏览器过程、审批动作与最终结果都应作为聊天线程中的结构化卡片出现，同时在右侧检查器提供高密度细节视图。
- 关系型主库从 `MySQL` 调整为 `PostgreSQL`。
- `PostgreSQL` 保存任务、运行、步骤、审批、恢复基线、会话和消息等 `canonical state`。
- `Mongo` 继续只保存原始资料，如长工具输出、网页原文、截图元数据、模型原始输出。
- `Qdrant` 继续负责向量记忆与检索。
- 新增独立的 `embedding` 配置文件，不与 planner/critic/multimodal/lightweight 模型配置混放。

## 2. 产品流程

### 2.1 首次使用流程

首次使用流程固定如下：

1. 用户打开系统，进入登录页。
2. 用户切换到注册面板。
3. 用户填写：
   - 显示名
   - 邮箱
   - 密码
   - 邀请码
4. 系统校验邀请码是否合法、是否过期、是否达到使用上限。
5. 注册成功后：
   - 写入用户账号
   - 写入邀请码使用记录
   - 更新邀请码使用计数
6. 用户再用刚注册的账号登录。
7. 登录成功后跳转到 `ConversationPage`。

### 2.2 日常使用流程

日常使用流程固定如下：

1. 用户进入登录页并登录。
2. 登录成功后跳到聊天式会话页面。
3. 用户在输入框直接输入任务目标。
4. 系统在当前会话内创建：
   - 一条用户消息
   - 一个 task
   - 一个 run
5. 执行过程中，系统持续向聊天流追加：
   - 计划消息
   - 工具卡片
   - 搜索卡片
   - 浏览器卡片
   - 审批卡片
   - 结果卡片
6. 右侧执行检查器同步展示更细粒度的执行状态：
   - DAG
   - 实时流
   - 搜索结果
   - 浏览器现场
   - 审批
   - 事件流

## 3. 前端信息架构

### 3.1 页面结构

MVP 前端页面收敛为如下 3 类：

- `LoginPage`
  - 登录
  - 注册
  - 邀请码校验
- `ConversationPage`
  - 会话列表
  - 聊天线程
  - 输入框
  - 右侧检查器
- `WorkspaceSelector` 或顶部轻量切换区
  - 用于切换当前 workspace/project

此前实现中的 `OverviewPage / NewTaskPage / ApprovalCenterPage / TaskDetailPage` 不再作为主入口，而是将其能力收拢为：

- `ConversationPage` 主线程中的消息卡片
- `RunInspector` 右侧检查器中的 tab 面板

### 3.2 登录页

登录页采用双栏布局：

- 左侧为产品说明区
  - 系统定位
  - 核心能力标签：`Search / Browser / Approvals / Recovery`
- 右侧为认证卡片
  - 顶部 tab：`登录 / 注册`
  - 登录表单：
    - 邮箱
    - 密码
  - 注册表单：
    - 显示名
    - 邮箱
    - 密码
    - 邀请码

登录页必须支持邀请码即时校验反馈，避免用户提交后才知道邀请码无效。

### 3.3 会话页

会话页采用三栏或二栏半布局：

- 左侧：`ConversationSidebar`
  - 会话列表
  - 新建会话
  - workspace/project 切换
  - 当前用户信息与退出入口
- 中间：`ConversationThread`
  - 用户消息
  - assistant 回复
  - agent 阶段消息
  - 搜索卡片
  - 浏览器卡片
  - 审批卡片
  - 结果卡片
- 底部：`ChatComposer`
  - 文本输入框
  - 附件/图片入口
  - 发送按钮
- 右侧：`RunInspector`
  - `计划`
  - `搜索`
  - `浏览器`
  - `审批`
  - `事件流`

设计原则如下：

- 用户主视角永远是聊天线程。
- 执行细节不应淹没聊天流，而应收纳进右侧检查器。
- 搜索结果和浏览器现场既要在聊天线程中可读，也要在右侧以高密度模式可查。

## 4. 会话与消息模型

### 4.1 会话对象

`conversation` 是产品层主对象，表示一个聊天式任务空间。

它不替代底层 task/run/step，而是作为用户视角的承载层。

### 4.2 消息对象

消息表采用 `conversation_messages`，其核心字段如下：

- `conversation_id`
- `task_id`
- `run_id`
- `role`
- `message_type`
- `content JSONB`
- `status`
- `created_by`
- `created_at`

### 4.3 推荐消息类型

消息类型固定为以下集合：

- `text`
- `plan`
- `tool`
- `search`
- `browser`
- `approval`
- `result`
- `error`

### 4.4 JSONB content 设计原则

`content` 统一使用 `JSONB`，原因如下：

- 不同消息类型结构差异大
- 搜索结果、浏览器快照、审批卡片都天然适合结构化存储
- 可以避免为每种消息额外拆一张表
- PostgreSQL 的 JSONB 足以支撑当前产品阶段

示例：

`text`

```json
{
  "text": "帮我搜索官网并总结 API 能力"
}
```

`search`

```json
{
  "queries": ["官网", "API 文档"],
  "results": [
    {
      "title": "OpenAI API Docs",
      "domain": "platform.openai.com",
      "summary": "官方文档摘要"
    }
  ]
}
```

`browser`

```json
{
  "current_url": "https://example.com",
  "snapshot_ref": "mongo:browser_snapshot:123",
  "latest_actions": ["open homepage", "click docs"]
}
```

`approval`

```json
{
  "approval_id": 101,
  "risk_level": "high",
  "action_summary": "执行 shell 修改项目文件",
  "status": "pending"
}
```

## 5. 底层执行内核与聊天流映射

### 5.1 保留底层执行对象

虽然产品入口改为聊天式，但底层执行对象不变：

- `task`
- `run`
- `run_step`
- `step_edges`
- `approvals`
- `run_checkpoints`

原因如下：

- 这些对象直接承载 DAG、并行调度、暂停恢复、审批和重试
- 它们是执行真相，不应由 UI 表达层替代

### 5.2 会话层与执行层的映射规则

聊天流与执行内核的映射规则如下：

1. 用户在某个会话中发送一条消息。
2. 服务端写入 `conversation_message(role=user, type=text)`。
3. 服务端创建一个 `task`。
4. 服务端创建一个 `run`。
5. 执行过程中，关键事件被转换成新的 `conversation_messages`。
6. 右侧 `RunInspector` 则直接读取或订阅 `run / step / event` 视图。

因此：

- `conversation` 负责产品表达
- `task/run/step` 负责执行状态
- 两者通过 `task_id/run_id` 在消息上进行关联

## 6. 数据存储职责划分

### 6.1 PostgreSQL

`PostgreSQL` 是主状态库，负责保存：

- 用户、邀请码、工作区、项目、成员关系
- 会话、消息
- 任务、运行、步骤、依赖边
- 审批
- checkpoint
- 产物索引

使用 PG 的原因：

- 任务暂停与恢复需要强一致状态
- 审批与状态机天然更适合关系库
- JSONB 已经足够灵活，可以承载结构化消息和 payload

### 6.2 Mongo

`Mongo` 仅负责保存原始资料，不作为主状态库：

- 长工具输出
- 网页原文
- 浏览器快照元数据
- DOM dump
- LLM 原始响应
- 调试 trace 原文

### 6.3 Redis

`Redis` 负责：

- 调度队列
- 锁
- heartbeat
- lease
- 短期缓存

### 6.4 Qdrant

`Qdrant` 负责：

- 工作区记忆
- 历史经验片段
- 搜索摘要 embedding
- 浏览器理解摘要 embedding

### 6.5 Langfuse

`Langfuse` 负责：

- trace
- prompt version
- experiment / A-B
- 模型调用观测

## 7. PostgreSQL 表结构设计

### 7.1 认证与租户

需要以下表：

- `users`
- `invite_codes`
- `invite_code_usages`
- `workspaces`
- `workspace_memberships`
- `projects`
- `user_sessions`

其中：

- 注册必须使用 `invite_codes`
- `invite_code_usages` 用于审计邀请码实际被谁使用
- `user_sessions` 用于 refresh token 会话管理

### 7.2 会话层

需要以下表：

- `conversations`
- `conversation_messages`

设计原则：

- `conversations` 作为产品层会话主对象
- `conversation_messages.content` 使用 `JSONB`
- 会话层不直接替代执行层，只是承接用户视角

### 7.3 执行层

需要以下表：

- `tasks`
- `runs`
- `run_steps`
- `step_edges`
- `approvals`
- `run_checkpoints`
- `artifacts`

设计原则：

- `tasks` 表示用户目标
- `runs` 表示某次执行实例
- `run_steps` 表示 DAG 节点
- `step_edges` 表示节点依赖
- `approvals` 单独成表，避免只靠 step 字段表达审批
- `run_checkpoints` 负责恢复基线
- `artifacts` 只存索引，不存大正文

## 8. 认证接口设计

### 8.1 注册

`POST /api/auth/register`

请求体：

- `email`
- `password`
- `display_name`
- `invite_code`

校验规则：

- 邮箱唯一
- 邀请码存在
- 邀请码状态为 active
- 邀请码未过期
- 邀请码未超最大使用次数

成功后：

- 创建用户
- 写邀请码使用记录
- 更新邀请码使用次数

### 8.2 登录

`POST /api/auth/login`

请求体：

- `email`
- `password`

成功后返回：

- `access_token`
- `refresh_token`
- `user`

### 8.3 当前用户

`GET /api/auth/me`

返回当前登录用户信息。

### 8.4 邀请码校验

`POST /api/auth/invite-codes/verify`

该接口用于注册页即时反馈邀请码状态。

## 9. 会话与任务接口设计

### 9.1 Conversations

需要以下接口：

- `GET /api/conversations`
- `POST /api/conversations`
- `GET /api/conversations/{conversation_id}`
- `GET /api/conversations/{conversation_id}/messages`
- `POST /api/conversations/{conversation_id}/messages`

其中最后一个接口是 chat-first 的关键入口：

- 写 user message
- 创建 task
- 创建 run
- 启动执行

### 9.2 Tasks / Runs

需要以下接口：

- `GET /api/tasks/{task_id}`
- `GET /api/runs/{run_id}`
- `GET /api/runs/{run_id}/steps`
- `POST /api/approvals/{approval_id}/decision`

这些接口主要供右侧检查器与调试面板使用。

## 10. WebSocket 设计

系统继续使用 `WebSocket` 作为主实时协议。

推荐提供两类通道：

- `WS /ws/conversations/{conversation_id}`
  - 主线程消息流
- `WS /ws/runs/{run_id}`
  - 执行检查器实时流

### 10.1 Conversation Stream

负责推送：

- 新消息
- assistant 流式文本
- 搜索卡片
- 浏览器卡片
- 审批卡片
- 结果卡片

### 10.2 Run Stream

负责推送：

- step 状态变化
- DAG 解锁
- tool 事件
- search 事件
- browser 事件
- raw timeline

## 11. 配置文件布局

后端配置目录建议固定为：

- `apps/api/src/control_tower_api/config/app.py`
- `apps/api/src/control_tower_api/config/auth.py`
- `apps/api/src/control_tower_api/config/postgres.py`
- `apps/api/src/control_tower_api/config/redis.py`
- `apps/api/src/control_tower_api/config/mongo.py`
- `apps/api/src/control_tower_api/config/qdrant.py`
- `apps/api/src/control_tower_api/config/models.py`
- `apps/api/src/control_tower_api/config/embeddings.py`
- `apps/api/src/control_tower_api/config/langfuse.py`

如果需要更直观地手工补配置，额外提供样板：

- `config/examples/app.example.toml`
- `config/examples/auth.example.toml`
- `config/examples/postgres.example.toml`
- `config/examples/redis.example.toml`
- `config/examples/mongo.example.toml`
- `config/examples/qdrant.example.toml`
- `config/examples/models.example.toml`
- `config/examples/embeddings.example.toml`
- `config/examples/langfuse.example.toml`

## 12. 模型与 Embedding 配置建议

### 12.1 models.example.toml

建议结构如下：

```toml
[planner]
provider = "openai"
model = "gpt-5"

[critic]
provider = "deepseek"
model = "deepseek-reasoner"

[multimodal]
provider = "qwen"
model = "qwen-vl-max"

[lightweight]
provider = "ollama"
model = "qwen2.5:7b"
```

### 12.2 embeddings.example.toml

建议结构如下：

```toml
provider = "openai"
model = "text-embedding-3-large"
vector_dimension = 3072
batch_size = 32
default_collection = "workspace_memory"
```

如果后续切本地 embedding，可改为：

```toml
provider = "ollama"
model = "bge-m3"
vector_dimension = 1024
batch_size = 16
default_collection = "workspace_memory"
```

## 13. 实现边界建议

### 13.1 优先级

实现顺序建议如下：

1. 登录/注册/邀请码
2. chat-first 页面壳
3. conversations/messages
4. task/run 与聊天流映射
5. 右侧 inspector 接入 DAG / search / browser / approval
6. 配置文件拆分

### 13.2 不在本轮修正范围内

当前不建议在这轮里同时做：

- 分布式 worker
- 完整 MCP 市场
- 复杂 benchmark 平台
- 企业 SSO
- 完整对象存储接入

### 13.3 与旧实现的关系

此前已经实现的底层能力可以保留：

- task/run/step
- realtime event bus
- approvals
- model adapters
- tool runtime
- sandbox
- memory / observability façade

需要重构或收敛的部分主要在前端：

- 总览页不再是主入口
- 新建任务页不再是主入口
- 任务详情页和审批中心收拢为聊天页的一部分
- 前端主路由改成登录页和会话页

## 14. 结论

本次产品方向调整后的 MVP 应以 `chat-first` 作为用户主入口：

- 用户必须通过邀请码注册
- 登录后进入类似 Manus 的对话页
- 对话页中持续展示计划、执行、搜索、浏览器和审批信息
- PostgreSQL 作为主状态库
- Mongo 只存原始资料
- Embedding 配置独立出来，便于后续接 Qdrant 检索链路

该方向能最大程度复用当前已实现的执行内核，同时修正产品体验，使其更符合用户预期的 Manus 风格。
