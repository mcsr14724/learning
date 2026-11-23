from pydantic import BaseModel

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: str | None = None
    role: str | None = None
    scopes: list[str] = []

class UserResponse(BaseModel):
    user_id: str
    full_name: str
    email: str
    role: str