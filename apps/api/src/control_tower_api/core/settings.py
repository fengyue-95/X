"""集中定义后端应用配置，避免配置来源分散在各个模块里。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """保存后端最小配置，并为后续数据库与外部服务配置扩展预留入口。"""

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_",
        extra="ignore",
    )

    app_name: str = "Control Tower"
    environment: str = "development"
