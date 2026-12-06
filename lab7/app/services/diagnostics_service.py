import time

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models import UserModel
from app.query_profiler import (
    get_query_count,
    get_slow_queries,
    reset_query_counting,
    start_query_counting,
)
from app.repositories.order_repository import OrderRepository
from app.repositories.profile_repository import ProfileRepository
from app.repositories.user_repository import UserRepository
from app.schemas import ExplainPlanResponse, NPlusOneComparisonResponse, UserFullSummary


class DiagnosticsService:
    def __init__(
        self,
        db: Session,
        user_repo: UserRepository,
        profile_repo: ProfileRepository,
        order_repo: OrderRepository,
    ) -> None:
        self.db = db
        self.user_repo = user_repo
        self.profile_repo = profile_repo
        self.order_repo = order_repo

    def compare_n_plus_one(self) -> NPlusOneComparisonResponse:
        self.db.expire_all()
        token_naive = start_query_counting()
        t0 = time.perf_counter()
        try:
            users = self.user_repo.get_all()
            for u in users:
                _ = self.profile_repo.get_by_user_id(u.id)
                _ = self.order_repo.get_by_user_and_status(u.id, "paid")
            naive_queries = get_query_count()
        finally:
            reset_query_counting(token_naive)
        naive_ms = (time.perf_counter() - t0) * 1000.0

        self.db.expire_all()
        token_opt = start_query_counting()
        t1 = time.perf_counter()
        try:
            opt_users: list[UserModel] = self.user_repo.get_all_with_relations_optimized()
            summaries = [
                UserFullSummary(
                    id=u.id,
                    name=u.name,
                    email=u.email,
                    balance=u.balance,
                    display_name=u.profile.display_name if u.profile else u.name,
                    orders_count=len(u.orders),
                    total_spent=sum(o.amount for o in u.orders),
                )
                for u in opt_users
            ]
            optimized_queries = get_query_count()
        finally:
            reset_query_counting(token_opt)
        optimized_ms = (time.perf_counter() - t1) * 1000.0

        return NPlusOneComparisonResponse(
            users_count=len(summaries),
            naive_queries_count=naive_queries,
            naive_duration_ms=round(naive_ms, 3),
            optimized_queries_count=optimized_queries,
            optimized_duration_ms=round(optimized_ms, 3),
            saved_queries=max(0, naive_queries - optimized_queries),
            items=summaries,
        )

    def explain_orders_index(self, user_id: int) -> ExplainPlanResponse:
        sql = (
            "EXPLAIN QUERY PLAN "
            "SELECT id, title, amount, created_at FROM orders "
            "WHERE user_id = :uid AND status = 'paid' "
            "ORDER BY created_at DESC"
        )
        rows = self.db.execute(text(sql), {"uid": user_id}).mappings().all()
        steps = [dict(r) for r in rows]
        uses_index = any(
            "ix_orders_user_status_created" in str(step.get("detail", ""))
            for step in steps
        )
        return ExplainPlanResponse(
            query="SELECT id, title, amount, created_at FROM orders WHERE user_id = :uid AND status = 'paid' ORDER BY created_at DESC",
            uses_index=uses_index,
            plan_steps=steps,
        )

    def list_slow_queries(self) -> list[dict]:
        return get_slow_queries()