# Multi-Agent Control Tower MVP Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个以 Web 控制台为唯一入口的多 Agent 任务执行 MVP，具备多租户、DAG 规划、并行调度、流式输出、审批、自检、搜索结果展示、浏览器可视化展示与可恢复执行能力。

**Architecture:** 采用模块化单体。后端用 FastAPI 统一承载 Control Plane、Execution Plane、Intelligence Plane，但通过目录和接口明确隔离 auth、tenancy、tasks、orchestration、models、tools、sandbox、realtime、memory、observability 等职责。前端使用 React + TypeScript + Vite 构建任务指挥台，将任务详情页拆成 DAG、实时流、搜索面板、浏览器面板四个独立组件族，避免页面层胶水代码。

**Tech Stack:** Python, FastAPI, Pydantic v2, SQLAlchemy, Alembic, asyncio, React, TypeScript, Vite, React Router, TanStack Query, Vitest, Playwright, MySQL, Redis, Qdrant, MongoDB, Langfuse

---

## 实施前提

- 本计划严格遵守 spec： [2026-03-24-multi-agent-control-tower-design.md](/Users/fengyue/PycharmProjects/X/docs/superpowers/specs/2026-03-24-multi-agent-control-tower-design.md)
- 实现过程中必须使用 `@superpowers/test-driven-development`
- 对外声称完成前必须使用 `@superpowers/verification-before-completion`
- 所有手写业务代码与测试代码都必须有详细中文注释
- 优先抽象复用模块，禁止在 router、WebSocket handler、React 页面里堆一次性胶水逻辑

## 建议目录结构

```text
/Users/fengyue/PycharmProjects/X
├── .env.example
├── .gitignore
├── README.md
├── apps
│   ├── api
│   │   ├── alembic.ini
│   │   ├── pyproject.toml
│   │   ├── alembic/
│   │   ├── src/control_tower_api/
│   │   │   ├── main.py
│   │   │   ├── core/
│   │   │   ├── auth/
│   │   │   ├── tenancy/
│   │   │   ├── tasks/
│   │   │   ├── approvals/
│   │   │   ├── orchestration/
│   │   │   ├── agents/
│   │   │   ├── model_adapters/
│   │   │   ├── tools/
│   │   │   ├── sandbox/
│   │   │   ├── memory/
│   │   │   ├── observability/
│   │   │   └── realtime/
│   │   └── tests/
│   └── web
│       ├── package.json
│       ├── vite.config.ts
│       ├── src/
│       │   ├── app/
│       │   ├── shared/
│       │   └── features/
│       └── src/tests/
└── docs/superpowers/
```

## 文件职责映射

- `apps/api/src/control_tower_api/core/`
  - 配置、日志、数据库、依赖注入与应用初始化
- `apps/api/src/control_tower_api/auth/`
  - 本地登录、token、当前用户解析
- `apps/api/src/control_tower_api/tenancy/`
  - workspace/project/membership/role 规则
- `apps/api/src/control_tower_api/tasks/`
  - Task、Run、RunStep、Artifact、Approval 相关 schema、repository、service、router
- `apps/api/src/control_tower_api/orchestration/`
  - DAG 校验、调度、checkpoint、orchestrator
- `apps/api/src/control_tower_api/agents/`
  - Router / Planner / Researcher / Executor / Critic 的角色接口与编排服务
- `apps/api/src/control_tower_api/model_adapters/`
  - OpenAI / DeepSeek / Qwen / Ollama 适配器、模型路由策略
- `apps/api/src/control_tower_api/tools/`
  - File / Shell / Web / Browser tool 契约与运行时
- `apps/api/src/control_tower_api/sandbox/`
  - 进程级 / 容器级沙盒适配器
- `apps/api/src/control_tower_api/memory/`
  - Qdrant 记忆写入与 Mongo 原始资料归档
- `apps/api/src/control_tower_api/observability/`
  - Langfuse trace façade
- `apps/api/src/control_tower_api/realtime/`
  - 事件类型、事件总线、WebSocket gateway
- `apps/web/src/app/`
  - 路由、providers、全局 layout
- `apps/web/src/shared/`
  - 可复用 UI、API client、WebSocket client、设计 token、通用 hooks
- `apps/web/src/features/`
  - 按页面域拆分：auth、overview、task-create、task-detail、approvals

## 测试策略

- 后端：
  - 单元测试用 `pytest`
  - repository 层可先用 `sqlite+aiosqlite` 跑快速测试，避免每次依赖外部 MySQL
  - 调度、事件流、审批、模型路由、工具映射优先做纯 Python 单测
