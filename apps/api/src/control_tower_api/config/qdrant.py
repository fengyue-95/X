"""Qdrant 记忆检索配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class QdrantSettings(BaseSettings):
    """保存 Qdrant 向量记忆连接配置。"""

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_QDRANT_",
        extra="ignore",
    )

    host: str = "127.0.0.1"
    port: int = 6333
    default_collection: str = "workspace_memory"
