from sqlalchemy.orm import Session, selectinload, undefer
from sqlalchemy.exc import IntegrityError
from app.bucket.models import Bucket_items
from app.orders.models import OrderItems
from app.product.models import Product
from pagination import paginate
from ..user.models import Favorite, User
from fastapi import HTTPException, UploadFile
from uuid import UUID



class BucketService():
    def __init__(self, db: Session):
        self.db = db

    def get_bucket_items(self, user: User):
        bucket_items = (
            self.db.query(Bucket_items)
            .filter(Bucket_items.user_id == user.id)
            .options(
                selectinload(Bucket_items.product).undefer(Product.title),
                selectinload(Bucket_items.product).undefer(Product.image_paths),
                selectinload(Bucket_items.product).undefer(Product.price),
                selectinload(Bucket_items.product).undefer(Product.count),
            )
            .all()
        )
        if bucket_items is None:
            return paginate({"data": [],
                    "total_price": 0.0})
        return {"data": bucket_items, "total_price": sum(item.product.price * item.quantity for item in bucket_items)}

    def toogle_bucket_item(self, user: User, product_id: UUID):
        bucket_item = (
            self.db.query(Bucket_items)
            .filter(
                Bucket_items.user_id == user.id,
                Bucket_items.product_id == product_id,
            )
            .first()
        )
        if self.db.get(Product, product_id) is None:
            raise HTTPException(404, "Товар не найден")

        if bucket_item:
            self.db.delete(bucket_item)
            self.db.commit()
            return {"value": False}
        else:
            new_bucket_item = Bucket_items(user_id=user.id, product_id=product_id)
            self.db.add(new_bucket_item)
            self.db.commit()
            return {"value": True}
    