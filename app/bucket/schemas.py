from pydantic import BaseModel, Field, StringConstraints, model_validator
from decimal import Decimal
from uuid import UUID





class BucketProductResponse(BaseModel):
    id: UUID
    title: str
    price: Decimal
    count: int


class BucketItem(BaseModel):
    product: BucketProductResponse
    image_path: str | None
    quantity: int = Field(gt=0)


class BucketResponse(BaseModel):
    data: list[BucketItem]


class ValueIntResponse(BaseModel):
    value: int


class ValueResponse(BaseModel):
    value: bool


class SetBucketItemRequest(BaseModel):
    in_cart: bool