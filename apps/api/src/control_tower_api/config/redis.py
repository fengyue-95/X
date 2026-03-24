"""Redis 运行时协调配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class RedisSettings(BaseSettings):
    """保存 Redis 队列、锁和缓存配置。"""

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_REDIS_",
        extra="ignore",
    )

    host: str = "127.0.0.1"
    port: int = 6379
    db: int = 0
