from fastapi import APIRouter, Depends, status

from app.dependencies import get_current_user, get_order_service
from app.models import UserModel
from app.schemas import OrderCreate, OrderResponse
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("/me", response_model=list[OrderResponse], status_code=status.HTTP_200_OK)
def get_my_orders(
    current_user: UserModel = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service),
) -> list[OrderResponse]:
    return order_service.list_my_orders(current_user.id)


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    current_user: UserModel = Depends(get_current_user),
    order_service: OrderService = Depends(get_order_service),
) -> OrderResponse:
    return order_service.create_order_transactional(current_user, payload)