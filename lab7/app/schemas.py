from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

RoleType = Literal["user", "moderator", "admin"]


class UserBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(..., ge=14, le=120)
    role: RoleType = Field(default="user")


class UserRegister(UserBase):
    password: str = Field(..., min_length=6, max_length=100)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserUpdate(UserBase):
    expected_version: int = Field(..., ge=1, description="Текущая версия записи для оптимистичной блокировки")


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., gt=0)
    balance: int
    version: int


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


class OrderCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(..., min_length=2, max_length=120)
    amount: int = Field(..., gt=0, le=100000)
    expected_version: int = Field(..., ge=1)
    simulate_failure: bool = Field(default=False)


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    title: str
    amount: int
    status: str
    created_at: datetime


class UserFullSummary(BaseModel):
    id: int
    name: str
    email: str
    balance: int
    display_name: str
    orders_count: int
    total_spent: int


class NPlusOneComparisonResponse(BaseModel):
    users_count: int
    naive_queries_count: int
    naive_duration_ms: float
    optimized_queries_count: int
    optimized_duration_ms: float
    saved_queries: int
    items: list[UserFullSummary]


class ExplainPlanResponse(BaseModel):
    query: str
    uses_index: bool
    plan_steps: list[dict[str, Any]]