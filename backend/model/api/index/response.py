from pydantic import BaseModel


class RegisterResponse(BaseModel):
    user_id: int
    email: str
    display_name: str


class LoginUserResponse(BaseModel):
    user_id: int
    email: str
    display_name: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    user: LoginUserResponse


class VerifyInviteCodeResponse(BaseModel):
    valid: bool
    status: str
    remaining_uses: int

