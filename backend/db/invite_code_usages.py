from __future__ import annotations

from typing import Any, Mapping

from db.entity.invite_code_usages import InviteCodeUsageEntity


class InviteCodeUsagesRepository:
    def __init__(self, connection: Any) -> None:
        self.connection = connection

    def create(self, invite_code_id: int, user_id: int) -> InviteCodeUsageEntity:
        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO invite_code_usages (invite_code_id, user_id)
                VALUES (%s, %s)
                RETURNING id, invite_code_id, user_id, used_at
                """,
                (invite_code_id, user_id),
            )
            row = cursor.fetchone()

        if row is None:
            raise RuntimeError("failed to create invite code usage")

        return self._to_entity(row)

    @staticmethod
    def _to_entity(row: Mapping[str, Any]) -> InviteCodeUsageEntity:
        return InviteCodeUsageEntity(
            id=row["id"],
            invite_code_id=row["invite_code_id"],
            user_id=row["user_id"],
            used_at=row["used_at"],
        )
