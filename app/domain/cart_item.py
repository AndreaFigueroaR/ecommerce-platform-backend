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

    Los campos title y unitPrice son snapshots: guardan el valor del producto
    en el momento en que fue agregado al carrito. No se actualizan si el
    producto original cambia.
    """

    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    userId = Column("user_id", Integer, nullable=False)
    productId = Column("product_id", Integer, ForeignKey("products.id"), nullable=False)
    title = Column(String, nullable=False)
    unitPrice = Column("unit_price", Numeric(10, 2), nullable=False)
    addedAt = Column("added_at", DateTime, nullable=False, server_default=func.now())

    def __repr__(self):
        return (
            f"<CartItem(id={self.id}, userId={self.userId}, "
            f"productId={self.productId}, unitPrice={self.unitPrice})>"
        )
