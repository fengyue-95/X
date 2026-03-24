# Chat-First Control Tower MVP Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将当前多 Agent 控制台改造成 `邀请码注册 -> 登录 -> chat-first 会话页` 的产品入口，并补齐 PostgreSQL 配置、认证/会话/对话模型与最小聊天闭环。

**Architecture:** 保留现有执行内核的 `task/run/step/realtime/tools/models` 抽象，新增 `config`、`auth persistence`、`conversations` 三个后端域，并将前端从“任务表单/详情页”主入口改成 “登录页 + 会话页 + 右侧执行检查器”。 前后端都必须优先抽象复用，避免把聊天流、审批卡片、搜索卡片和浏览器卡片写成页面胶水。

**Tech Stack:** Python, FastAPI, Pydantic v2, SQLAlchemy, Alembic, PostgreSQL, React, TypeScript, Vite, React Router, Vitest

---

## 实施前提

- 本计划严格遵守 spec： [2026-03-24-chat-first-control-tower-design.md](/Users/fengyue/PycharmProjects/X/docs/superpowers/specs/2026-03-24-chat-first-control-tower-design.md)
- 实现过程中必须使用 `@superpowers/test-driven-development`
- 对外声称完成前必须使用 `@superpowers/verification-before-completion`
- 所有手写业务代码与测试代码都必须包含详细中文注释
- 旧的执行内核尽量复用，重点重构认证、配置、conversation 和 chat-first 页面入口

## 文件职责映射

- `apps/api/src/control_tower_api/config/`
  - 拆分 app/auth/postgres/redis/mongo/qdrant/models/embeddings/langfuse 配置
- `apps/api/src/control_tower_api/auth/`
  - 注册、登录、邀请码校验、当前用户、session 管理
- `apps/api/src/control_tower_api/conversations/`
  - conversation/message schema、service、router、事件转消息映射
- `apps/api/src/control_tower_api/tasks/`
  - 保留 task/run 基础服务，并把创建任务与 conversation 消息联动起来
- `apps/api/alembic/versions/`
  - 新增 PostgreSQL 认证与会话层表迁移
- `apps/web/src/features/auth/`
  - 登录/注册双态认证卡片、邀请码校验
- `apps/web/src/features/conversation/`
  - 会话侧边栏、聊天线程、输入框、右侧执行检查器
- `apps/web/src/shared/api/`
  - auth、conversation、realtime 客户端
- `apps/web/src/app/router.tsx`
  - 只保留 login 与 conversation 主路由

## Chunk 1: 配置与 PostgreSQL 基础

### Task 1: 拆分后端配置模块并新增 example 配置文件

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/__init__.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/app.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/auth.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/postgres.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/redis.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/mongo.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/qdrant.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/models.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/embeddings.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/langfuse.py`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/app.example.toml`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/auth.example.toml`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/postgres.example.toml`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/redis.example.toml`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/mongo.example.toml`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/qdrant.example.toml`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/models.example.toml`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/embeddings.example.toml`
- Create: `/Users/fengyue/PycharmProjects/X/config/examples/langfuse.example.toml`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/config/test_config_models.py`

- [ ] **Step 1: 写配置测试，先固定 embeddings 与 postgres 配置模型可构造**

```python
from control_tower_api.config.embeddings import EmbeddingSettings
from control_tower_api.config.postgres import PostgresSettings


def test_embedding_settings_has_expected_defaults() -> None:
    settings = EmbeddingSettings()
    assert settings.default_collection == "workspace_memory"


def test_postgres_settings_exposes_database_fields() -> None:
    settings = PostgresSettings()
    assert settings.port == 5432
```

- [ ] **Step 2: 运行配置测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/config/test_config_models.py -v`
Expected: FAIL with missing module errors

- [ ] **Step 3: 实现最小配置模块与 example 文件**

- [ ] **Step 4: 重新运行配置测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/config/test_config_models.py -v`
Expected: PASS

