"""Embedding 配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class EmbeddingSettings(BaseSettings):
    """集中定义向量写入与检索所需的 embedding 配置。"""

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_EMBEDDINGS_",
        extra="ignore",
    )

    provider: str = "openai"
    model: str = "text-embedding-3-large"
    vector_dimension: int = 3072
    batch_size: int = 32
    default_collection: str = "workspace_memory"
