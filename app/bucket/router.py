from unittest import result

from fastapi import APIRouter, Depends, HTTPException, UploadFile, Query, File
from sqlalchemy.orm import Session
from app.bucket.schemas import BucketResponse, OkResponse, SetBucketItemRequest, ValueIntResponse, ValueResponse
from database import getdb, get_redis
from app.user.models import User
from typing import Annotated, Literal
from decimal import Decimal
from uuid import UUID
import utils
from .service import BucketService
from pagination import Page



router = APIRouter(prefix="/bucket", tags=['Bucket'])


def get_user_service(db: Session = Depends(getdb)):
    return BucketService(db)


@router.get("", response_model=BucketResponse)
def get_buket_items(user: User = Depends(utils.get_current_user), service: BucketService = Depends(get_user_service)):
    return service.get_bucket_items(user)


@router.post("/{product_id}", response_model=ValueResponse)
def set_bucket_item(product_id: UUID, form: SetBucketItemRequest, user: User = Depends(utils.get_current_user), 
                    service: BucketService = Depends(get_user_service),):
    return service.set_bucket_item(user, product_id, form.in_cart)

@router.post("/increment/{product_id}", response_model=ValueIntResponse)
def increment_bucket_item(product_id: UUID, user: User = Depends(utils.get_current_user), service: BucketService = Depends(get_user_service)):
    return service.increment_bucket_item(user, product_id)

@router.post("/decrement/{product_id}", response_model=ValueIntResponse)
def decrement_bucket_item(product_id: UUID, user: User = Depends(utils.get_current_user), service: BucketService = Depends(get_user_service)):
    return service.decrement_bucket_item(user, product_id)