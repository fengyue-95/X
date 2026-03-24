"""应用级通用配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """定义应用层最小配置。

    当前阶段这里只保留通用项，避免数据库、模型和观测配置继续混进一个大类。
    """

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_",
        extra="ignore",
    )

    app_name: str = "Control Tower"
    environment: str = "development"
    api_base_url: str = "http://localhost:8000"
