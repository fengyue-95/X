# 多 Agent 任务控制台设计文档

**日期：** 2026-03-24

**目标：** 构建一个面向任务执行的多 Agent 平台，整体体验接近 Manus 的最小可用版本，支持“先研究、再执行、再自检”的复合任务闭环，并以 Web 控制台作为唯一用户入口。

## 1. 设计结论

本项目首个子项目定义为 `多 Agent 执行内核 MVP`，范围聚焦为一个可以实际运行的通用型任务执行底座，而不是一次性做完整分布式智能体平台。

MVP 的核心结论如下：

- 产品入口采用 `Web 控制台 + API/WebSocket`，不提供 CLI 作为产品入口。
- 后端技术栈采用 `Python`，前端采用 `React + TypeScript`。
- 部署形态采用 `单机单服务 orchestrator`，但内部代码边界按未来可拆分为本地 worker 或远程 worker 设计。
- 系统采用 `模块化单体` 架构，分为 `Control Plane / Execution Plane / Intelligence Plane` 三个平面。
- 计划阶段必须生成 `Step DAG`，调度阶段支持 `并行执行`，不采用单线程串行 step 模型。
- 执行恢复基于 `step 级 checkpoint`，而不是基于日志重放。
- 模型层采用统一适配层，首发支持 `OpenAI / DeepSeek / Qwen / Ollama`。
- 模型职责按能力分工：
  - `Ollama` 负责轻量分类、路由、摘要与低成本步骤。
  - `OpenAI / DeepSeek` 负责复杂推理、计划、执行决策与自检。
  - `Qwen` 负责多模态理解，尤其是截图、图片、页面视觉信息。
- 工具层首发内置 `File / Shell / Web / Browser` 四类原生工具。
- 工具体系需要为后续接入 `第三方 MCP` 和 `Skill` 留出清晰边界。
- 多租户模型采用 `多用户 + 多工作区 + Project + Role 隔离`。
- 认证与授权首版采用 `本地账号登录 + 基础 RBAC`，不做 SSO/OIDC。
- 数据层采用：
  - `MySQL` 作为任务主状态库
  - `Redis` 作为协调与缓存层
  - `Qdrant` 作为向量记忆层
  - `Mongo` 作为原始资料仓
  - `Langfuse` 作为日志、trace、prompt/version、实验和 A/B 观测平台
- 系统默认权限模式采用 `平衡型自主权限`：
  - 低风险操作自动执行
  - 高风险操作进入审批流
- API 流式输出主协议采用 `WebSocket`，不采用 SSE 作为主实时协议。
- 首版评估体系采用 `简化版`，优先实现基础可用和可观察，不做复杂评测平台。
- 所有手写业务代码和测试代码都必须包含 `详细中文注释`。

建议的具体技术栈如下：

- 后端：`FastAPI + Pydantic v2 + asyncio`
- 数据访问：`SQLAlchemy + Alembic`
- 前端：`React + TypeScript + Vite`
- 实时通信：`WebSocket`
- 浏览器自动化：`Playwright`

## 2. 问题定义

目标系统不是一个普通聊天机器人，也不是一个简单工作流引擎，而是一个可调度、可恢复、可审批、可观察的多 Agent 任务控制台。

用户希望这个系统具备以下能力：

- 能接收一个高层任务目标，并自动完成研究、规划、执行、自检。
- 能把复杂任务拆解成可并行的 DAG 节点。
- 能通过文件、Shell、Web、Browser 等工具真实完成任务。
- 能根据任务类型动态选择不同模型与能力。
- 能在执行过程中实时看到搜索结果、浏览器过程、模型输出和工具日志。
- 能在高风险动作出现时暂停并要求人工审批。
- 能在服务重启后从最近一次确认完成的 step 继续执行。
- 能面向多用户、多工作区、多项目场景运行。

## 3. 范围与非范围

### 3.1 MVP 范围

MVP 必须覆盖以下能力：

- Web 控制台登录、项目总览、新建任务、任务详情、审批中心
- 基础认证、workspace/project/RBAC
- 任务创建、DAG 规划、并行调度、执行、审批、自检、完成
- WebSocket 实时事件流
- File / Shell / Web / Browser 原生工具
- 多模型适配与按能力路由
- Step 级 checkpoint 与任务恢复
- MySQL / Redis / Qdrant / Mongo / Langfuse 接入
- 搜索结果标签化展示
- 浏览器过程可视化展示

