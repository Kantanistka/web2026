from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import OrderModel


class OrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add_order(self, *, user_id: int, title: str, amount: int) -> OrderModel:
        order = OrderModel(
            user_id=user_id,
            title=title,
            amount=amount,
            status="paid",
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(order)
        self.db.flush()
        return order

    def get_by_user_and_status(self, user_id: int, status: str = "paid") -> list[OrderModel]:
        stmt = (
            select(OrderModel)
            .where(OrderModel.user_id == user_id, OrderModel.status == status)
            .order_by(OrderModel.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())