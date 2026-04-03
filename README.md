# Control Tower

多 Agent chat-first 任务控制台项目。

当前仓库按以下边界组织：

- `apps/api`：后端 API 与调度内核
- `fronted`：Web 控制台
- `docs/superpowers`：设计与实施文档

当前 MVP 已具备：

- 邀请码注册、账号登录、当前用户与邀请码预校验接口
- chat-first 登录页与会话工作台
- conversation -> task/run 的最小桥接
- 右侧执行检查器，包含 DAG、搜索、浏览器、审批和事件流视图
- PostgreSQL/Redis/Mongo/Qdrant/Langfuse/Embeddings 的清晰配置入口

## 入口流程

当前产品入口已经切成：

1. 打开 `/`
2. 进入登录/注册双态页面
3. 注册时必须填写邀请码
4. 登录成功后跳转到 `/conversations/1`
5. 在 chat-first 会话页里输入任务目标，系统会创建最小消息与 task 载荷

## 配置文件位置

真实配置请按下面两个层级补充：

- 后端配置模型：`/Users/fengyue/PycharmProjects/X/apps/api/src/control_tower_api/config/`
- 配置样板文件：`/Users/fengyue/PycharmProjects/X/config/examples/`

当前已经拆好的配置文件包括：

- `app.example.toml`
- `auth.example.toml`
- `postgres.example.toml`
- `redis.example.toml`
- `mongo.example.toml`
- `qdrant.example.toml`
- `models.example.toml`
- `embeddings.example.toml`
- `langfuse.example.toml`

建议你先从这些文件补值，再把真实读取逻辑接到部署环境里。

## 本地运行

后端：

```bash
cd /Users/fengyue/PycharmProjects/X/apps/api
uv sync
uv run uvicorn control_tower_api.main:create_app --factory --host 0.0.0.0 --port 8000 --reload
```

前端：

```bash
cd /Users/fengyue/PycharmProjects/X/fronted
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

浏览器入口：

```text
http://localhost:5173/
```

## 验证命令

后端测试：

```bash
cd /Users/fengyue/PycharmProjects/X/apps/api
uv run pytest tests -v
```

前端测试：

```bash
cd /Users/fengyue/PycharmProjects/X/fronted
npm run test -- --run
```

前端构建：

```bash
cd /Users/fengyue/PycharmProjects/X/fronted
npm run build
```


邀请码生成：
```bash
 cd /Users/fengyue/PycharmProjects/X/apps/api
 uv run python -m control_tower_api.auth.invite_code_cli --max-uses 3 --expires-in-days 30
```



cd /Users/fengyue/PycharmProjects/X/backend

# 如果要重建（可选）
# rm -rf .venv

# 1) 用 uv 创建虚拟环境
uv venv .venv --python 3.12

# 2) 用 uv 安装依赖
uv pip install --python .venv/bin/python -r requirements.txt

# 3) 启动后端
uv run --python .venv/bin/python uvicorn api.index:app --host 0.0.0.0 --port 8000 --reload
