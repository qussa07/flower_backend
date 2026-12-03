from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload, undefer
from sqlalchemy import or_, func, select
from database import getdb
from app.user.schemas import UserSort, UserRole, UserUpdate, LikeUser, Bucket
from app.product.models import Product
from app.user.models import User, Favorite
import pagination
from sqlalchemy.exc import IntegrityError
import utils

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
        self.db.refresh(user)
        return {"ok": True}



    def create_like(self, form: LikeUser, user: User):
        product = self.db.get(Product, form.product_id)
        if product is None:
            raise HTTPException(404, "Нет такого продукта")
        if product.is_show == False:
            raise HTTPException(403, "Товар скрыт")
        query = self.db.query(Favorite.id).filter(Favorite.product_id == form.product_id, Favorite.user_id == user.id).first()
        if query is not None:
            raise HTTPException(409, "Товар уже в избранном")
        favorite = Favorite(
            product_id=form.product_id,
            user_id=user.id
        )
        self.db.add(favorite)
        try:
            self.db.commit()
        except IntegrityError:
                self.db.rollback()
                raise HTTPException(409, "Товар уже в избранном")
        except Exception:
            self.db.rollback()
            raise HTTPException(503, "Повторите запрос позже.")

        return {"ok": True}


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

        return pagination.paginate(query, page, per_page)


    def delete_favorite(self, user: User, product_id: UUID):
        deleted = (
        self.db.query(Favorite)
        .filter(
            Favorite.product_id == product_id,
            Favorite.user_id == user.id,).delete(synchronize_session=False))

        if deleted == 0:
            raise HTTPException(404, "Запись не обнаружена")

        self.db.commit()
        return {"ok": True}


    def actually_bucket(self, form: Bucket):
        cte = (select(func.unnest(form.product_ids).label("id")).cte("temp_ids"))
        stmt = (select(Product).join(cte, Product.id == cte.c.id))
        result = self.db.execute(stmt).scalars().all()
        return result