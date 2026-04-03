from __future__ import annotations

from typing import Any, Mapping

from db.entity.invite_codes import InviteCodeEntity


class InviteCodesRepository:
    def __init__(self, connection: Any) -> None:
        self.connection = connection

    def get_by_code(self, code: str, for_update: bool = False) -> InviteCodeEntity | None:
        sql = """
            SELECT id, code, purpose, status, max_uses, used_count, expires_at, created_by, created_at, updated_at
            FROM invite_codes
            WHERE code = %s
            LIMIT 1
        """
        if for_update:
            sql += " FOR UPDATE"

        with self.connection.cursor() as cursor:
            cursor.execute(sql, (code,))
            row = cursor.fetchone()
        return None if row is None else self._to_entity(row)

    def increment_used_count(self, invite_code_id: int) -> InviteCodeEntity | None:
        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE invite_codes
                SET
                    used_count = used_count + 1,
                    status = CASE WHEN used_count + 1 >= max_uses THEN 'expired' ELSE status END,
                    updated_at = NOW()
                WHERE id = %s
                RETURNING id, code, purpose, status, max_uses, used_count, expires_at, created_by, created_at, updated_at
                """,
                (invite_code_id,),
            )
            row = cursor.fetchone()
        return None if row is None else self._to_entity(row)

    @staticmethod
    def _to_entity(row: Mapping[str, Any]) -> InviteCodeEntity:
        return InviteCodeEntity(
            id=row["id"],
            code=row["code"],
            purpose=row["purpose"],
            status=row["status"],
            max_uses=row["max_uses"],
            used_count=row["used_count"],
            expires_at=row["expires_at"],
            created_by=row["created_by"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
