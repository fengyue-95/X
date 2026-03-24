# Control Tower

多 Agent 任务控制台项目。

当前仓库按以下边界组织：

- `apps/api`：后端 API 与调度内核
- `apps/web`：Web 控制台
- `docs/superpowers`：设计与实施文档

当前 MVP 已具备：

- 多租户任务对象与 DAG 基础调度抽象
- 任务实时事件流与 WebSocket 推送
- 审批服务与审批中心页面
- 模型适配层、工具运行时、沙盒抽象、记忆与观测 façade
- Web 控制台的总览页、新建任务页、任务详情页和审批中心
- 最小闭环：创建任务后跳转到详情页骨架，并返回初始 task/run/root step

本地开发：

```bash
cd /Users/fengyue/PycharmProjects/X/apps/api
uv run pytest tests -v
```

```bash
cd /Users/fengyue/PycharmProjects/X/apps/web
npm run test -- --run
```

```bash
cd /Users/fengyue/PycharmProjects/X/apps/web
npm run dev
```
