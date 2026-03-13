from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.sql import func
from app.core.database import Base

class Product(Base):
    """Modelo del catálogo de productos de un vendedor."""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sellerId = Column("seller_id", Integer, nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    createdAt = Column("created_at", DateTime, nullable=False, server_default=func.now())
    updatedAt = Column(
        "updated_at", DateTime, nullable=False, server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint("price >= 0.01", name="ck_products_price_min"),
    )

    def __repr__(self):
        return f"<Product(id={self.id}, title='{self.title}', price={self.price})>"
