from sqlalchemy import func, select, update
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import ProfileModel, UserModel


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_all(self) -> list[UserModel]:
        stmt = select(UserModel).order_by(UserModel.id)
        return list(self.db.scalars(stmt).all())

    def get_all_with_relations_optimized(self) -> list[UserModel]:
        stmt = (
            select(UserModel)
            .options(
                joinedload(UserModel.profile),
                selectinload(UserModel.orders),
            )
            .order_by(UserModel.id)
        )
        return list(self.db.scalars(stmt).unique().all())

    def get_by_id(self, user_id: int) -> UserModel | None:
        stmt = select(UserModel).where(UserModel.id == user_id)
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> UserModel | None:
        normalized = email.strip().lower()
        stmt = select(UserModel).where(func.lower(UserModel.email) == normalized)
        return self.db.scalar(stmt)

    def count_admins(self, exclude_user_id: int | None = None) -> int:
        stmt = select(func.count(UserModel.id)).where(UserModel.role == "admin")
        if exclude_user_id is not None:
            stmt = stmt.where(UserModel.id != exclude_user_id)
        return int(self.db.scalar(stmt) or 0)

    def create_with_profile(
        self,
        *,
        name: str,
        email: str,
        password_hash: str,
        age: int,
        role: str,
    ) -> UserModel:
        user = UserModel(
            name=name,
            email=email,
            password_hash=password_hash,
            age=age,
            role=role,
            balance=1000,
            version=1,
        )
        self.db.add(user)
        self.db.flush()

        profile = ProfileModel(
            user_id=user.id,
            display_name=name,
            bio="",
            city="",
        )
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_with_optimistic_lock(
        self,
        user_id: int,
        *,
        expected_version: int,
        name: str,
        email: str,
        age: int,
        role: str,
    ) -> UserModel | None:
        stmt = (
            update(UserModel)
            .where(UserModel.id == user_id, UserModel.version == expected_version)
            .values(
                name=name,
                email=email,
                age=age,
                role=role,
                version=expected_version + 1,
            )
        )
        result = self.db.execute(stmt)
        if result.rowcount == 0:
            self.db.rollback()
            return None
        self.db.commit()
        return self.get_by_id(user_id)

    def debit_balance_optimistic(
        self,
        user_id: int,
        *,
        amount: int,
        expected_version: int,
    ) -> bool:
        stmt = (
            update(UserModel)
            .where(
                UserModel.id == user_id,
                UserModel.version == expected_version,
                UserModel.balance >= amount,
            )
            .values(
                balance=UserModel.balance - amount,
                version=expected_version + 1,
            )
        )
        result = self.db.execute(stmt)
        return result.rowcount == 1

    def delete(self, user: UserModel) -> None:
        self.db.delete(user)
        self.db.commit()