### 3.2 明确不在 MVP 范围内

以下内容明确不纳入首版：

- 分布式 worker 集群
- 企业 SSO / OIDC / OAuth2
- 复杂离线评测平台
- 完整的 MCP 市场或插件管理中心
- 完整的 Skill 管理后台
- 多端产品形态
- 高复杂度 benchmark 管理系统

## 4. 总体架构

系统采用 `模块化单体 + 可拆分执行边界 + 全链路流式输出`。

虽然部署时是单个 Python 服务，但代码结构必须明确拆成三个平面。

### 4.1 Control Plane

职责如下：

- 用户认证与会话管理
- workspace / project / role 权限校验
- 任务创建与运行管理
- DAG 状态推进
- 审批流
- checkpoint 提交与恢复
- 记忆编排
- Langfuse trace 协调
- WebSocket 会话与事件分发

该平面只负责“决定做什么、记录做到哪一步、决定能不能继续”，不直接执行高风险动作。

### 4.2 Execution Plane

职责如下：

- Tool Runtime
- Sandbox Adapter
- Browser Session Runtime
- 文件、命令、Web、浏览器等真实动作执行

Execution Plane 只做真实动作，不持有任务主状态真相。

### 4.3 Intelligence Plane

职责如下：

- Router
- Planner
- Researcher
- Executor
- Critic
- Model Routing Policy
- Prompt Template 管理入口

Intelligence Plane 不直接操作底层系统和数据库，而是通过 Control Plane 与 Execution Plane 协作。

### 4.4 全链路事件模型

系统内部维护统一 `Run Event Bus`。所有执行过程都必须先转成标准事件，再推送给前端页面与观测层。

实时事件至少包括：

- 任务状态变化
- Step 状态变化
- 模型流式输出
- 工具日志
- 搜索结果事件
- 浏览器事件
- 审批请求
- 产物创建
- 错误与告警
- 最终结果事件

### 4.5 推荐实现技术栈

为保证首版实现简单、清晰、可维护，推荐固定如下技术选型：

- 后端框架使用 `FastAPI`
- 数据模型校验使用 `Pydantic v2`
- 并发运行时使用 `asyncio`
- MySQL ORM 与迁移使用 `SQLAlchemy + Alembic`
- 前端应用使用 `React + TypeScript + Vite`
- 浏览器执行能力使用 `Playwright`
- WebSocket 作为前后端唯一实时协议

如果未来需要做更复杂的服务拆分，可以在不推翻当前选型的前提下继续演进。

## 5. 任务模型与 DAG 执行

### 5.1 核心对象

系统使用三层核心对象：

- `Task`
  - 用户视角任务对象
- `Run`
  - 某次实际执行实例
- `RunStep`
  - DAG 中的单个节点

`RunStep` 需要包含至少以下结构：

- step 类型
- 输入上下文
- 依赖 step ID 列表
- 指定 agent 角色
- 需要的工具能力
- 风险等级
- 审批策略
- 当前状态

### 5.2 Planner 输出 Step DAG

Planner 必须输出 DAG，而不是线性计划。

该 DAG 应支持：

- 并行研究节点
- 并行网页抓取节点
- 多分支结果汇总节点
- Critic 触发后的返工分支
- 审批节点作为显式依赖节点

### 5.3 状态模型

`Task` 状态：

- `created`
- `planning`
- `executing`
- `waiting_approval`
- `paused`
- `succeeded`
- `failed`
- `cancelled`

`RunStep` 状态：

- `pending`
- `ready`
- `running`
- `blocked`
- `completed`
- `failed`
- `skipped`

### 5.4 调度策略

调度阶段不允许“每次只领取一个 step”的串行模型。

调度规则如下：

1. Planner 生成 DAG 并落库。
2. Orchestrator 持续扫描依赖已满足的 step。
3. 所有 `ready` step 都可以进入调度队列。
4. Scheduler 按资源与策略并行派发 step。
5. step 完成后，重新计算其后继节点是否可以解锁。
6. 所有汇聚节点依赖满足后，进入下一阶段。

调度时需要考虑以下约束：

- sandbox 容量
- browser session 容量
- provider 并发限制
- workspace/project 配额
- step 优先级

