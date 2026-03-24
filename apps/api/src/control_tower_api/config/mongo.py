"""Mongo 原始资料仓配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class MongoSettings(BaseSettings):
    """保存 Mongo 原始资料归档配置。"""

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_MONGO_",
        extra="ignore",
    )

    host: str = "127.0.0.1"
    port: int = 27017
    database: str = "control_tower_raw"
