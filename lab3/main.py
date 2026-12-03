import logging
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, EmailStr, Field

# Настройка логирования: в консоль и в файл logs/errors.log
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

logger = logging.getLogger("users_api")
logger.setLevel(logging.INFO)
logger.handlers.clear()

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

file_handler = logging.FileHandler(log_dir / "errors.log", encoding="utf-8")
file_handler.setLevel(logging.WARNING)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)

app = FastAPI(
    title="Users CRUD API (Lab 3)",
    description="Лабораторная работа №3: валидация данных, бизнес-правила, обработка 4xx/5xx и логирование",
    version="1.1.0",
)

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
        description="Роль пользователя: user, moderator или admin",
    )


class UserCreate(UserBase):
    pass


class UserUpdate(UserBase):
    pass


class User(UserBase):
    id: int = Field(..., gt=0)


users_db: dict[int, User] = {}
next_id: int = 1


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: list[dict] | None = None,
) -> JSONResponse:
    payload: dict = {
        "error": {
            "code": code,
            "message": message,
        }
    }
    if details is not None:
        payload["error"]["details"] = details
    return JSONResponse(status_code=status_code, content=payload)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    formatted_details = []
    for err in exc.errors():
        field_path = " -> ".join(str(part) for part in err.get("loc", []))
        formatted_details.append(
            {
                "field": field_path,
                "message": err.get("msg", "Invalid value"),
                "type": err.get("type", "validation_error"),
            }
        )

    logger.warning(
        "Validation error on %s %s: %s",
        request.method,
        request.url.path,
        formatted_details,
    )
    return error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        code="VALIDATION_ERROR",
        message="Переданы некорректные данные в запросе",
        details=formatted_details,
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    if exc.status_code >= 500:
        logger.error(
            "Server HTTP error %s on %s %s: %s",
            exc.status_code,
            request.method,
            request.url.path,
            exc.detail,
        )
        code = "INTERNAL_SERVER_ERROR"
    elif exc.status_code == status.HTTP_404_NOT_FOUND:
        logger.warning(
            "Not found (404) on %s %s: %s",
            request.method,
            request.url.path,
            exc.detail,
        )
        code = "NOT_FOUND"
    elif exc.status_code == status.HTTP_409_CONFLICT:
        logger.warning(
            "Business rule conflict (409) on %s %s: %s",
            request.method,
            request.url.path,
            exc.detail,
        )
        code = "BUSINESS_RULE_CONFLICT"
    else:
        logger.warning(
            "Client error (%s) on %s %s: %s",
            exc.status_code,
            request.method,
            request.url.path,
            exc.detail,
        )
        code = "REQUEST_ERROR"

    message = exc.detail if isinstance(exc.detail, str) else "Ошибка обработки запроса"
    return error_response(
        status_code=exc.status_code,
        code=code,
        message=message,
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(
        "Unhandled 500 error on %s %s",
        request.method,
        request.url.path,
    )
    return error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        code="INTERNAL_SERVER_ERROR",
        message="Внутренняя ошибка сервера. Инцидент записан в лог",
    )


def _email_exists(email: str, exclude_user_id: int | None = None) -> bool:
    normalized = email.lower()
    for uid, existing in users_db.items():
        if exclude_user_id is not None and uid == exclude_user_id:
            continue
        if existing.email.lower() == normalized:
            return True
    return False


def _admins_count(exclude_user_id: int | None = None) -> int:
    count = 0
    for uid, existing in users_db.items():
        if exclude_user_id is not None and uid == exclude_user_id:
            continue
        if existing.role == "admin":
            count += 1
    return count


@app.get("/users", response_model=list[User], status_code=status.HTTP_200_OK)
def get_users() -> list[User]:
    return list(users_db.values())


@app.get("/users/{user_id}", response_model=User, status_code=status.HTTP_200_OK)
def get_user(user_id: int) -> User:
    if user_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Идентификатор user_id должен быть положительным числом",
        )
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Пользователь с id={user_id} не найден",
        )
    return users_db[user_id]


@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate) -> User:
    global next_id
    if _email_exists(payload.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Пользователь с email '{payload.email}' уже существует",
        )

    user = User(id=next_id, **payload.model_dump())
    users_db[next_id] = user
    next_id += 1
    logger.info("Created user id=%s with email=%s", user.id, user.email)
    return user


@app.put("/users/{user_id}", response_model=User, status_code=status.HTTP_200_OK)
def update_user(user_id: int, payload: UserUpdate) -> User:
    if user_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Идентификатор user_id должен быть положительным числом",
        )
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Пользователь с id={user_id} не найден",
        )
    if _email_exists(payload.email, exclude_user_id=user_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Email '{payload.email}' уже используется другим пользователем",
        )

    current_user = users_db[user_id]
    if current_user.role == "admin" and payload.role != "admin":
        if _admins_count(exclude_user_id=user_id) == 0:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Нельзя снять роль admin с единственного администратора в системе",
            )

    updated = User(id=user_id, **payload.model_dump())
    users_db[user_id] = updated
    logger.info("Updated user id=%s", user_id)
    return updated


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int) -> None:
    if user_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Идентификатор user_id должен быть положительным числом",
        )
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Пользователь с id={user_id} не найден",
        )

    target_user = users_db[user_id]
    if target_user.role == "admin" and _admins_count(exclude_user_id=user_id) == 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя удалить единственного администратора в системе",
        )

    del users_db[user_id]
    logger.info("Deleted user id=%s", user_id)


@app.get("/debug/error-500")
def trigger_500_error() -> None:
    raise RuntimeError("Тестовая внутренняя ошибка сервера (500)")