### 5.5 Checkpoint 与恢复

恢复策略采用 `step 级 checkpoint`。

规则如下：

- step 开始时写入 `step_started`
- step 成功时写入 `step_completed`
- 只有写入 `checkpoint_committed` 后，才视为该 step 已确认完成
- 服务重启后，只重调度未成功提交 checkpoint 的 step
- 已完成节点不重复执行

该设计的核心是：

- 任务恢复依赖结构化状态，而不是依赖日志重放
- Execution Plane 可以继续进化，而不影响恢复语义

## 6. Agent 角色与模型路由

### 6.1 固定角色

MVP 采用固定五类 Agent，而不是允许无限自由生成 Agent。

- `Router`
  - 负责初始分流、任务风险识别、执行策略草案
- `Planner`
  - 负责任务拆解、生成 Step DAG
- `Researcher`
  - 负责检索、网页信息整理、证据汇总、记忆沉淀
- `Executor`
  - 负责驱动工具执行
- `Critic`
  - 负责自检、失败归因、返工建议、结果复核

### 6.2 模型适配层

模型层必须通过统一适配接口暴露能力，首发支持：

- OpenAI
- DeepSeek
- Qwen
- Ollama

适配层至少统一以下内容：

- 文本生成
- 流式输出
- 多模态输入
- 工具调用能力标记
- token 与成本统计
- provider 错误与 fallback 语义

### 6.3 模型职责分工

- `Ollama`
  - 轻量分类、路由、摘要、上下文压缩、低成本步骤
- `OpenAI / DeepSeek`
  - 复杂计划、执行决策、关键推理、自检与失败分析
- `Qwen`
  - 图片、截图、页面视觉理解、多模态分析

### 6.4 路由原则

系统采用 `Role + Capability + Policy` 的路由方式，而不是“某个 Agent 永远绑定某个模型”。

Planner 和 Critic 有明确硬约束：

- `Planner` 和 `Critic` 默认不能使用本地小模型作为唯一决策源
- 只有低风险模式下，才允许小模型独自承担这两个角色
- 原因是 DAG 质量和失败恢复依赖高质量推理，精度优先于成本

## 7. 工具体系、MCP 与 Skill 边界

### 7.1 原生工具

MVP 内置四类原生工具：

- `File Tool`
- `Shell Tool`
- `Web Tool`
- `Browser Tool`

每个工具必须声明：

- tool_name
- capabilities
- risk_level
- input_schema
- output_schema
- stream_event_types
- sandbox_requirements
- approval_policy

### 7.2 沙盒策略

采用双层沙盒策略：

- 开发环境默认使用 `进程级沙盒`
- 生产环境默认使用 `容器级沙盒`

无论底层实现如何变化，Execution Plane 必须对上层提供同一套 `Sandbox Adapter` 接口。

### 7.3 风险与审批

默认权限策略为 `平衡型自主权限`。

低风险动作自动执行，例如：

- 读取文件
- 抓取网页
- 浏览器观察
- 轻量信息整理

高风险动作必须进入审批，例如：

- 写文件
- Shell 修改
- 具有外部副作用的 HTTP 请求
- 浏览器中的提交、删除、发布动作

### 7.4 Browser 边界

Browser 是一等工具，不是普通日志附属品。

每个 Browser step 必须绑定 `session_id`，并产出以下事件：

- 页面打开
- 点击
- 输入
- 页面观察
- 截图
- 视觉分析结果
- 错误事件

Browser 与多模态链路的协作方式为：

1. Browser 产出截图、页面结构或页面片段。
2. 将视觉材料送给 `Qwen` 做理解。
3. Executor 或 Researcher 基于视觉分析继续决策。

### 7.5 MCP 与 Skill 扩展

工具系统需要为后续接入第三方 `MCP` 与 `Skill` 预留边界。

边界定义如下：

- `Tool`
  - 原子动作
- `MCP`
  - 工具来源协议
- `Skill`
  - 可复用的任务策略与执行配方

系统内部统一通过 `Capability Registry` 注册：

- 原生工具能力
- MCP 工具能力
- Skill 元数据

必须坚持以下约束：

- 第三方 MCP 不能绕过平台审批
- 第三方 MCP 不能绕过平台审计
- 第三方 MCP 不能绕过平台沙盒和事件流
- Skill 不能被当作低层原子工具直接替代 Tool Runtime

