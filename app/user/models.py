
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, Index, String, func, text, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from database import Base
from .schemas import UserRole


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    email = Column(String(254), nullable=False, unique=True)
    email_verified_at = Column(DateTime(timezone=True), nullable=True)
    password = Column(String(60), nullable=False)
    name = Column(String(30), nullable=False)
    role = Column(Enum(UserRole, name="user_role"), nullable=False, default=UserRole.CUSTOMER)
    created_at = Column(DateTime, default=datetime.utcnow)

    favorite = relationship(
        "Favorite",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        Index("uq_users_email_lower", func.lower(email), unique=True),
    )



class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    product_id = Column(UUID, nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)  

    user = relationship("User", back_populates="favorite")

    __table_args__ = (UniqueConstraint("user_id", "product_id", name="uq_favorites_user_product"), )

    