from sqlalchemy.orm import Session

from app.domain.product import Product


def create(db: Session, product: Product) -> Product:
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_all(db: Session) -> list[Product]:
    return db.query(Product).order_by(Product.id.asc()).all()


def get_by_id(db: Session, product_id: int) -> Product | None:
    return db.query(Product).filter(Product.id == product_id).first()


def get_by_id_for_update(db: Session, product_id: int) -> Product | None:
    return db.query(Product).filter(Product.id == product_id).with_for_update().first()


def update(db: Session, product: Product) -> Product:
    db.commit()
    db.refresh(product)
    return product


def delete(db: Session, product: Product) -> None:
    db.delete(product)
    db.commit()
