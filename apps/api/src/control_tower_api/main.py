"""后端应用入口，只负责组装应用对象和基础路由。"""

from fastapi import FastAPI


def create_app() -> FastAPI:
    """创建最小 FastAPI 应用，为后续挂载模块化路由提供统一入口。"""
    app = FastAPI(title="Control Tower API")

    @app.get("/health")
    async def health() -> dict[str, str]:
        """返回稳定的健康检查结果，供 smoke test 和部署探活复用。"""
        return {"status": "ok"}

    return app
