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
    """
    Elemento de un carrito de compras.

    Los campos title y unit_price son snapshots: guardan el valor del producto
    en el momento en que fue agregado al carrito. No se actualizan si el
    producto original cambia.
    """

    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    title = Column(String, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    added_at = Column(DateTime, nullable=False, server_default=func.now())

    def __repr__(self):
        return (
            f"<CartItem(id={self.id}, user_id={self.user_id}, "
            f"product_id={self.product_id}, unit_price={self.unit_price})>"
        )
