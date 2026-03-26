from sqlalchemy.orm import Session

from app.domain.product import Product
from app.domain.exceptions import ProductNotFoundException
from app.dtos.product_dto import CreateProductRequest, UpdateProductRequest
from app.repositories import product_repository


def create_product(db: Session, data: CreateProductRequest) -> Product:
    product = Product(
        seller_id=data.seller_id,
        title=data.title,
        description=data.description,
        price=data.price,
    )
    return product_repository.create(db, product)


def get_all_products(db: Session) -> list[Product]:
    return product_repository.get_all(db)


def get_product_by_id(db: Session, product_id: int) -> Product:
    product = product_repository.get_by_id(db, product_id)
    if product is None:
        raise ProductNotFoundException(product_id)
    return product


def update_product(db: Session, product_id: int, data: UpdateProductRequest) -> Product:
    product = product_repository.get_by_id_for_update(db, product_id)
    if product is None:
        raise ProductNotFoundException(product_id)
    product.title = data.title
    product.description = data.description
    product.price = data.price
    return product_repository.update(db, product)


def delete_product(db: Session, product_id: int) -> None:
    product = product_repository.get_by_id_for_update(db, product_id)
    if product is None:
        raise ProductNotFoundException(product_id)
    product_repository.delete(db, product)
