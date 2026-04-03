from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from db.postgres import get_connection
from db.users import UsersRepository
from model.api.user import UserInfoResponse

router = APIRouter(tags=["user"])


@router.get("/api/user/info", response_model=UserInfoResponse)
@router.post("/api/user/info", response_model=UserInfoResponse)
def user_info(user_id: Annotated[int, Query(gt=0)]) -> UserInfoResponse:
    with get_connection() as connection:
        users_repo = UsersRepository(connection)
        user = users_repo.get_by_id(user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在。")

    return UserInfoResponse(
        id=user.id,
        username=user.display_name,
        email=user.email,
        is_active=user.status == "active",
        is_superuser=False,
        full_name=user.display_name,
    )

