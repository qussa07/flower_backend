from app.orders.schemas import OrderResponse
from app.staff.models import CompletionStatusEnum
from pydantic import BaseModel


class StaffOrderResponse(OrderResponse):
    completion_status: CompletionStatusEnum


class StatsResponse(BaseModel):
    total_users: int
    total_products: int
    total_categories: int
    total_orders: int


class OkResponse(BaseModel):
    ok: bool