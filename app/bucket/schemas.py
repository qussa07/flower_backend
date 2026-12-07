from pydantic import BaseModel, Field, StringConstraints, model_validator
from decimal import Decimal
from uuid import UUID

from app.product.schemas import BaseProductResponse


class BucketItem(BaseModel):
    product: BaseProductResponse
    quantity: int = Field(gt=0)


class BucketResponse(BaseModel):
    data: list[BucketItem]
    total_price: Decimal


class ValueIntResponse(BaseModel):
    value: int


class ValueResponse(BaseModel):
    value: bool


class SetBucketItemRequest(BaseModel):
    in_cart: bool