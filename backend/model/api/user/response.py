from pydantic import BaseModel

class UserInfoResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    is_superuser: bool
    full_name: str
