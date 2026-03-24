"""验证后端包名和设置模型可以被导入。"""


def test_settings_can_be_constructed() -> None:
    """最小 smoke test：后端设置模型存在且可实例化。"""
    from control_tower_api.core.settings import Settings

    settings = Settings.model_validate({})
    assert settings.app_name == "Control Tower"
