import logging

from app.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models import UserModel
from app.repositories.user_repository import UserRepository
from app.schemas import UserCreate, UserUpdate

logger = logging.getLogger("users_api")


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    @staticmethod
    def _validate_id(user_id: int) -> None:
        if user_id <= 0:
            raise BadRequestError("Идентификатор user_id должен быть положительным числом")

    def list_users(self) -> list[UserModel]:
        return self.repository.get_all()

    def get_user(self, user_id: int) -> UserModel:
        self._validate_id(user_id)
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"Пользователь с id={user_id} не найден")
        return user

    def create_user(self, payload: UserCreate) -> UserModel:
        existing = self.repository.get_by_email(payload.email)
        if existing is not None:
            raise ConflictError(f"Пользователь с email '{payload.email}' уже существует")

        created = self.repository.create(
            name=payload.name,
            email=str(payload.email),
            age=payload.age,
            role=payload.role,
        )
        logger.info("Created user id=%s with email=%s", created.id, created.email)
        return created

    def update_user(self, user_id: int, payload: UserUpdate) -> UserModel:
        self._validate_id(user_id)
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"Пользователь с id={user_id} не найден")

        duplicate = self.repository.get_by_email(payload.email)
        if duplicate is not None and duplicate.id != user_id:
            raise ConflictError(
                f"Email '{payload.email}' уже используется другим пользователем"
            )

        if user.role == "admin" and payload.role != "admin":
            if self.repository.count_admins(exclude_user_id=user_id) == 0:
                raise ConflictError(
                    "Нельзя снять роль admin с единственного администратора в системе"
                )

        updated = self.repository.update(
            user,
            name=payload.name,
            email=str(payload.email),
            age=payload.age,
            role=payload.role,
        )
        logger.info("Updated user id=%s", updated.id)
        return updated

    def delete_user(self, user_id: int) -> None:
        self._validate_id(user_id)
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"Пользователь с id={user_id} не найден")

        if user.role == "admin" and self.repository.count_admins(exclude_user_id=user_id) == 0:
            raise ConflictError(
                "Нельзя удалить единственного администратора в системе"
            )

        self.repository.delete(user)
        logger.info("Deleted user id=%s", user_id)