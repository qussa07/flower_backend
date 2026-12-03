from pydantic import BaseModel, Field, StringConstraints, model_validator
from decimal import Decimal
from uuid import UUID

from app.product.schemas import BaseProductResponse


class BucketItem(BaseModel):
    product: BaseProductResponse
    quantity: int = Field(gt=0, le=100)


class BucketResponse(BaseModel):
    data: list[BucketItem]
    total_price: Decimal
