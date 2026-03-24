"""PostgreSQL 连接配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class PostgresSettings(BaseSettings):
    """保存 PostgreSQL 主库连接配置。"""

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_POSTGRES_",
        extra="ignore",
    )

    host: str = "127.0.0.1"
    port: int = 5432
    database: str = "control_tower"
    user: str = "postgres"
    password: str = "postgres"
    search_path: str = "public"
