from fastapi import APIRouter, Depends, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from database import getdb
from .models import User
import utils
from sqlalchemy.exc import IntegrityError
from .schemas import UserUpdate, LikeUser, LikeUserResponse, OkResponse, Bucket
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

@router.post("/like", response_model=OkResponse)
def create_like(form: LikeUser,user: User = Depends(utils.get_current_user), service: UserService = Depends(get_user_service),):
    return service.create_like(form, user)


@router.get("/like", response_model=pagination.Page[LikeUserResponse])
def get_favorite(page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=100), user: User = Depends(utils.get_current_user), service: UserService = Depends(get_user_service)):
    return service.get_favorite(user, page, per_page)


@router.delete("/like", response_model=OkResponse)
def delete_favorite(product_id: UUID = Query(), user: User = Depends(utils.get_current_user), service: UserService = Depends(get_user_service)):
    return service.delete_favorite(user, product_id)

@router.post("/actually_bucket")
def actually_bucket(form: Bucket, service: UserService = Depends(get_user_service)):
    return service.actually_bucket(form)

"""@router.put("")
def update_profile(
    form: UserUpdate,
    user: User = Depends(utils.get_current_user),
    db: Session = Depends(getdb),
):
    changes = form.model_dump(exclude_unset=True)
    if "email" in changes:
        existing = db.query(User).filter(
            User.email == changes["email"], User.id != user.id
        ).first()
        if existing:
            raise HTTPException(status_code=409, detail="Этот email уже используется")

    for field, value in changes.items():
        if field == "password":
            value = utils.hashed_password(value)
        setattr(user, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(status_code=409, detail="Этот email уже используется") from exc
        raise
    db.refresh(user)
    return jsonable_encoder(user, exclude={"password"})"""
