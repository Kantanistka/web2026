import logging

from sqlalchemy.orm import Session

from app.exceptions import BadRequestError, ConflictError
from app.models import OrderModel, UserModel
from app.repositories.order_repository import OrderRepository
from app.repositories.user_repository import UserRepository
from app.schemas import OrderCreate

logger = logging.getLogger("users_api")


class OrderService:
    def __init__(
        self,
        db: Session,
        user_repo: UserRepository,
        order_repo: OrderRepository,
    ) -> None:
        self.db = db
        self.user_repo = user_repo
        self.order_repo = order_repo

    def list_my_orders(self, user_id: int) -> list[OrderModel]:
        return self.order_repo.get_by_user_and_status(user_id=user_id, status="paid")

    def create_order_transactional(
        self,
        current_user: UserModel,
        payload: OrderCreate,
    ) -> OrderModel:
        try:
            fresh_user = self.user_repo.get_by_id(current_user.id)
            if fresh_user is None:
                raise BadRequestError("Пользователь не найден")

            if fresh_user.version != payload.expected_version:
                raise ConflictError(
                    f"Конкурентное изменение: ожидалась версия {payload.expected_version}, "
                    f"актуальная версия в БД — {fresh_user.version}"
                )

            if fresh_user.balance < payload.amount:
                raise BadRequestError(
                    f"Недостаточно средств: баланс {fresh_user.balance}, стоимость {payload.amount}"
                )

            debited = self.user_repo.debit_balance_optimistic(
                fresh_user.id,
                amount=payload.amount,
                expected_version=payload.expected_version,
            )
            if not debited:
                raise ConflictError(
                    "Не удалось списать баланс из-за конкурентного обновления или нехватки средств"
                )

            order = self.order_repo.add_order(
                user_id=fresh_user.id,
                title=payload.title,
                amount=payload.amount,
            )

            if payload.simulate_failure:
                raise RuntimeError("Искусственный сбой внутри транзакции для демонстрации ROLLBACK")

            self.db.commit()
            self.db.refresh(order)
            logger.info(
                "Transaction committed: order_id=%s user_id=%s amount=%s",
                order.id,
                fresh_user.id,
                payload.amount,
            )
            return order
        except Exception:
            self.db.rollback()
            logger.warning(
                "Transaction rolled back for user_id=%s title=%s",
                current_user.id,
                payload.title,
            )
            raise