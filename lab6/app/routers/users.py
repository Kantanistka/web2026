from fastapi import APIRouter, Depends, status

from app.dependencies import get_current_user, get_user_service
from app.models import UserModel
from app.schemas import UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserResponse], status_code=status.HTTP_200_OK)
def get_users(
    _: UserModel = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
) -> list[UserResponse]:
    return service.list_users()


@router.get("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
def get_user(
    user_id: int,
    _: UserModel = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    return service.get_user(user_id)


@router.put("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
def update_user(
    user_id: int,
    payload: UserUpdate,
    _: UserModel = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    return service.update_user(user_id, payload)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    _: UserModel = Depends(get_current_user),
    service: UserService = Depends(get_user_service),
) -> None:
    service.delete_user(user_id)