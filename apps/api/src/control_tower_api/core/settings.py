"""兼容旧导入路径的应用配置入口。"""

from control_tower_api.config.app import AppSettings


class Settings(AppSettings):
    """保留旧 Settings 名称，避免现有测试与导入路径在配置拆分时被打断。"""

    pass
