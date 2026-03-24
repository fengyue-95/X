"""Langfuse 观测配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class LangfuseSettings(BaseSettings):
    """保存 Langfuse trace 与实验系统配置。"""

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_LANGFUSE_",
        extra="ignore",
    )

    enabled: bool = False
    host: str = "http://127.0.0.1:3000"
    public_key: str = "your-public-key"
    secret_key: str = "your-secret-key"