## 8. 数据层与记忆系统

### 8.1 MySQL

MySQL 是系统主状态真相来源，负责存储：

- users
- workspaces
- projects
- memberships
- roles
- tasks
- runs
- run_steps
- step_edges
- approvals
- checkpoints
- artifacts
- model_invocation_records
- tool_execution_records

### 8.2 Redis

Redis 负责：

- 调度队列
- 锁
- 短期运行态缓存
- 并发令牌
- 去重键

### 8.3 Qdrant

Qdrant 负责向量记忆与召回。

主要保存：

- 历史任务摘要
- 高价值研究片段
- 可复用经验
- 失败案例总结
- 页面知识块

### 8.4 Mongo

Mongo 不进入任务核心状态机，只作为原始资料仓。

主要保存：

- 网页原文
- 浏览器快照
- 截图解析结果
- 长 stdout/stderr
- 模型多模态原始结果
- 中间报告草稿

### 8.5 Langfuse

Langfuse 负责：

- trace/span
- prompt 模板版本
- provider/model 选择记录
- token / 成本 / 延迟
- A/B 实验标签
- 任务趋势观测

Langfuse 负责观测和比较，不负责承载任务主状态真相。

### 8.6 记忆层分类

记忆分为三层：

- `Task Memory`
  - 当前任务短期上下文
- `Workspace Memory`
  - 某 workspace/project 的可复用知识
- `Global System Memory`
  - 平台级经验模板

## 9. 实时协议与前端事件模型

### 9.1 WebSocket 是主实时协议

系统 API 实时通道统一采用 `WebSocket`。

服务端到客户端事件包括：

- task_status_changed
- step_status_changed
- model_stream_chunk
- tool_log_chunk
- search_query_started
- search_result_found
- search_result_tagged
- browser_session_started
- browser_action_performed
- browser_snapshot_created
- approval_requested
- artifact_created
- critic_review_completed
- task_completed
- task_failed

客户端到服务端动作包括：

- subscribe_task
- unsubscribe_task
- approve_action
- reject_action
- pause_task
- resume_task
- cancel_task

### 9.2 事件字段要求

所有关键事件至少需要带以下字段：

- workspace_id
- project_id
- task_id
- run_id
- step_id（有则带）
- event_type
- timestamp

### 9.3 搜索结果与浏览器事件必须产品化展示

系统在执行网络搜索时，页面不能只显示“调用了搜索工具”，必须展示搜索结果本身。

系统在执行浏览器动作时，页面不能只显示文本日志，必须展示浏览器现场信息。

这两个要求属于产品硬约束，不允许在实现中退化成纯日志输出。

## 10. 前端产品设计

### 10.1 产品入口

MVP 取消 CLI，只保留 `Web 控制台` 作为用户入口。

后端保留 API 和 WebSocket，但它们只服务于页面，不再单独强调 CLI 体验。

### 10.2 页面列表

MVP 页面固定为五个：

- 登录页
- 工作区 / 项目总览页
- 新建任务页
- 任务详情页
- 审批中心

### 10.3 视觉方向

前端采用 `任务指挥台` 风格，而不是普通后台表格风。

设计原则如下：

- 使用 `浅底 + 深色信息层` 的层次化视觉，不做纯黑也不做纯白后台
- 主色建议为墨蓝或深青
- 成功态使用绿色
- 风险与审批使用琥珀或赤红
- 字体建议：
  - 中文正文使用 `Noto Sans SC`
  - 标题与数据使用 `Fira Sans`
  - 日志与命令区使用 `Fira Code` 或 `JetBrains Mono`

### 10.4 总览页

总览页应体现“控制塔”感，而不是简单任务列表。

需要展示：

- workspace 切换
- project 切换
- 运行中任务
- 待审批数量
- 最近任务趋势
- 最近失败任务

### 10.5 新建任务页

新建任务页采用任务表单，不采用聊天式输入。

必须支持：

- 任务目标输入
- 约束条件
- 工具范围限制
- 风险级别配置
- project 上下文选择
- 默认策略摘要展示

### 10.6 任务详情页

任务详情页是整个产品的核心页面。

页面采用四区布局：

- 左侧：`DAG 计划图 + Step 列表`
- 中间：`实时执行流`
- 右上：`搜索结果面板`
- 右下：`浏览器面板`

