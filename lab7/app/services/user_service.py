import logging

from app.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models import UserModel
from app.repositories.user_repository import UserRepository
from app.schemas import UserUpdate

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

    def update_user(self, user_id: int, payload: UserUpdate) -> UserModel:
        self._validate_id(user_id)
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"Пользователь с id={user_id} не найден")

        duplicate = self.repository.get_by_email(payload.email)
        if duplicate is not None and duplicate.id != user_id:
            raise ConflictError(f"Email '{payload.email}' уже используется другим пользователем")

        if user.role == "admin" and payload.role != "admin":
            if self.repository.count_admins(exclude_user_id=user_id) == 0:
                raise ConflictError("Нельзя снять роль admin с единственного администратора")

        updated = self.repository.update_with_optimistic_lock(
            user_id,
            expected_version=payload.expected_version,
            name=payload.name,
            email=str(payload.email).lower(),
            age=payload.age,
            role=payload.role,
        )
        if updated is None:
            raise ConflictError(
                f"Конкурентное изменение: версия пользователя не совпадает с expected_version={payload.expected_version}"
            )
        logger.info("Updated user id=%s to version=%s", updated.id, updated.version)
        return updated

    def delete_user(self, user_id: int) -> None:
        self._validate_id(user_id)
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"Пользователь с id={user_id} не найден")

        if user.role == "admin" and self.repository.count_admins(exclude_user_id=user_id) == 0:
            raise ConflictError("Нельзя удалить единственного администратора")

        self.repository.delete(user)