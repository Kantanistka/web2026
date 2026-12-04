from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

RoleType = Literal["user", "moderator", "admin"]


class UserBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="Имя пользователя (от 2 до 50 символов)",
    )
    email: EmailStr = Field(
        ...,
        description="Корректный email-адрес",
    )
    age: int = Field(
        ...,
        ge=14,
        le=120,
        description="Возраст пользователя (от 14 до 120 лет)",
    )
    role: RoleType = Field(
        default="user",
        description="Роль: user, moderator или admin",
    )


class UserCreate(UserBase):
    pass


class UserUpdate(UserBase):
    pass


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., gt=0)