from pydantic import BaseModel, Field, model_validator
from decimal import Decimal
from uuid import UUID





class BucketProductResponse(BaseModel):
    id: UUID
    title: str
    price: Decimal
    image_paths: list[str]
    count: int


class BucketItem(BaseModel):
    product: BucketProductResponse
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