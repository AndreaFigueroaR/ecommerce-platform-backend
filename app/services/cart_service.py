from sqlalchemy.orm import Session

from app.domain.cart_item import CartItem
from app.domain.exceptions import ProductNotFoundException, CartItemNotFoundException
from app.dtos.cart_dto import AddCartItemRequest, CartResponse, CartItemResponse
from app.repositories import cart_repository, product_repository


def get_cart_for_user(db: Session, user_id: int) -> CartResponse:
    items = cart_repository.get_items_by_user_id(db, user_id)
    total_price = sum(item.unit_price for item in items) if items else 0

    return CartResponse(
        user_id=user_id,
        items=[CartItemResponse.model_validate(item) for item in items],
        total_price=total_price,
    )


def clear_cart_for_user(db: Session, user_id: int) -> None:
    cart_repository.delete_all_for_user(db, user_id)


def add_item_to_cart(
    db: Session, user_id: int, request: AddCartItemRequest
) -> CartItemResponse:
    product = product_repository.get_by_id(db, request.product_id)
    if product is None:
        raise ProductNotFoundException(request.product_id)

    cart_item = CartItem(
        user_id=user_id,
        product_id=product.id,
        title=product.title,
        unit_price=product.price,
    )
    cart_item = cart_repository.add_item(db, cart_item)
    return CartItemResponse.model_validate(cart_item)


def remove_item_from_cart(db: Session, user_id: int, cart_item_id: int) -> None:
    cart_item = cart_repository.get_item_by_id_and_user(db, cart_item_id, user_id)
    if cart_item is None:
        raise CartItemNotFoundException(cart_item_id)
    cart_repository.delete_item(db, cart_item)
