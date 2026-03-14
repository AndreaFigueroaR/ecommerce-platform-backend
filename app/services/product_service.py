from sqlalchemy.orm import Session

from app.domain.product import Product
from app.dtos.product_dto import CreateProductRequest, UpdateProductRequest


def create_product(db: Session, data: CreateProductRequest) -> Product:
    product = Product(
        seller_id=data.seller_id,
        title=data.title,
        description=data.description,
        price=data.price,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_all_products(db: Session) -> list[Product]:
    return db.query(Product).order_by(Product.id.asc()).all()


def get_product_by_id(db: Session, product_id: int) -> Product | None:
    return db.query(Product).filter(Product.id == product_id).first()


def update_product(
    db: Session, product_id: int, data: UpdateProductRequest
) -> Product | None:
    product = get_product_by_id(db, product_id)
    if product is None:
        return None
    product.title = data.title
    product.description = data.description
    product.price = data.price
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> bool:
    product = get_product_by_id(db, product_id)
    if product is None:
        return False
    db.delete(product)
    db.commit()
    return True
