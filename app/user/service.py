from itertools import product
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload, undefer
from sqlalchemy import delete, or_, func, select
from app.bucket.models import Bucket_items
from database import getdb
from app.user.schemas import LikeUserResponse, UserSort, UserRole, UserUpdate, LikeUser, Bucket
from app.product.models import Product
from app.user.models import User, Favorite
import pagination
from sqlalchemy.exc import IntegrityError
import utils
from sqlalchemy.dialects.postgresql import insert

router = APIRouter(prefix="/staff", tags=["Staff"])


def get_user_service(db: Session = Depends(getdb)):
    return UserService(db)



class UserService:
    def __init__(self, db):
        self.db = db


    def get_users(self, page: int, perPage: int, search: str = "", role: UserRole = None, sort: UserSort = "new"):
        ordering = {
        "asc": User.name.asc(),
        "desc": User.name.desc(),
        "new": User.created_at.desc(),
        "old": User.created_at.asc(),
        }

        query = self.db.query(User)

        if role is not None:
            query = query.filter(User.role == role)

        if search:
            query = query.filter(
                or_(
                    User.name.ilike(f"%{search}%"),
                    User.email.ilike(f"%{search}%"),
                )
            )

        return pagination.paginate(
            query
            .order_by(ordering[sort], User.id.asc()), page, perPage)


    def update_user(self, form: UserUpdate, user_id: UUID) -> User:
        changing_password = form.password is not None
        user = self.db.get(
            User,
            user_id,
            with_for_update=changing_password,
            populate_existing=changing_password,
        )
        if user is None:
            raise HTTPException(404, "Пользователь не найден")

        if form.password is not None and form.current_password is not None:
            if not utils.verify_password(form.current_password, user.password):
                raise HTTPException(400, "Текущий пароль неверный")
            user.password = utils.hashed_password(form.password)

        if form.name is not None:
            user.name = form.name

        self.db.commit()
        return {"ok": True}




    def set_favorite(self, user: User, product_id: UUID, is_favorite: bool):
        if is_favorite:
            if self.db.get(Product, product_id) is None:
                raise HTTPException(404, "Товар не найден")

            stmt = (
                insert(Favorite)
                .values(user_id=user.id, product_id=product_id)
                .on_conflict_do_nothing(
                    index_elements=[Favorite.user_id, Favorite.product_id]
                )
            )
        else:
            stmt = delete(Favorite).where(
                Favorite.user_id == user.id,
                Favorite.product_id == product_id,
            )

        self.db.execute(stmt)
        self.db.commit()
        return {"value": is_favorite}


    def get_favorites(self, user: User, page: int, per_page: int):
        favorites = (
        self.db.query(
            Favorite.product_id,
            func.max(Favorite.created_at).label("added_at"),
        )
        .filter(Favorite.user_id == user.id)
        .group_by(Favorite.product_id)
        .subquery()
    )
        query = (self.db.query(Product).join(favorites, favorites.c.product_id == Product.id)
                 .filter(Product.is_show.is_(True))
                 .options(undefer(Product.category_title))
                 .order_by(favorites.c.added_at.desc().nulls_last(), Product.id))

        result = pagination.paginate(query, page, per_page)
        products = result["data"]

        if products:
            stmt = select(Bucket_items.product_id).where(
                Bucket_items.user_id == user.id,
                Bucket_items.product_id.in_([product.id for product in products]),)
            
            cart_ids = set(self.db.scalars(stmt))

            result["data"] = [
                LikeUserResponse.model_validate(
                    product, from_attributes=True
                ).model_copy(update={"in_cart": product.id in cart_ids})
                for product in products]

        return result

    def actually_bucket(self, form: Bucket):
        cte = (select(func.unnest(form.product_ids).label("id")).cte("temp_ids"))
        stmt = (select(Product).join(cte, Product.id == cte.c.id))
        result = self.db.execute(stmt).scalars().all()
        return result