- [ ] **Step 5: 提交配置拆分**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/config config/examples apps/api/tests/config/test_config_models.py
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add modular backend config files"
```

### Task 2: 建立 PostgreSQL 认证、邀请码、会话与 conversation 基础迁移

**Files:**
- Modify: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/core/database.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/conversations/__init__.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/conversations/models.py`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/auth/models.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/alembic/versions/0002_chat_first_auth_and_conversations.py`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/conversations/test_message_model.py`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/auth/test_invite_code_model.py`

- [ ] **Step 1: 写消息模型测试，固定 content 使用 JSONB 语义**

```python
from control_tower_api.conversations.models import ConversationMessageRecord


def test_conversation_message_supports_json_content() -> None:
    record = ConversationMessageRecord(
        conversation_id=1,
        role="assistant",
        message_type="search",
        content={"queries": ["官网"]},
    )
    assert record.content["queries"] == ["官网"]
```

- [ ] **Step 2: 写邀请码模型测试，固定 max_uses 与 used_count 字段**

```python
from control_tower_api.auth.models import InviteCodeRecord


def test_invite_code_exposes_usage_counters() -> None:
    invite = InviteCodeRecord(code="INVITE-1", max_uses=3, used_count=1)
    assert invite.max_uses == 3
```

- [ ] **Step 3: 运行模型测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/conversations tests/auth/test_invite_code_model.py -v`
Expected: FAIL

- [ ] **Step 4: 实现最小 ORM / dataclass 模型与 PG 迁移**

- [ ] **Step 5: 重新运行模型测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/conversations tests/auth/test_invite_code_model.py -v`
Expected: PASS

- [ ] **Step 6: 提交 PG 表与 conversation 基础迁移**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/core/database.py apps/api/src/control_tower_api/auth/models.py apps/api/src/control_tower_api/conversations apps/api/alembic/versions/0002_chat_first_auth_and_conversations.py apps/api/tests/conversations apps/api/tests/auth/test_invite_code_model.py
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add postgres chat-first data models"
```

## Chunk 2: 认证与会话后端

### Task 3: 实现邀请码注册、登录、当前用户与邀请码校验接口

**Files:**
- Modify: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/auth/schemas.py`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/auth/service.py`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/auth/router.py`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/main.py`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/auth/test_register_service.py`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/auth/test_invite_verify_api.py`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/auth/test_me_api.py`

- [ ] **Step 1: 写注册服务测试，固定注册必须校验邀请码**

```python
def test_register_requires_valid_invite_code() -> None:
    service = AuthService(...)
    result = service.register(
        email="user@example.com",
        password="secret",
        display_name="user",
        invite_code="INVITE-1",
    )
    assert result.email == "user@example.com"
```

- [ ] **Step 2: 写邀请码校验 API 测试**

```python
def test_verify_invite_code_returns_valid_flag(client) -> None:
    response = client.post("/api/auth/invite-codes/verify", json={"invite_code": "INVITE-1"})
    assert response.status_code == 200
    assert "valid" in response.json()
```

- [ ] **Step 3: 写 me 接口测试**

```python
def test_me_returns_current_user_profile(client) -> None:
    response = client.get("/api/auth/me")
    assert response.status_code == 200
```

- [ ] **Step 4: 运行认证测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/auth/test_register_service.py tests/auth/test_invite_verify_api.py tests/auth/test_me_api.py -v`
Expected: FAIL

- [ ] **Step 5: 实现最小邀请码注册/登录/当前用户逻辑**

- [ ] **Step 6: 重新运行认证测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/auth/test_register_service.py tests/auth/test_invite_verify_api.py tests/auth/test_me_api.py -v`
Expected: PASS

- [ ] **Step 7: 提交认证接口**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/auth apps/api/src/control_tower_api/main.py apps/api/tests/auth
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add invite based auth flows"
```

