from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ProfileModel


class ProfileRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_user_id(self, user_id: int) -> ProfileModel | None:
        stmt = select(ProfileModel).where(ProfileModel.user_id == user_id)
        return self.db.scalar(stmt)

    def create_if_missing(self, user_id: int, display_name: str) -> ProfileModel:
        existing = self.get_by_user_id(user_id)
        if existing is not None:
            return existing
        profile = ProfileModel(user_id=user_id, display_name=display_name, bio="", city="")
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(profile)
        return profile

    def update(
        self,
        profile: ProfileModel,
        *,
        display_name: str,
        bio: str,
        city: str,
    ) -> ProfileModel:
        profile.display_name = display_name
        profile.bio = bio
        profile.city = city
        self.db.commit()
        self.db.refresh(profile)
        return profile