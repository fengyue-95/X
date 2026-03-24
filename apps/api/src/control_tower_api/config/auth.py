"""认证相关配置。"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class AuthSettings(BaseSettings):
    """集中保存认证、注册和 session 的基础配置。"""

    model_config = SettingsConfigDict(
        env_prefix="CONTROL_TOWER_AUTH_",
        extra="ignore",
    )

    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 14
    invite_code_required: bool = True
