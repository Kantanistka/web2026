from fastapi import APIRouter, Depends, status

from app.dependencies import get_current_user, get_profile_service
from app.models import UserModel
from app.schemas import ProfileResponse, ProfileUpdate
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("/me", response_model=ProfileResponse, status_code=status.HTTP_200_OK)
def get_my_profile(
    current_user: UserModel = Depends(get_current_user),
    profile_service: ProfileService = Depends(get_profile_service),
) -> ProfileResponse:
    return profile_service.get_my_profile(current_user)


@router.put("/me", response_model=ProfileResponse, status_code=status.HTTP_200_OK)
def update_my_profile(
    payload: ProfileUpdate,
    current_user: UserModel = Depends(get_current_user),
    profile_service: ProfileService = Depends(get_profile_service),
) -> ProfileResponse:
    return profile_service.update_my_profile(current_user, payload)