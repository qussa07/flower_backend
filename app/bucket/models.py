from datetime import datetime
from sqlalchemy import CheckConstraint, Column, DateTime, Integer, UniqueConstraint, text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base


class Bucket_items(Base):
    __tablename__ = "bucket_items"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    product = relationship("Product")

    @property
    def image_path(self) -> str | None:
        paths = self.product.image_paths if self.product else None
        return paths[0] if paths else None

    __table_args__ = (UniqueConstraint("user_id", "product_id", name="uq_bucket_items_user_product"),
                      CheckConstraint("quantity > 0", name="ck_bucket_items_quantity_positive") )