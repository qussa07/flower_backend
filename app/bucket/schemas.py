from pydantic import BaseModel, Field, model_validator
from decimal import Decimal
from uuid import UUID





class BucketProductResponse(BaseModel):
    id: UUID
    title: str
    price: Decimal
    count: int


class BucketItem(BucketProductResponse):
    image_paths: list[str] | list[None]
    quantity: int = Field(gt=0)

    @classmethod
    def from_item(cls, item) -> "BucketItem":
        return cls(
            id=item.id,
            quantity=item.quantity,
            product_id=item.product_id,
            user_id=item.user_id,
            created_at=item.created_at,
            price=item.product.price,
            count=item.product.count,
            title=item.product.title,
            image_paths=item.product.image_paths,
        )


class BucketResponse(BaseModel):
    data: list[BucketItem]
    total_price: Decimal


class ValueIntResponse(BaseModel):
    value: int


class ValueResponse(BaseModel):
    value: bool


class SetBucketItemRequest(BaseModel):
    in_cart: bool