#### 10.6.1 搜索结果面板

搜索结果必须以标签化方式展示，而不是平铺原始列表。

展示要求如下：

- 每次搜索必须显示 query 标签
- 每条结果使用卡片展示
- 每张卡片至少包含：
  - 标题
  - 来源域名
  - 摘要
  - 命中时间
  - 相关性
  - 是否被 Agent 采纳

标签维度建议包括：

- 来源类型：官网 / 社区 / 文档 / 新闻
- 可信度：高 / 中 / 低
- 用途：研究引用 / 执行依据 / 已丢弃
- 状态：已读取 / 已总结 / 已写入记忆

#### 10.6.2 浏览器面板

浏览器面板必须提供可视化现场。

至少展示：

- 当前页面截图或最近快照
- 当前 URL
- 最近动作时间线
- 交互记录
- Qwen 的视觉理解摘要

浏览器面板应支持两种模式：

- `Live`
  - 当前快照与最近动作
- `History`
  - 历史截图时间轴与回放线索

### 10.7 审批中心

审批中心作为独立页面存在，不能只嵌在日志中。

每条审批至少展示：

- 发起人
- task / run / step 标识
- 风险等级
- 将要执行的动作
- 影响范围
- 批准与拒绝按钮

### 10.8 响应式与可访问性要求

页面设计必须同时兼顾桌面端与移动端，不能只按大屏设计。

要求如下：

- 总览页、新建任务页、审批中心必须支持移动端正常使用
- 任务详情页在桌面端使用多栏布局，在移动端退化为分段 tab 或抽屉布局
- 所有图标按钮必须带可访问名称
- 错误状态、审批状态、成功状态不能只靠颜色区分
- 关键信息区域必须满足清晰的对比度要求
- 所有主要交互都必须支持键盘访问
- 流式输出区域需要考虑长内容滚动与焦点管理

## 11. 多租户认证与 RBAC

### 11.1 认证

首版采用本地账号登录。

认证最小闭环包括：

- 用户注册或初始化账号
- 账号密码登录
- access token
- refresh token

### 11.2 多租户对象

首版需要支持以下对象：

- User
- Workspace
- Project
- Membership

### 11.3 角色模型

Workspace 级角色：

- owner
- admin
- member
- viewer

Project 级角色：

- manager
- contributor
- reader

### 11.4 权限原则

所有任务、产物、记忆、WebSocket 订阅、审批动作都必须携带：

- workspace_id
- project_id

任何查询、执行和订阅都必须经过 workspace/project 权限校验。

## 12. 评估体系（简化版）

首版不做复杂评估平台，只做最小可用评估闭环。

### 12.1 计划评估

Planner 生成 DAG 后，做四项基础检查：

- step_count
- dag_valid
- parallel_groups
- approval_coverage

Critic 额外输出一次简单计划复核结论：

- 通过
- 需要重规划
- 高风险

### 12.2 结果评估

优先使用确定性检查：

- 文件是否生成
- 命令是否成功
- 页面是否出现目标元素
- HTTP 是否返回预期字段

在确定性校验不足时，再让 Critic 做简单复核：

- 是否完成目标
- 是否有明显错误
- 是否需要人工复核

### 12.3 Langfuse 观测字段

首版只跟踪核心趋势：

- 使用模型
- 生成 step 数
- 实际执行 step 数
- 成功或失败
- 是否发生人工审批
- Critic 是否判定通过
- 平均耗时

## 13. 工程规范

### 13.1 中文注释硬约束

项目级硬约束如下：

- 所有手写业务代码都必须带 `详细中文注释`
- 所有手写测试代码都必须带 `详细中文注释`

注释需要覆盖以下内容：

- 类和模块职责
- 函数与方法输入输出
- 关键分支为什么这样设计
- 并发调度语义
- 状态机节点含义
- 沙盒边界
- 模型路由原因
- 工具执行副作用
- 失败场景与恢复逻辑

禁止只写“变量赋值”或“调用某方法”这类没有信息密度的注释。

### 13.2 代码边界

工程结构需要遵守以下原则：

- 文件职责单一
- 状态机、调度、工具、模型、权限、页面分别成模块
- 前端页面不允许把大量数据逻辑与 UI 渲染混写在一个超大文件中
- 后端不允许把 orchestrator、tool runtime、auth、WebSocket 全堆到一个文件