### Task 4: 实现 conversations 与消息发送接口，并把消息映射到 task/run

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/conversations/schemas.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/conversations/service.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/conversations/router.py`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tasks/service.py`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/main.py`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/conversations/test_create_message_service.py`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/conversations/test_conversation_messages_api.py`

- [ ] **Step 1: 写消息发送服务测试，固定 user message 会创建 task/run**

```python
def test_send_user_message_creates_task_bundle() -> None:
    service = ConversationService(...)
    created = service.send_user_message(
        conversation_id=1,
        text="帮我调研官网并总结",
        created_by=1,
    )
    assert created.task.task.status == "created"
```

- [ ] **Step 2: 写会话消息接口测试**

```python
def test_post_message_returns_message_and_task_payload(client) -> None:
    response = client.post("/api/conversations/1/messages", json={"text": "hello"})
    assert response.status_code == 201
```

- [ ] **Step 3: 运行会话测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/conversations/test_create_message_service.py tests/conversations/test_conversation_messages_api.py -v`
Expected: FAIL

- [ ] **Step 4: 实现最小 conversation/message 服务与 router**

- [ ] **Step 5: 重新运行会话测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/conversations/test_create_message_service.py tests/conversations/test_conversation_messages_api.py -v`
Expected: PASS

- [ ] **Step 6: 提交 conversation 与 task 映射**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/conversations apps/api/src/control_tower_api/tasks/service.py apps/api/src/control_tower_api/main.py apps/api/tests/conversations
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add conversation message task bridge"
```

## Chunk 3: Chat-First 前端

### Task 5: 重做登录页为登录/注册双态卡片并支持邀请码

**Files:**
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/auth/pages/login-page.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/auth/components/auth-panel.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/auth/components/login-form.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/auth/components/register-form.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/api/auth.ts`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/styles/tokens.css`
- Test: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/login-page.test.tsx`

- [ ] **Step 1: 写登录页测试，固定登录与注册 tab 并存**

```tsx
test("login page renders login and register entry", () => {
  render(<LoginPage />);
  expect(screen.getByRole("tab", { name: "登录" })).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "注册" })).toBeInTheDocument();
});
```

- [ ] **Step 2: 写注册表单测试，固定邀请码字段存在**

```tsx
test("register form requires invite code field", () => {
  render(<LoginPage />);
  fireEvent.click(screen.getByRole("tab", { name: "注册" }));
  expect(screen.getByLabelText("邀请码")).toBeInTheDocument();
});
```

- [ ] **Step 3: 运行登录页测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/login-page.test.tsx`
Expected: FAIL

- [ ] **Step 4: 实现登录/注册双态卡片与最小 auth client**

- [ ] **Step 5: 重新运行登录页测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/login-page.test.tsx`
Expected: PASS

- [ ] **Step 6: 提交登录页改造**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/web/src/features/auth apps/web/src/shared/api/auth.ts apps/web/src/shared/styles/tokens.css apps/web/src/tests/login-page.test.tsx
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add invite based auth page"
```

### Task 6: 实现 chat-first 会话页、侧边栏、消息线程、输入框与右侧检查器

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/conversation/pages/conversation-page.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/conversation/components/conversation-sidebar.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/conversation/components/conversation-thread.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/conversation/components/chat-composer.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/conversation/components/run-inspector.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/conversation/components/message-card.tsx`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/api/realtime.ts`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/app/router.tsx`
- Test: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/conversation-page.test.tsx`

- [ ] **Step 1: 写会话页测试，固定 sidebar/thread/composer/inspector 四区存在**

```tsx
test("conversation page renders sidebar thread composer and inspector", () => {
  render(<ConversationPage />);
  expect(screen.getByText("会话")).toBeInTheDocument();
  expect(screen.getByText("输入任务目标")).toBeInTheDocument();
  expect(screen.getByText("执行检查器")).toBeInTheDocument();
});
```

- [ ] **Step 2: 写消息卡片测试，固定 search 与 approval 卡片可渲染**

```tsx
test("message card renders search content", () => {
  render(<MessageCard message={{ role: "assistant", messageType: "search", content: { queries: ["官网"] } }} />);
  expect(screen.getByText("官网")).toBeInTheDocument();
});
```

