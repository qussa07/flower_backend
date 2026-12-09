from enum import Enum

from app.orders.schemas import OrderResponseAll, OrderItemResponse
from app.staff.models import CompletionStatusEnum
from pydantic import BaseModel, Field

from app.user.schemas import UserRole


class StaffOrderItemResponse(OrderItemResponse):
    image_path: str | None

class StaffOrderResponse(OrderResponseAll):
    completion_status: CompletionStatusEnum


class StatsResponse(BaseModel):
    total_users: int
    total_products: int
    total_categories: int
    total_orders: int


class OkResponse(BaseModel):
    ok: bool



class UserUpdateForm(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=30)
    role: UserRole | None = None