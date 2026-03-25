from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Response, Path
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dtos.product_dto import (
    CreateProductRequest,
    ProductDataResponse,
    ProductListResponse,
    ProductResponse,
    UpdateProductRequest,
)
from app.services import product_service

products_router = APIRouter(prefix="/products", tags=["Products"])


@products_router.post(
    "",
    summary="Create a new product",
    status_code=201,
    response_model=ProductDataResponse,
)
def create_product(body: CreateProductRequest, db: Session = Depends(get_db)):
    product = product_service.create_product(db, body)
    return {"data": ProductResponse.model_validate(product)}


@products_router.get("", response_model=ProductListResponse)
def get_all_products(db: Session = Depends(get_db)):
    products = product_service.get_all_products(db)
    return {"data": [ProductResponse.model_validate(p) for p in products]}


@products_router.get("/{id}", response_model=ProductDataResponse)
def get_product(id: Annotated[int, Path(ge=1)], db: Session = Depends(get_db)):
    product = product_service.get_product_by_id(db, id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"data": ProductResponse.model_validate(product)}


@products_router.put("/{id}", response_model=ProductDataResponse)
def update_product(
    id: Annotated[int, Path(ge=1)],
    body: UpdateProductRequest,
    db: Session = Depends(get_db),
):
    product = product_service.update_product(db, id, body)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"data": ProductResponse.model_validate(product)}


@products_router.delete("/{id}", status_code=204, response_class=Response)
def delete_product(id: Annotated[int, Path(ge=1)], db: Session = Depends(get_db)):
    deleted = product_service.delete_product(db, id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
