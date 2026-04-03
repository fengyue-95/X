from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class InviteCodeEntity:
    id: int
    code: str
    purpose: str
    status: str
    max_uses: int
    used_count: int
    expires_at: datetime | None
    created_by: int | None
    created_at: datetime
    updated_at: datetime

