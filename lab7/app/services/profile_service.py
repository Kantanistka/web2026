from app.models import ProfileModel, UserModel
from app.repositories.profile_repository import ProfileRepository
from app.schemas import ProfileUpdate


class ProfileService:
    def __init__(self, profile_repo: ProfileRepository) -> None:
        self.profile_repo = profile_repo

    def get_my_profile(self, current_user: UserModel) -> ProfileModel:
        return self.profile_repo.create_if_missing(
            user_id=current_user.id,
            display_name=current_user.name,
        )

    def update_my_profile(
        self,
        current_user: UserModel,
        payload: ProfileUpdate,
    ) -> ProfileModel:
        profile = self.profile_repo.create_if_missing(
            user_id=current_user.id,
            display_name=current_user.name,
        )
        return self.profile_repo.update(
            profile,
            display_name=payload.display_name,
            bio=payload.bio,
            city=payload.city,
        )