- 前端：
  - 组件与页面用 `Vitest + React Testing Library`
  - 关键任务详情页组件优先做渲染与交互测试
- 集成：
  - 后端增加最小 API smoke tests
  - 前端增加最小页面流程 smoke tests
  - 浏览器工具先做后端契约测试，不在 MVP 第一阶段就写全量端到端 UI 自动化

## Chunk 1: 工程骨架与基础域

### Task 1: 初始化仓库骨架与双端工具链

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/.gitignore`
- Create: `/Users/fengyue/PycharmProjects/X/.env.example`
- Create: `/Users/fengyue/PycharmProjects/X/README.md`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/pyproject.toml`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/__init__.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/core/settings.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/test_import_smoke.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/package.json`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/tsconfig.json`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/vite.config.ts`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/main.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/app-smoke.test.tsx`

- [ ] **Step 1: 写后端 smoke test，先固定包名和配置入口**

```python
"""验证后端包名和设置模型可以被导入。"""

def test_settings_can_be_constructed() -> None:
    from control_tower_api.core.settings import Settings

    settings = Settings.model_validate({})
    assert settings.app_name == "Control Tower"
```

- [ ] **Step 2: 运行后端测试，确认当前失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/test_import_smoke.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'control_tower_api'`

- [ ] **Step 3: 创建最小后端工程与设置模块**

```toml
[project]
name = "control-tower-api"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
  "fastapi",
  "uvicorn[standard]",
  "pydantic>=2",
  "pydantic-settings",
]
```

```python
"""集中定义后端应用配置，作为所有基础设施模块的唯一配置入口。"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """保存应用名和环境变量前缀，后续配置都从这里扩展。"""

    app_name: str = "Control Tower"
    environment: str = "development"
```

- [ ] **Step 4: 重新运行后端 smoke test，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/test_import_smoke.py -v`
Expected: PASS

- [ ] **Step 5: 写前端 smoke test，先验证 React 应用可渲染**

```tsx
import { render, screen } from "@testing-library/react";
import React from "react";

function App() {
  return <div>Control Tower</div>;
}

test("renders application shell title", () => {
  render(<App />);
  expect(screen.getByText("Control Tower")).toBeInTheDocument();
});
```

- [ ] **Step 6: 安装前端依赖并创建最小 Vite React 工程**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm install`
Expected: install completes and `node_modules` exists

- [ ] **Step 7: 运行前端 smoke test，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run`
Expected: PASS with `renders application shell title`

- [ ] **Step 8: 提交基础骨架**

```bash
git -C /Users/fengyue/PycharmProjects/X add .gitignore .env.example README.md apps/api apps/web
git -C /Users/fengyue/PycharmProjects/X commit -m "chore: bootstrap api and web workspaces"
```

### Task 2: 建立后端应用工厂、数据库基建与认证/租户骨架

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/main.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/core/database.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/core/logging.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/auth/models.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/auth/schemas.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/auth/service.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/auth/router.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tenancy/models.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tenancy/schemas.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tenancy/service.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/test_health_api.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/auth/test_login_service.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/tenancy/test_membership_rules.py`

- [ ] **Step 1: 写健康检查 API 测试，锁定应用工厂入口**

```python
from fastapi.testclient import TestClient

from control_tower_api.main import create_app


def test_health_endpoint_returns_ok() -> None:
    client = TestClient(create_app())
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 2: 运行测试，确认缺少应用工厂**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/test_health_api.py -v`
Expected: FAIL with import or route error

- [ ] **Step 3: 实现应用工厂、数据库会话和健康检查**

```python
"""应用入口只负责组装依赖、路由和生命周期，不承载业务规则。"""

from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="Control Tower API")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
```

- [ ] **Step 4: 写认证服务测试，固定密码校验和 token 输出契约**

```python
def test_login_service_returns_tokens_for_valid_user(fake_user_repo) -> None:
    service = AuthService(user_repo=fake_user_repo, token_signer=FakeTokenSigner())
    result = service.login(email="owner@example.com", password="secret")
    assert result.access_token == "access-token"
    assert result.refresh_token == "refresh-token"
```

- [ ] **Step 5: 写租户权限规则测试，固定 workspace/project 角色继承语义**

```python
def test_project_role_inherits_workspace_membership() -> None:
    rule = MembershipRuleEngine()
    result = rule.can_view_project(
        workspace_role="member",
        project_role="reader",
    )
    assert result is True
```

- [ ] **Step 6: 实现 auth/tenancy 骨架，但只放最小规则**

```python
"""认证服务只负责用户校验和 token 颁发，不掺杂 tenancy 规则。"""

class AuthService:
    def __init__(self, user_repo, token_signer) -> None:
        self._user_repo = user_repo
        self._token_signer = token_signer

    def login(self, email: str, password: str):
        user = self._user_repo.get_by_email(email)
        if user is None or user.password != password:
            raise ValueError("invalid credentials")
        return self._token_signer.issue_for_user(user)
```

- [ ] **Step 7: 运行新增测试，确认 health、auth、tenancy 全部通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/test_health_api.py tests/auth/test_login_service.py tests/tenancy/test_membership_rules.py -v`
Expected: PASS

- [ ] **Step 8: 提交后端基础域**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/main.py apps/api/src/control_tower_api/core apps/api/src/control_tower_api/auth apps/api/src/control_tower_api/tenancy apps/api/tests
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add api factory auth and tenancy skeleton"
```

### Task 3: 建立前端应用壳、路由与设计系统基础

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/app/router.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/app/providers/auth-provider.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/app/providers/query-provider.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/app/layout/app-shell.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/styles/tokens.css`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/ui/page-frame.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/auth/pages/login-page.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/router-smoke.test.tsx`

- [ ] **Step 1: 写前端路由 smoke test，锁定登录页为默认入口**

```tsx
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import { AppRouter } from "../app/router";

test("defaults to login page", () => {
  render(
    <MemoryRouter initialEntries={["/"]}>
      <AppRouter />
    </MemoryRouter>,
  );
  expect(screen.getByRole("heading", { name: "Control Tower" })).toBeInTheDocument();
});
```

- [ ] **Step 2: 运行测试，确认当前没有路由实现**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/router-smoke.test.tsx`
Expected: FAIL with module not found

- [ ] **Step 3: 创建应用壳与设计 token，确保浅底+深色信息层风格有统一入口**

```css
:root {
  --bg-canvas: #f5f7fb;
  --panel-strong: #0f172a;
  --panel-soft: #e8eef7;
  --text-primary: #0f172a;
  --accent-success: #16a34a;
  --accent-warning: #d97706;
  --accent-danger: #dc2626;
}
```

- [ ] **Step 4: 实现登录页与最小路由**

```tsx
export function LoginPage() {
  return (
    <main>
      <h1>Control Tower</h1>
      <p>多 Agent 任务控制台</p>
    </main>
  );
}
```

- [ ] **Step 5: 运行测试，确认默认路由通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/router-smoke.test.tsx`
Expected: PASS

- [ ] **Step 6: 提交前端应用壳**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/web/src/app apps/web/src/shared apps/web/src/features/auth apps/web/src/tests/router-smoke.test.tsx
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add web app shell and base design system"
```

## Chunk 2: 任务、调度与实时后端

### Task 4: 建立 Task / Run / RunStep / Approval 主状态模型

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/alembic.ini`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/alembic/env.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/alembic/versions/0001_initial_state_tables.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tasks/models.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tasks/schemas.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tasks/repository.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tasks/service.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tasks/router.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/approvals/models.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/approvals/service.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/tasks/test_task_creation_service.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/tasks/test_step_repository.py`

- [ ] **Step 1: 写任务创建服务测试，固定 Task / Run / RunStep 初始化行为**

```python
def test_create_task_creates_run_and_root_step(fake_task_repo) -> None:
    service = TaskService(task_repo=fake_task_repo)
    created = service.create_task(
        workspace_id="ws-1",
        project_id="proj-1",
        title="分析某网站并提交总结",
    )
    assert created.task.status == "created"
    assert created.run.status == "planning"
    assert created.root_step.step_type == "plan"
```

- [ ] **Step 2: 写 repository 测试，固定 step 边和 checkpoint 字段**

```python
def test_repository_persists_step_dependencies(session) -> None:
    repo = RunStepRepository(session)
    saved = repo.create_step(
        run_id="run-1",
        step_type="research",
        dependency_ids=["step-a", "step-b"],
    )
    assert saved.dependency_ids == ["step-a", "step-b"]
    assert saved.status == "pending"
```

- [ ] **Step 3: 运行测试，确认 tasks 模块尚未实现**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/tasks/test_task_creation_service.py tests/tasks/test_step_repository.py -v`
Expected: FAIL with import errors

- [ ] **Step 4: 实现状态模型、repository 与迁移**

```python
"""任务主状态模型必须稳定表达 Task、Run、RunStep、Approval 的生命周期。"""

class RunStepStatus(str, Enum):
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
```

- [ ] **Step 5: 运行 tasks 测试，确认创建与持久化通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/tasks/test_task_creation_service.py tests/tasks/test_step_repository.py -v`
Expected: PASS

- [ ] **Step 6: 提交主状态模型**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/alembic.ini apps/api/alembic apps/api/src/control_tower_api/tasks apps/api/src/control_tower_api/approvals apps/api/tests/tasks
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add task run and approval state models"
```

### Task 5: 实现 DAG 校验、并行调度与 checkpoint 恢复

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/orchestration/dag.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/orchestration/checkpoints.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/orchestration/scheduler.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/orchestration/orchestrator.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/orchestration/test_dag_validation.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/orchestration/test_scheduler_ready_steps.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/orchestration/test_checkpoint_resume.py`

- [ ] **Step 1: 写 DAG 校验测试，固定无环和依赖存在性**

```python
def test_dag_validator_rejects_cycle() -> None:
    validator = DagValidator()
    result = validator.validate(
        nodes=[
            {"id": "a", "dependency_ids": ["b"]},
            {"id": "b", "dependency_ids": ["a"]},
        ]
    )
    assert result.is_valid is False
```

- [ ] **Step 2: 写调度测试，固定多个 ready step 可以同时返回**

```python
def test_scheduler_returns_all_ready_steps() -> None:
    scheduler = ReadyStepScheduler()
    ready = scheduler.collect_ready_steps(
        steps=[
            FakeStep("a", "completed", []),
            FakeStep("b", "pending", ["a"]),
            FakeStep("c", "pending", ["a"]),
        ]
    )
    assert [step.step_id for step in ready] == ["b", "c"]
```

- [ ] **Step 3: 写 checkpoint 恢复测试，固定已提交 step 不重跑**

```python
def test_resume_skips_committed_steps() -> None:
    planner = ResumePlanner()
    steps = planner.steps_to_resume(
        [
            FakeStep("a", status="completed", checkpoint_committed=True),
            FakeStep("b", status="failed", checkpoint_committed=False),
        ]
    )
    assert [step.step_id for step in steps] == ["b"]
```

- [ ] **Step 4: 运行 orchestration 测试，确认当前失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/orchestration -v`
Expected: FAIL with missing modules

- [ ] **Step 5: 实现 DAG 校验器、ready step 计算器、checkpoint 恢复规划器**

```python
"""调度模块只处理 DAG 语义与状态推进，不直接调用 tool 和 model。"""

class ReadyStepScheduler:
    def collect_ready_steps(self, steps):
        completed = {step.step_id for step in steps if step.status == "completed"}
        return [
            step for step in steps
            if step.status in {"pending", "ready"} and set(step.dependency_ids) <= completed
        ]
```

- [ ] **Step 6: 运行 orchestration 测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/orchestration -v`
Expected: PASS

- [ ] **Step 7: 提交调度与恢复能力**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/orchestration apps/api/tests/orchestration
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add dag scheduling and checkpoint recovery"
```

### Task 6: 实现事件总线、WebSocket gateway 与审批流接口

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/realtime/event_types.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/realtime/event_bus.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/realtime/websocket_router.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/approvals/router.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/realtime/test_event_bus.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/realtime/test_websocket_contract.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/approvals/test_approval_service.py`

- [ ] **Step 1: 写事件总线测试，固定 publish/subscribe 行为**

```python
def test_event_bus_delivers_event_to_task_subscribers() -> None:
    bus = InMemoryEventBus()
    received = []
    bus.subscribe("task-1", received.append)
    bus.publish("task-1", {"event_type": "task_status_changed"})
    assert received == [{"event_type": "task_status_changed"}]
```

- [ ] **Step 2: 写 WebSocket 契约测试，固定最小消息结构**

```python
def test_websocket_streams_task_event(test_client) -> None:
    with test_client.websocket_connect("/ws/tasks?task_id=task-1") as socket:
        publish_task_event("task-1", {"event_type": "task_completed"})
        assert socket.receive_json()["event_type"] == "task_completed"
```

- [ ] **Step 3: 写审批服务测试，固定 approve/reject 状态变更**

```python
def test_approval_service_marks_request_as_approved(fake_repo) -> None:
    service = ApprovalService(fake_repo)
    approval = service.approve("approval-1", actor_id="user-1")
    assert approval.status == "approved"
```

- [ ] **Step 4: 运行 realtime 与 approvals 测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/realtime tests/approvals -v`
Expected: FAIL with missing modules

- [ ] **Step 5: 实现事件类型、内存事件总线、WebSocket gateway 与审批接口**

```python
"""实时层只负责事件协议和连接管理，不允许直接混入调度逻辑。"""

class TaskEvent(TypedDict):
    event_type: str
    workspace_id: str
    project_id: str
    task_id: str
    run_id: str
    timestamp: str
```

- [ ] **Step 6: 运行 realtime 与 approvals 测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/realtime tests/approvals -v`
Expected: PASS

- [ ] **Step 7: 提交实时与审批接口**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/realtime apps/api/src/control_tower_api/approvals/router.py apps/api/tests/realtime apps/api/tests/approvals
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add realtime task stream and approval endpoints"
```

## Chunk 3: 模型、工具、记忆与观测

### Task 7: 实现模型适配层与路由策略

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/model_adapters/base.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/model_adapters/openai_adapter.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/model_adapters/deepseek_adapter.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/model_adapters/qwen_adapter.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/model_adapters/ollama_adapter.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/model_adapters/router_policy.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/model_adapters/test_router_policy.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/model_adapters/test_streaming_contract.py`

- [ ] **Step 1: 写路由策略测试，固定 Planner / Critic 不可默认落到小模型**

```python
def test_planner_prefers_strong_reasoning_model() -> None:
    policy = ModelRoutingPolicy()
    selected = policy.select(role="planner", requires_multimodal=False, risk_level="high")
    assert selected.provider in {"openai", "deepseek"}
```

- [ ] **Step 2: 写 streaming 契约测试，固定所有适配器都返回统一 chunk 结构**

```python
def test_adapter_stream_contract(fake_adapter) -> None:
    chunks = list(fake_adapter.stream_text(prompt="hello"))
    assert chunks[0].delta
    assert chunks[-1].is_final is True
```

- [ ] **Step 3: 运行模型适配层测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/model_adapters -v`
Expected: FAIL

- [ ] **Step 4: 实现统一 Adapter 基类与 Router Policy**

```python
"""适配层统一 provider 差异，避免把每家模型的特殊逻辑散落到 Agent 和路由层。"""

class BaseModelAdapter(Protocol):
    provider: str
    model_name: str

    def stream_text(self, prompt: str):
        raise NotImplementedError

    def invoke_text(self, prompt: str):
        raise NotImplementedError

    def invoke_multimodal(self, prompt: str, images: list[bytes]):
        raise NotImplementedError
```

- [ ] **Step 5: 为 OpenAI / DeepSeek / Qwen / Ollama 实现最小适配器骨架**

```python
class OllamaAdapter:
    provider = "ollama"

    def invoke_text(self, prompt: str):
        raise NotImplementedError("在 provider 凭据接入前先保留稳定接口")
```

- [ ] **Step 6: 运行模型适配层测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/model_adapters -v`
Expected: PASS

- [ ] **Step 7: 提交模型适配层**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/model_adapters apps/api/tests/model_adapters
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add model adapters and routing policy"
```

### Task 8: 实现 Tool Runtime、沙盒适配器与搜索/浏览器事件映射

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tools/base.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tools/registry.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tools/file_tool.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tools/shell_tool.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tools/web_tool.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/tools/browser_tool.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/sandbox/base.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/sandbox/process_adapter.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/sandbox/container_adapter.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/tools/test_tool_registry.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/tools/test_shell_tool.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/tools/test_web_search_events.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/tools/test_browser_events.py`

- [ ] **Step 1: 写工具注册测试，固定 capability 和 risk level 声明**

```python
def test_tool_registry_exposes_web_tool_capabilities() -> None:
    registry = ToolRegistry()
    registry.register(WebTool())
    tool = registry.get("web")
    assert tool.capabilities == ["search", "fetch"]
    assert tool.risk_level == "low"
```

- [ ] **Step 2: 写 shell tool 测试，固定 stdout 流式输出与 exit code**

```python
def test_shell_tool_streams_stdout(fake_sandbox) -> None:
    tool = ShellTool(sandbox=fake_sandbox)
    result = tool.execute(command=["echo", "hello"])
    assert result.exit_code == 0
    assert "hello" in "".join(result.stream_chunks)
```

- [ ] **Step 3: 写 web search 事件测试，固定 query 标签与结果卡片字段**

```python
def test_web_tool_emits_search_result_events(fake_search_client) -> None:
    tool = WebTool(search_client=fake_search_client)
    events = list(tool.search("OpenAI API 文档"))
    assert events[0]["event_type"] == "search_query_started"
    assert events[1]["event_type"] == "search_result_found"
    assert "domain" in events[1]
```

- [ ] **Step 4: 写 browser 事件测试，固定 snapshot 与 action 事件结构**

```python
def test_browser_tool_emits_snapshot_and_action_events(fake_browser_runner) -> None:
    tool = BrowserTool(browser_runner=fake_browser_runner)
    events = list(tool.observe(url="https://example.com"))
    assert {event["event_type"] for event in events} >= {"browser_session_started", "browser_snapshot_created"}
```

- [ ] **Step 5: 运行工具层测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/tools -v`
Expected: FAIL

- [ ] **Step 6: 实现 Tool Runtime、Tool Registry 与双层沙盒适配器**

```python
"""工具层统一声明输入输出、风险与事件，不允许各工具私自返回不同格式。"""

class ToolExecutionResult(BaseModel):
    status: str
    exit_code: int | None = None
    stream_chunks: list[str] = []
    artifacts: list[dict] = []
    emitted_events: list[dict] = []
```

- [ ] **Step 7: 运行工具层测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/tools -v`
Expected: PASS

- [ ] **Step 8: 提交工具运行时**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/tools apps/api/src/control_tower_api/sandbox apps/api/tests/tools
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add tool runtime sandbox and search browser events"
```

### Task 9: 实现记忆写入、Mongo 原始资料归档与 Langfuse façade

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/memory/qdrant_store.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/memory/mongo_archive.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/observability/langfuse_client.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/memory/test_qdrant_store.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/memory/test_mongo_archive.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/observability/test_langfuse_client.py`

- [ ] **Step 1: 写 Qdrant store 测试，固定 workspace/project metadata 必带**

```python
def test_qdrant_store_attaches_tenant_metadata(fake_qdrant) -> None:
    store = QdrantMemoryStore(fake_qdrant)
    payload = store.build_payload(workspace_id="ws-1", project_id="p-1", text="搜索摘要")
    assert payload["workspace_id"] == "ws-1"
    assert payload["project_id"] == "p-1"
```

- [ ] **Step 2: 写 Mongo archive 测试，固定原始网页与截图存储结构**

```python
def test_mongo_archive_wraps_raw_material_document(fake_mongo) -> None:
    archive = MongoRawArchive(fake_mongo)
    doc = archive.build_document(kind="browser_snapshot", task_id="task-1", content={"url": "https://example.com"})
    assert doc["kind"] == "browser_snapshot"
```

- [ ] **Step 3: 写 Langfuse façade 测试，固定 trace 输入契约**

```python
def test_langfuse_client_builds_trace_payload() -> None:
    client = LangfuseClient(enabled=False)
    payload = client.build_trace_payload(task_id="task-1", run_id="run-1", status="completed")
    assert payload["task_id"] == "task-1"
```

- [ ] **Step 4: 运行记忆与观测测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/memory tests/observability -v`
Expected: FAIL

- [ ] **Step 5: 实现最小记忆与观测 façade，先确保接口稳定、依赖可替换**

```python
"""记忆层先做最小 façade，避免业务模块直接依赖第三方 SDK。"""

class QdrantMemoryStore:
    def build_payload(self, workspace_id: str, project_id: str, text: str) -> dict:
        return {
            "workspace_id": workspace_id,
            "project_id": project_id,
            "text": text,
        }
```

- [ ] **Step 6: 运行记忆与观测测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/memory tests/observability -v`
Expected: PASS

- [ ] **Step 7: 提交记忆与观测 façade**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/api/src/control_tower_api/memory apps/api/src/control_tower_api/observability apps/api/tests/memory apps/api/tests/observability
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add memory and observability facades"
```

## Chunk 4: Web 控制台页面

### Task 10: 实现总览页与新建任务页

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/api/client.ts`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/ui/stat-card.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/ui/section-card.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/overview/pages/overview-page.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/task-create/pages/new-task-page.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/task-create/components/task-form.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/overview-page.test.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/new-task-page.test.tsx`

- [ ] **Step 1: 写总览页测试，固定控制塔首页必须展示运行中任务和待审批数量**

```tsx
test("overview shows active task summary", async () => {
  render(<OverviewPage data={{ activeTasks: 3, pendingApprovals: 2 }} />);
  expect(screen.getByText("运行中任务")).toBeInTheDocument();
  expect(screen.getByText("3")).toBeInTheDocument();
});
```

- [ ] **Step 2: 写新建任务页测试，固定非聊天式表单入口**

```tsx
test("new task page renders structured task form", () => {
  render(<NewTaskPage />);
  expect(screen.getByLabelText("任务目标")).toBeInTheDocument();
  expect(screen.getByLabelText("约束条件")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "创建任务" })).toBeInTheDocument();
});
```

- [ ] **Step 3: 运行页面测试，确认当前失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/overview-page.test.tsx src/tests/new-task-page.test.tsx`
Expected: FAIL

- [ ] **Step 4: 实现总览页与新建任务页，并将请求逻辑封装到 shared api client**

```tsx
export function TaskForm() {
  return (
    <form>
      <label htmlFor="goal">任务目标</label>
      <textarea id="goal" />
      <label htmlFor="constraints">约束条件</label>
      <textarea id="constraints" />
      <button type="submit">创建任务</button>
    </form>
  );
}
```

- [ ] **Step 5: 运行页面测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/overview-page.test.tsx src/tests/new-task-page.test.tsx`
Expected: PASS

- [ ] **Step 6: 提交总览页与新建任务页**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/web/src/shared/api apps/web/src/shared/ui apps/web/src/features/overview apps/web/src/features/task-create apps/web/src/tests/overview-page.test.tsx apps/web/src/tests/new-task-page.test.tsx
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add overview and task creation pages"
```

### Task 11: 实现任务详情页四区布局与审批中心

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/shared/api/realtime.ts`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/task-detail/pages/task-detail-page.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/task-detail/components/dag-panel.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/task-detail/components/timeline-panel.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/task-detail/components/search-results-panel.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/task-detail/components/browser-panel.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/features/approvals/pages/approval-center-page.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/task-detail-page.test.tsx`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/approval-center-page.test.tsx`

- [ ] **Step 1: 写任务详情页测试，固定四区布局必须存在**

```tsx
test("task detail shows dag timeline search and browser panels", () => {
  render(<TaskDetailPage />);
  expect(screen.getByText("执行计划")).toBeInTheDocument();
  expect(screen.getByText("实时执行流")).toBeInTheDocument();
  expect(screen.getByText("搜索结果")).toBeInTheDocument();
  expect(screen.getByText("浏览器现场")).toBeInTheDocument();
});
```

- [ ] **Step 2: 写搜索结果展示测试，固定标签化卡片字段**

```tsx
test("search results panel renders query tags and source cards", () => {
  render(
    <SearchResultsPanel
      queries={["官网", "API 文档"]}
      results={[{ title: "Docs", domain: "platform.openai.com", summary: "官方文档摘要" }]}
    />,
  );
  expect(screen.getByText("官网")).toBeInTheDocument();
  expect(screen.getByText("platform.openai.com")).toBeInTheDocument();
});
```

- [ ] **Step 3: 写浏览器面板测试，固定 URL、快照和动作时间线**

```tsx
test("browser panel renders current url and latest actions", () => {
  render(
    <BrowserPanel
      session={{ currentUrl: "https://example.com", latestActions: ["click login"] }}
    />,
  );
  expect(screen.getByText("https://example.com")).toBeInTheDocument();
  expect(screen.getByText("click login")).toBeInTheDocument();
});
```

- [ ] **Step 4: 写审批中心测试，固定待审批卡片最小字段**

```tsx
test("approval center renders risk and action summary", () => {
  render(
    <ApprovalCenterPage
      items={[{ id: "a-1", riskLevel: "high", actionSummary: "执行 shell 修改", scope: "repo" }]}
    />,
  );
  expect(screen.getByText("执行 shell 修改")).toBeInTheDocument();
  expect(screen.getByText("high")).toBeInTheDocument();
});
```

- [ ] **Step 5: 运行详情页与审批中心测试，确认失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/task-detail-page.test.tsx src/tests/approval-center-page.test.tsx`
Expected: FAIL

- [ ] **Step 6: 实现任务详情页四区布局、搜索标签卡片、浏览器 live/history 面板与审批中心**

```tsx
export function TaskDetailPage() {
  return (
    <section className="task-detail-grid">
      <DagPanel />
      <TimelinePanel />
      <SearchResultsPanel />
      <BrowserPanel />
    </section>
  );
}
```

- [ ] **Step 7: 运行详情页与审批中心测试，确认通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/task-detail-page.test.tsx src/tests/approval-center-page.test.tsx`
Expected: PASS

- [ ] **Step 8: 提交任务详情页与审批中心**

```bash
git -C /Users/fengyue/PycharmProjects/X add apps/web/src/shared/api/realtime.ts apps/web/src/features/task-detail apps/web/src/features/approvals apps/web/src/tests/task-detail-page.test.tsx apps/web/src/tests/approval-center-page.test.tsx
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: add task detail workspace and approval center"
```

## Chunk 5: 端到端集成与交付校验

### Task 12: 打通最小任务流集成并补全文档

**Files:**
- Create: `/Users/fengyue/PycharmProjects/X/apps/api/tests/integration/test_task_lifecycle_api.py`
- Create: `/Users/fengyue/PycharmProjects/X/apps/web/src/tests/task-flow-smoke.test.tsx`
- Modify: `/Users/fengyue/PycharmProjects/X/README.md`
- Modify: `/Users/fengyue/PycharmProjects/X/.env.example`

- [ ] **Step 1: 写后端集成测试，固定任务创建到事件流输出的最小闭环**

```python
def test_task_lifecycle_returns_initial_run_payload(test_client) -> None:
    response = test_client.post(
        "/api/tasks",
        json={
            "workspace_id": "ws-1",
            "project_id": "proj-1",
            "title": "抓取官网并总结",
        },
    )
    body = response.json()
    assert response.status_code == 201
    assert body["task"]["status"] == "created"
    assert body["run"]["status"] == "planning"
```

- [ ] **Step 2: 写前端 smoke test，固定创建任务后会跳转到详情页骨架**

```tsx
test("task creation flow navigates to detail page shell", async () => {
  render(<AppRouter />);
  await userEvent.click(screen.getByRole("button", { name: "创建任务" }));
  expect(await screen.findByText("实时执行流")).toBeInTheDocument();
});
```

- [ ] **Step 3: 运行集成测试，确认当前失败**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/integration/test_task_lifecycle_api.py -v`
Expected: FAIL

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/task-flow-smoke.test.tsx`
Expected: FAIL

- [ ] **Step 4: 补齐最小任务创建接口、前端提交流程与 README 环境说明**

```md
1. 配置 `.env`
2. 启动后端：`uv run uvicorn control_tower_api.main:create_app --factory --reload`
3. 启动前端：`npm run dev`
4. 打开浏览器并登录 Control Tower
```

- [ ] **Step 5: 重新运行后端与前端 smoke tests**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest tests/integration/test_task_lifecycle_api.py -v`
Expected: PASS

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run src/tests/task-flow-smoke.test.tsx`
Expected: PASS

- [ ] **Step 6: 做一轮完整验证，确保现有测试全部通过**

Run: `cd /Users/fengyue/PycharmProjects/X/apps/api && uv run pytest -v`
Expected: PASS

Run: `cd /Users/fengyue/PycharmProjects/X/apps/web && npm run test -- --run`
Expected: PASS

- [ ] **Step 7: 提交集成闭环与文档**

```bash
git -C /Users/fengyue/PycharmProjects/X add README.md .env.example apps/api/tests/integration apps/web/src/tests/task-flow-smoke.test.tsx
git -C /Users/fengyue/PycharmProjects/X commit -m "feat: connect control tower task flow"
```

## 执行顺序建议

1. Chunk 1 先完成工程骨架和页面/后端基础域。
2. Chunk 2 完成主状态、调度、WebSocket 和审批。
3. Chunk 3 完成模型、工具、沙盒、记忆与观测的可替换 façade。
4. Chunk 4 实现核心页面。
5. Chunk 5 打通最小任务流并完成验证。

## 额外实现约束

- 若某个文件在实现过程中开始同时承担“数据访问 + 业务规则 + API 协议适配”三种职责，必须立即拆分。
- 若某个 React 页面开始直接持有大量 WebSocket 事件归一化逻辑，必须把这部分抽到 `shared/api` 或 feature 级 hook。
- 若某个 tool/provider 需要特殊分支，优先放进对应 adapter 或 tool class，不允许把 provider 特殊逻辑散落到 orchestrator。
- 搜索结果卡片与浏览器面板的前端数据结构，必须复用统一 event mapper，避免同一事件被多个组件各自解析。
- 集成真实第三方 provider 前，先把接口与测试稳定下来，防止外部依赖把基础结构带歪。
