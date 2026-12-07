import logging

import jwt

from app.auth import create_access_token, decode_access_token, hash_password, verify_password
from app.exceptions import ConflictError, UnauthorizedError
from app.models import UserModel
from app.repositories.user_repository import UserRepository
from app.schemas import UserLogin, UserRegister

logger = logging.getLogger("users_api")


class AuthService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    def register(self, payload: UserRegister) -> UserModel:
        if self.user_repo.get_by_email(payload.email) is not None:
            raise ConflictError(f"Пользователь с email '{payload.email}' уже существует")

        user = self.user_repo.create_with_profile(
            name=payload.name,
            email=str(payload.email).lower(),
            password_hash=hash_password(payload.password),
            age=payload.age,
            role=payload.role,
        )
        logger.info("Registered user id=%s email=%s", user.id, user.email)
        return user

    def login(self, payload: UserLogin) -> str:
        user = self.user_repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            logger.warning("Failed login attempt for email=%s", payload.email)
            raise UnauthorizedError("Неверный email или пароль")

        token = create_access_token(user_id=user.id, email=user.email, role=user.role)
        logger.info("User logged in id=%s", user.id)
        return token

    def get_current_user(self, token: str) -> UserModel:
        try:
            claims = decode_access_token(token)
            user_id = int(claims["sub"])
        except (jwt.PyJWTError, KeyError, ValueError) as exc:
            raise UnauthorizedError("Недействительный или просроченный токен") from exc

        user = self.user_repo.get_by_id(user_id)
        if user is None:
            raise UnauthorizedError("Пользователь по токену не найден")
        return user