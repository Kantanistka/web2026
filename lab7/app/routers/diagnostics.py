from fastapi import APIRouter, Depends, status

from app.dependencies import get_current_user, get_diagnostics_service
from app.models import UserModel
from app.schemas import ExplainPlanResponse, NPlusOneComparisonResponse
from app.services.diagnostics_service import DiagnosticsService

router = APIRouter(prefix="/diagnostics", tags=["diagnostics"])


@router.get("/n-plus-one", response_model=NPlusOneComparisonResponse, status_code=status.HTTP_200_OK)
def check_n_plus_one(
    _: UserModel = Depends(get_current_user),
    diagnostics: DiagnosticsService = Depends(get_diagnostics_service),
) -> NPlusOneComparisonResponse:
    return diagnostics.compare_n_plus_one()


@router.get("/explain", response_model=ExplainPlanResponse, status_code=status.HTTP_200_OK)
def explain_query_plan(
    current_user: UserModel = Depends(get_current_user),
    diagnostics: DiagnosticsService = Depends(get_diagnostics_service),
) -> ExplainPlanResponse:
    return diagnostics.explain_orders_index(current_user.id)


@router.get("/slow-queries", status_code=status.HTTP_200_OK)
def slow_queries(
    _: UserModel = Depends(get_current_user),
    diagnostics: DiagnosticsService = Depends(get_diagnostics_service),
) -> list[dict]:
    return diagnostics.list_slow_queries()