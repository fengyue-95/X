from __future__ import annotations

from typing import Any, Mapping

from db.entity.users import UserEntity


class UsersRepository:
    def __init__(self, connection: Any) -> None:
        self.connection = connection

    def get_by_id(self, user_id: int) -> UserEntity | None:
        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, email, password_hash, display_name, status, last_login_at, created_at, updated_at
                FROM users
                WHERE id = %s
                LIMIT 1
                """,
                (user_id,),
            )
            row = cursor.fetchone()
        return None if row is None else self._to_entity(row)

    def get_by_email(self, email: str) -> UserEntity | None:
        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, email, password_hash, display_name, status, last_login_at, created_at, updated_at
                FROM users
                WHERE email = %s
                LIMIT 1
                """,
                (email,),
            )
            row = cursor.fetchone()
        return None if row is None else self._to_entity(row)

    def create(self, email: str, password_hash: str, display_name: str) -> UserEntity:
        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users (email, password_hash, display_name, status)
                VALUES (%s, %s, %s, 'active')
                RETURNING id, email, password_hash, display_name, status, last_login_at, created_at, updated_at
                """,
                (email, password_hash, display_name),
            )
            row = cursor.fetchone()
        if row is None:
            raise RuntimeError("failed to create user")
        return self._to_entity(row)

    def touch_last_login(self, user_id: int) -> None:
        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE users
                SET last_login_at = NOW(), updated_at = NOW()
                WHERE id = %s
                """,
                (user_id,),
            )

    @staticmethod
    def _to_entity(row: Mapping[str, Any]) -> UserEntity:
        return UserEntity(
            id=row["id"],
            email=row["email"],
            password_hash=row["password_hash"],
            display_name=row["display_name"],
            status=row["status"],
            last_login_at=row["last_login_at"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
