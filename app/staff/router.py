from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, Header, Query, WebSocketException, status
from sqlalchemy.orm import Session
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from app.staff.websocket import manager
from database import getdb
from app.product.schemas import ProductSort, ProductResponse
from app.user.service import UserService, get_user_service
from app.staff.schemas import StaffOrderResponse, StatsResponse, OkResponse, UserUpdateForm
from app.staff.service import StaffOrdersService
from app.user.models import User
from app.user.schemas import UserResponse, UserSort, UserRole
import pagination
from utils import require_staff, require_staff_ws, require_admin
from app.staff.socketio_server import STAFF_ROOM, sio
from decimal import Decimal

router = APIRouter(prefix="/staff", tags=["Staff"])


def get_staff_service(db: Session = Depends(getdb)):
    return StaffOrdersService(db)


@router.get("/orders", response_model=pagination.Page[StaffOrderResponse])
def get_orders(
    user: User = Depends(require_staff),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    service: StaffOrdersService = Depends(get_staff_service),
):
    return service.get_orders(page, per_page)

@router.get("/users",response_model=pagination.Page[UserResponse], dependencies=[Depends(require_staff)])
def get_users(page: int= Query(1, ge=1),
    perPage: int = Query(20, ge=1, le=100),
    search: str = "",
    role: UserRole | None = None,
    sort: UserSort = "new",
    service: UserService = Depends(get_user_service)):
    return service.get_users(page, perPage, search, role, sort)


@router.post("/orders/{order_id}/complete", response_model=StaffOrderResponse)
async def complete_order(
    order_id: UUID,
    user: User = Depends(require_staff),
    service: StaffOrdersService = Depends(get_staff_service),
):
    order = await run_in_threadpool(
        service.complete_order,
        order_id
    )

    await sio.emit("orders.updated", {}, room=STAFF_ROOM)

    return order

@router.get("/stats",response_model=StatsResponse, dependencies=[Depends(require_staff)])
def get_stats(service: StaffOrdersService = Depends(get_staff_service)):
    return service.stats()

@router.get("/products", response_model=pagination.Page[ProductResponse])
def get_products(page: int = Query(1, ge=1),
    user: User = Depends(require_staff),
    perPage: int = Query(20, ge=1, le=100),
    search: str | None = None,
    min_price: Decimal | None = Query(None, ge=0),
    max_price: Decimal | None = Query(None, ge=0),
    sort: ProductSort | None = None,
    category_ids: list[UUID] | None = Query(default=None),
    is_ready: bool = False,
    is_not_show: bool = False,
    service: StaffOrdersService = Depends(get_staff_service)):
    return service.get_products(page=page, perPage=perPage, search=search, min_price=min_price, max_price=max_price, category_ids=category_ids, sort=sort, is_ready=is_ready
                                , is_not_show=is_not_show)


@router.post("/users/{user_id}", response_model=OkResponse)
def update_user(user_id: UUID, form: UserUpdateForm, requester: User = Depends(require_admin), service: StaffOrdersService = Depends(get_staff_service)):
    return service.update_user(form, requester, user_id)

@router.websocket("/ws")
async def staff_websocket(
    websocket: WebSocket,
    user_id: UUID = Depends(require_staff_ws),
):
    
    await manager.connect(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(websocket)


@router.get("/users/{user_id}", response_model=UserResponse, dependencies=[Depends(require_staff)])
def get_staff_user(
    user_id: UUID,
    service: StaffOrdersService = Depends(get_staff_service)
):
    return service.get_user(user_id)

@router.get("/products/{product_id}", response_model=ProductResponse, dependencies=[Depends(require_staff)])
def get_staff_product(
    product_id: UUID,
    service: StaffOrdersService = Depends(get_staff_service)
):
    return service.get_product(product_id)