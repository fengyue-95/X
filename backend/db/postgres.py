from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Any, Iterator
from urllib.parse import quote_plus


def build_database_url_from_env() -> str:
    configured_url = os.getenv("DATABASE_URL")
    if configured_url:
        return configured_url

    host = os.getenv("PG_HOST", "127.0.0.1")
    port = os.getenv("PG_PORT", "5432")
    user = quote_plus(os.getenv("PG_USER", "postgres"))
    password = quote_plus(os.getenv("PG_PASSWORD", "19950617"))
    database = quote_plus(os.getenv("PG_DATABASE", "postgres"))
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"


@contextmanager
def get_connection() -> Iterator[Any]:
    try:
        import psycopg
        from psycopg.rows import dict_row
    except ImportError as exc:
        raise RuntimeError(
            "psycopg is required for PostgreSQL access. "
            "Please install dependency: psycopg[binary]."
        ) from exc

    connection = psycopg.connect(
        build_database_url_from_env(),
        autocommit=False,
        row_factory=dict_row,
    )
    try:
        yield connection
    finally:
        connection.close()

