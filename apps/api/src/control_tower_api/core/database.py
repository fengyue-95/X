"""数据库基础设施基础工具。

当前阶段先提供 PostgreSQL 连接字符串构造和 metadata 汇聚入口，
后续再在此基础上接入真正的 engine/session 工厂。
"""

from control_tower_api.config.postgres import PostgresSettings
from control_tower_api.tasks.models import Base


def build_postgres_url(settings: PostgresSettings) -> str:
    """根据拆分后的 PostgreSQL 配置构造标准 SQLAlchemy URL。"""
    return (
        f"postgresql+psycopg://{settings.user}:{settings.password}"
        f"@{settings.host}:{settings.port}/{settings.database}"
    )


def get_metadata():
    """统一暴露 ORM metadata，避免 Alembic 和测试各自引用零散 Base。"""
    return Base.metadata