### 13.3 抽象与复用硬约束

实现阶段必须主动做合理抽象，禁止为了“先跑通”而大量堆砌一次性胶水代码。

具体要求如下：

- 相同语义的流程控制必须抽到统一组件或服务中，不能在多个页面或多个 handler 中重复拼接
- 相同的数据转换、事件封装、权限判断、错误映射、模型调用包装、工具结果包装，必须沉淀为可复用模块
- 任何跨模块都会重复出现的逻辑，都不能直接内联在接口层或页面层
- API 层只负责协议适配，不能承载核心业务规则
- WebSocket 层只负责连接与事件分发，不能直接写调度逻辑
- 页面组件只负责展示与交互编排，不能直接塞入大段请求编排、状态推进和数据清洗逻辑
- Tool Runtime、Model Adapter、Approval Policy、Memory Access、Event Mapping 必须各自形成独立抽象边界

需要重点避免的胶水代码包括：

- 在路由函数里直接拼接数据库访问、权限校验、调度推进、事件发送
- 在 React 页面文件里直接写大量 fetch、状态归一化、业务决策和视图逻辑混合代码
- 为某个 provider 或某个 tool 写一次性 if/else 分支并散落在多个地方
- 为搜索结果、浏览器结果、审批事件分别写三套风格不同的数据结构转换逻辑

抽象原则不是为了追求形式，而是为了保证：

- 模块边界稳定
- 后续可替换实现
- 同类能力可复用
- 新 provider、新 tool、新页面接入时不需要复制粘贴现有代码

### 13.4 目录与模块放置原则

实现时必须先按职责设计目录，再开始落代码，不允许边写边随意堆文件。

目录设计原则如下：

- 后端按领域能力拆分，而不是按“所有 router 放一起、所有 service 放一起”的粗糙方式堆叠
- 前端按页面域和可复用组件拆分，避免所有组件都塞进一个 components 目录后失控增长
- 与任务执行直接相关的模块应围绕以下边界组织：
  - auth
  - tenancy
  - tasks
  - runs
  - orchestration
  - agents
  - models
  - tools
  - sandbox
  - approvals
  - memory
  - observability
  - realtime
- 页面相关代码应围绕以下边界组织：
  - app shell
  - workspace/project overview
  - task creation
  - task detail
  - approval center
  - shared design system components
- 搜索结果展示、浏览器展示、事件时间线、DAG 展示等高复杂度区域，应优先抽成独立组件族，而不是挤进单个详情页文件
- 共享的数据类型、协议模型、事件模型需要集中定义，避免前后端或页面之间各自维护一份近似结构

目录与模块命名必须体现职责，不允许出现大量 `utils.py`、`helpers.ts`、`common.py` 这类无边界收纳箱，除非其内容确实是稳定且高度通用的基础设施。

## 14. MVP 验收标准

只要以下金路径跑通，即可视为 MVP 成功：

1. 用户登录并进入某个 workspace/project。
2. 用户在 Web 页面创建一个复合任务。
3. 系统通过 Router 与 Planner 生成 Step DAG。
4. Orchestrator 并行执行可运行节点。
5. 执行过程中持续通过 WebSocket 推送实时事件。
6. 页面能实时展示：
   - DAG 状态
   - 模型输出
   - 工具日志
   - 搜索结果标签卡片
   - 浏览器快照与动作
7. 高风险动作触发审批并在审批中心可处理。
8. 任务完成后由 Critic 执行简化版复核。
9. 结果、产物、trace、checkpoint、记忆引用可查询。
10. 服务重启后，未完成任务可从最近 checkpoint 继续。

## 15. 后续演进方向

以下方向明确属于后续演进，而不是首版阻塞项：

- 本地 worker 拆分
- 远程 worker
- 更成熟的 MCP 注册中心
- Skill 管理与治理界面
- 更完整的 benchmark 与评测中心
- 更复杂的实验平台
- 企业级认证接入

## 16. 实施建议

后续实施时，建议分阶段推进：

1. 先落后端核心模型、状态机、调度与存储。
2. 再接多模型适配层与四类原生工具。
3. 再实现 WebSocket 实时协议。
4. 最后实现 Web 控制台页面与可视化交互。

这样能够优先验证最关键的内核能力，同时避免页面先行导致架构反复返工。
