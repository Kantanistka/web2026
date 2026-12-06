from unittest.mock import MagicMock

import pytest

from app.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models import UserModel
from app.repositories.user_repository import UserRepository
from app.schemas import UserCreate, UserUpdate
from app.services.user_service import UserService


@pytest.fixture()
def mock_repo() -> MagicMock:
    return MagicMock(spec=UserRepository)


@pytest.fixture()
def service(mock_repo: MagicMock) -> UserService:
    return UserService(repository=mock_repo)


def test_create_user_success_with_mock(service: UserService, mock_repo: MagicMock) -> None:
    mock_repo.get_by_email.return_value = None
    mock_repo.create.return_value = UserModel(
        id=1,
        name="Anna",
        email="anna@example.com",
        age=14,
        role="user",
    )

    payload = UserCreate(name="Anna", email="anna@example.com", age=14, role="user")
    created = service.create_user(payload)

    assert created.id == 1
    assert created.age == 14
    mock_repo.get_by_email.assert_called_once_with("anna@example.com")
    mock_repo.create.assert_called_once()


def test_create_user_duplicate_email_raises_conflict(
    service: UserService, mock_repo: MagicMock
) -> None:
    mock_repo.get_by_email.return_value = UserModel(
        id=1,
        name="Existing",
        email="dup@example.com",
        age=30,
        role="admin",
    )

    payload = UserCreate(name="NewUser", email="dup@example.com", age=20, role="user")

    with pytest.raises(ConflictError) as exc_info:
        service.create_user(payload)

    assert exc_info.value.status_code == 409
    mock_repo.create.assert_not_called()


def test_get_user_invalid_id_raises_bad_request(
    service: UserService, mock_repo: MagicMock
) -> None:
    with pytest.raises(BadRequestError) as exc_info:
        service.get_user(0)

    assert exc_info.value.status_code == 400
    mock_repo.get_by_id.assert_not_called()


def test_get_user_not_found_raises_not_found(
    service: UserService, mock_repo: MagicMock
) -> None:
    mock_repo.get_by_id.return_value = None

    with pytest.raises(NotFoundError) as exc_info:
        service.get_user(999)

    assert exc_info.value.status_code == 404


def test_delete_last_admin_raises_conflict(
    service: UserService, mock_repo: MagicMock
) -> None:
    admin_user = UserModel(
        id=1,
        name="MainAdmin",
        email="admin@example.com",
        age=35,
        role="admin",
    )
    mock_repo.get_by_id.return_value = admin_user
    mock_repo.count_admins.return_value = 0

    with pytest.raises(ConflictError) as exc_info:
        service.delete_user(1)

    assert exc_info.value.status_code == 409
    mock_repo.delete.assert_not_called()


def test_update_user_demote_last_admin_raises_conflict(
    service: UserService, mock_repo: MagicMock
) -> None:
    admin_user = UserModel(
        id=1,
        name="MainAdmin",
        email="admin@example.com",
        age=35,
        role="admin",
    )
    mock_repo.get_by_id.return_value = admin_user
    mock_repo.get_by_email.return_value = admin_user
    mock_repo.count_admins.return_value = 0

    payload = UserUpdate(
        name="MainAdmin",
        email="admin@example.com",
        age=35,
        role="user",
    )

    with pytest.raises(ConflictError) as exc_info:
        service.update_user(1, payload)

    assert exc_info.value.status_code == 409
    mock_repo.update.assert_not_called()