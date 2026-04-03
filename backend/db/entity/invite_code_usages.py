from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class InviteCodeUsageEntity:
    id: int
    invite_code_id: int
    user_id: int
    used_at: datetime

