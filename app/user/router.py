from fastapi import APIRouter, Depends, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from database import getdb
from .models import User
import utils
from sqlalchemy.exc import IntegrityError
from .schemas import UserUpdate, LikeUser, LikeUserResponse, OkResponse, Bucket, ValueResponse, SetFavoriteRequest
from .schemas import UserResponse, UserUpdate
from .service import UserService, get_user_service
import pagination
from uuid import UUID



router = APIRouter(prefix="/profile", tags=['Profile'])

@router.get("")
def get_profile(user: User = Depends(utils.get_current_user)):
    return jsonable_encoder(user, exclude={"password"})

@router.put("", response_model=OkResponse)
def update_profile(
    form: UserUpdate,
    user: User = Depends(utils.get_current_user),
    service: UserService = Depends(get_user_service),
):
    return service.update_user(form, user.id)

@router.post("/like/{product_id}", response_model=ValueResponse)
def create_like(product_id: UUID, form: SetFavoriteRequest, user: User = Depends(utils.get_current_user), service: UserService = Depends(get_user_service)):
    return service.set_favorite(user, product_id, form.is_favorite)


@router.get("/like", response_model=pagination.Page[LikeUserResponse])
def get_favorite(page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=100), user: User = Depends(utils.get_current_user), service: UserService = Depends(get_user_service)):
    return service.get_favorites(user, page, per_page)

