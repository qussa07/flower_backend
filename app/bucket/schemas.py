from pydantic import BaseModel, ConfigDict, Field, model_validator
from decimal import Decimal
from uuid import UUID





class BucketProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    product_id: UUID = Field(validation_alias="id")
    product_title: str = Field(validation_alias="title")
    product_price: Decimal = Field(validation_alias="price")
    image_paths: list[str]
    count: int


class BucketItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    items: BucketProductResponse = Field(validation_alias="product")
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