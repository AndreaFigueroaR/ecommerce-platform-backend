from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.sql import func
from app.core.database import Base


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column("user_id", Integer, nullable=False)
    product_id = Column(
        "product_id",
        Integer,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    title = Column(String, nullable=False)
    unit_price = Column("unit_price", Numeric(10, 2), nullable=False)
    added_at = Column("added_at", DateTime, nullable=False, server_default=func.now())

    def __repr__(self):
        return (
            f"<CartItem(id={self.id}, user_id={self.user_id}, "
            f"product_id={self.product_id}, unit_price={self.unit_price})>"
        )
