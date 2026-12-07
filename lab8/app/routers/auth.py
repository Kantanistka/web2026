from fastapi import APIRouter, Depends, status

from app.dependencies import get_auth_service, get_current_user
from app.models import UserModel
from app.schemas import TokenResponse, UserLogin, UserRegister, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: UserRegister,
    auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:
    return auth_service.register(payload)


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login(
    payload: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    token = auth_service.login(payload)
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
def me(current_user: UserModel = Depends(get_current_user)) -> UserResponse:
    return current_user