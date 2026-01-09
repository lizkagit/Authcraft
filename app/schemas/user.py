from pydantic import BaseModel, EmailStr, Field

# 1. Только то, что общее для всех (без ID)
class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str

# 2. То, что мы ждем при регистрации (без ID, без is_active)
class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    password_repeat: str

# 3. То, что API отдает назад (тут уже ЕСТЬ id и роль)
class UserOut(UserBase):
    id: int
    is_active: bool
    role_id: int | None

    class Config:
        from_attributes = True