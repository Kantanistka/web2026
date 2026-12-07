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


class UserRegister(UserBase):
    password: str = Field(
        ...,
        min_length=6,
        max_length=100,
        description="Пароль (от 6 символов)",
    )


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserUpdate(UserBase):
    pass


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., gt=0)


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    display_name: str = Field(..., min_length=2, max_length=80)
    bio: str = Field(default="", max_length=300)
    city: str = Field(default="", max_length=80)


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    display_name: str
    bio: str
    city: str