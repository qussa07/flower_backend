from sqlalchemy.orm import Session, joinedload, selectinload, undefer
from sqlalchemy.exc import IntegrityError
from app.bucket.models import Bucket_items
from app.orders.models import OrderItems
from app.product.models import Product
from pagination import paginate
from ..user.models import Favorite, User
from fastapi import HTTPException, UploadFile
from uuid import UUID
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from app.bucket.schemas import BucketItem, BucketResponse


class BucketService():
    def __init__(self, db: Session):
        self.db = db

    def get_bucket_items(self, user: User):
        bucket_items = (
            self.db.query(Bucket_items)
            .filter(Bucket_items.user_id == user.id)
            .options(
                selectinload(Bucket_items.product).load_only(Product.title, Product.id, 
                                                             Product.price, Product.count, Product.image_paths)
            ).order_by(Bucket_items.created_at.desc().nullslast(),
                        Bucket_items.id.asc())
            .all()
        )
        if not bucket_items:
            return {"data": [],
                    "total_price": 0.0}
        data = [BucketItem.from_item(i) for i in bucket_items]
        total_price = sum((i.product.price * i.quantity for i in bucket_items))

        return BucketResponse(data=data, total_price=total_price)

    def set_bucket_item(self, user: User, product_id: UUID, in_cart: bool):
        if in_cart:
            if self.db.get(Product, product_id) is None:
                raise HTTPException(404, "Товар не найден")

            stmt = (
                insert(Bucket_items)
                .values(user_id=user.id, product_id=product_id, quantity=1)
                .on_conflict_do_nothing(
                    index_elements=[Bucket_items.user_id, Bucket_items.product_id]
                )
            )
        else:
            stmt = delete(Bucket_items).where(
                Bucket_items.user_id == user.id,
                Bucket_items.product_id == product_id,
            )

        self.db.execute(stmt)
        self.db.commit()
        return {"value": in_cart}


    def increment_bucket_item(self, user: User, product_id: UUID):
        bucket_item = (
            self.db.query(Bucket_items)
            .filter(
                Bucket_items.user_id == user.id,
                Bucket_items.product_id == product_id,
            )
            .with_for_update(of=Bucket_items)
            .first())
        if bucket_item is None:
            raise HTTPException(404, "Товар не найден")
        if bucket_item.quantity >= bucket_item.product.count:
            raise HTTPException(409, "Достигнут доступный остаток товара")

        bucket_item.quantity += 1
        self.db.commit()
        return {"value": bucket_item.quantity}

    def decrement_bucket_item(self, user: User, product_id: UUID):
        bucket_item = (
            self.db.query(Bucket_items)
            .options(joinedload(Bucket_items.product))
            .filter(
                Bucket_items.user_id == user.id,
                Bucket_items.product_id == product_id,
            )
            .with_for_update(of=Bucket_items)
            .first()
        )
        if bucket_item is None:
            raise HTTPException(404, "Товар не найден")

        if bucket_item.quantity > 1:
            bucket_item.quantity -= 1
            self.db.commit()
        else:
            self.db.delete(bucket_item)
            self.db.commit()
            return {"value": 0}
        return {"value": bucket_item.quantity}


    def delete_all_bucket_items(self, user: User):
        self.db.query(Bucket_items).filter(Bucket_items.user_id == user.id).delete()
        self.db.commit()



    def delete_bucket_item(self, user: User, product_id: UUID):
        bucket_item = (
            self.db.query(Bucket_items)
            .filter(
                Bucket_items.user_id == user.id,
                Bucket_items.product_id == product_id,
            )
            .first()
        )
        if bucket_item is None:
            raise HTTPException(404, "Товар не найден")

        self.db.delete(bucket_item)
        self.db.commit()