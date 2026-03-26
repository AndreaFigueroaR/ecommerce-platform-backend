from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Response, Path
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.domain.exceptions import ProductNotFoundException, CartItemNotFoundException
from app.dtos.cart_dto import AddCartItemRequest, CartDataResponse, CartItemDataResponse
from app.services import cart_service

cart_router = APIRouter(prefix="/cart", tags=["Cart"])


@cart_router.get("/{userId}", response_model=CartDataResponse)
def get_cart(userId: Annotated[int, Path(ge=1)], db: Session = Depends(get_db)):
    cart_response = cart_service.get_cart_for_user(db, userId)
    return {"data": cart_response}


@cart_router.delete("/{userId}", status_code=204, response_class=Response)
def clear_cart(userId: Annotated[int, Path(ge=1)], db: Session = Depends(get_db)):
    cart_service.clear_cart_for_user(db, userId)


@cart_router.post(
    "/{userId}/items", status_code=201, response_model=CartItemDataResponse
)
def add_item_to_cart(
    userId: Annotated[int, Path(ge=1)],
    request: AddCartItemRequest,
    db: Session = Depends(get_db),
):
    try:
        item_response = cart_service.add_item_to_cart(db, userId, request)
    except ProductNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"data": item_response}


@cart_router.delete(
    "/{userId}/items/{cartItemId}", status_code=204, response_class=Response
)
def remove_item(
    userId: Annotated[int, Path(ge=1)],
    cartItemId: Annotated[int, Path(ge=1)],
    db: Session = Depends(get_db),
):
    try:
        cart_service.remove_item_from_cart(db, userId, cartItemId)
    except CartItemNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