- [ ] **Step 3: 运行会话页测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/conversation-page.test.tsx`
Expected: FAIL

- [ ] **Step 4: 实现 conversation 主页面和卡片消息体系**

- [ ] **Step 5: 重新运行会话页测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/conversation-page.test.tsx`
Expected: PASS

- [ ] **Step 6: 提交 chat-first 会话页**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/web/src/features/conversation apps/web/src/shared/api/realtime.ts apps/web/src/app/router.tsx apps/web/src/tests/conversation-page.test.tsx
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add chat first conversation workspace"
```

## Chunk 4: 最小闭环与旧页面收敛

### Task 7: 打通登录后跳转会话页与消息发送最小闭环

**Files:**
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/app/providers/auth-provider.tsx`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/auth/components/login-form.tsx`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/conversation/components/chat-composer.tsx`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/api/client.ts`
- Test: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/chat-login-flow.test.tsx`
- Test: `/Users/fengyue/PycharmProjects/X/apps/api/tests/integration/test_chat_message_flow_api.py`

- [ ] **Step 1: 写前端登录跳转测试**

```tsx
test("login success navigates to conversation page", async () => {
  render(<AppRouter />);
  fireEvent.click(screen.getByRole("button", { name: "登录" }));
  expect(await screen.findByText("执行检查器")).toBeInTheDocument();
});
```

- [ ] **Step 2: 写后端消息接口集成测试**

```python
def test_post_conversation_message_returns_message_and_task(client) -> None:
    response = client.post("/api/conversations/1/messages", json={"text": "调研官网"})
    assert response.status_code == 201
```

- [ ] **Step 3: 运行前后端闭环测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/integration/test_chat_message_flow_api.py -v`
Expected: FAIL

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/chat-login-flow.test.tsx`
Expected: FAIL

- [ ] **Step 4: 实现登录跳转、消息发送与最小聊天流更新**

- [ ] **Step 5: 重新运行闭环测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/integration/test_chat_message_flow_api.py -v`
Expected: PASS

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/chat-login-flow.test.tsx`
Expected: PASS

- [ ] **Step 6: 提交最小 chat 闭环**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/web/src/app/providers/auth-provider.tsx apps/web/src/features/auth/components/login-form.tsx apps/web/src/features/conversation/components/chat-composer.tsx apps/web/src/shared/api/client.ts apps/web/src/tests/chat-login-flow.test.tsx apps/api/tests/integration/test_chat_message_flow_api.py
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: wire login and chat message flow"
```

### Task 8: 收敛旧页面入口并补充 README / 环境变量说明

**Files:**
- Modify: `/Users/fengyue/PycharmProjects/X/README.md`
- Modify: `/Users/fengyue/PycharmProjects/X/.env.example`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/main.tsx`
- Modify: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/router-smoke.test.tsx`
- Test: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/router-smoke.test.tsx`

- [ ] **Step 1: 更新路由 smoke test，固定默认进入登录页，登录后主入口为 conversation**

```tsx
test("default route remains login page", () => {
  render(
    <MemoryRouter initialEntries={["/"]}>
      <AppRouter />
    </MemoryRouter>,
  );
  expect(screen.getByRole("tab", { name: "登录" })).toBeInTheDocument();
});
```

- [ ] **Step 2: 运行 router smoke test，确认失败或需要调整**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/router-smoke.test.tsx`
Expected: PASS after update

- [ ] **Step 3: 更新 README 与 .env.example，明确 PG、邀请码注册、chat-first 入口和配置文件位置**

- [ ] **Step 4: 运行全量验证**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests -v`
Expected: PASS

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run`
Expected: PASS

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run build`
Expected: PASS

- [ ] **Step 5: 提交文档与入口收敛**

```bash
git -C /Users/fengyue/PycharmProjects/X add README.md .env.example apps/web/src/main.tsx apps/web/src/tests/router-smoke.test.tsx
git -C /Users/fengyue/PycharmProjects/X commit -m "docs: update chat first onboarding and config guide"
```
