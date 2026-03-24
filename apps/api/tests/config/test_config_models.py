"""验证拆分后的配置模型具备稳定的默认值与字段结构。"""

from control_tower_api.config.embeddings import EmbeddingSettings
from control_tower_api.config.postgres import PostgresSettings


def test_embedding_settings_has_expected_defaults() -> None:
    """Embedding 配置至少要暴露默认 collection，供 Qdrant 记忆链路复用。"""
    settings = EmbeddingSettings()

    assert settings.default_collection == "workspace_memory"


def test_postgres_settings_exposes_database_fields() -> None:
    """PostgreSQL 配置必须明确数据库连接的基础字段。"""
    settings = PostgresSettings()

    assert settings.port == 5432
