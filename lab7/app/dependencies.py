from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import UnauthorizedError
from app.models import UserModel
from app.repositories.order_repository import OrderRepository
from app.repositories.profile_repository import ProfileRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.diagnostics_service import DiagnosticsService
from app.services.order_service import OrderService
from app.services.profile_service import ProfileService
from app.services.user_service import UserService

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return UserRepository(db=db)


def get_profile_repository(db: Session = Depends(get_db)) -> ProfileRepository:
    return ProfileRepository(db=db)


def get_order_repository(db: Session = Depends(get_db)) -> OrderRepository:
    return OrderRepository(db=db)


def get_auth_service(
    user_repo: UserRepository = Depends(get_user_repository),
) -> AuthService:
    return AuthService(user_repo=user_repo)


def get_user_service(
    repository: UserRepository = Depends(get_user_repository),
) -> UserService:
    return UserService(repository=repository)


def get_profile_service(
    profile_repo: ProfileRepository = Depends(get_profile_repository),
) -> ProfileService:
    return ProfileService(profile_repo=profile_repo)


def get_order_service(
    db: Session = Depends(get_db),
    user_repo: UserRepository = Depends(get_user_repository),
    order_repo: OrderRepository = Depends(get_order_repository),
) -> OrderService:
    return OrderService(db=db, user_repo=user_repo, order_repo=order_repo)


def get_diagnostics_service(
    db: Session = Depends(get_db),
    user_repo: UserRepository = Depends(get_user_repository),
    profile_repo: ProfileRepository = Depends(get_profile_repository),
    order_repo: OrderRepository = Depends(get_order_repository),
) -> DiagnosticsService:
    return DiagnosticsService(
        db=db,
        user_repo=user_repo,
        profile_repo=profile_repo,
        order_repo=order_repo,
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> UserModel:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Передайте заголовок Authorization: Bearer <token>")
    return auth_service.get_current_user(credentials.credentials)