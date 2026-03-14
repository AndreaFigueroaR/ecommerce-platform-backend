from sqlalchemy.orm import Session
from app.domain.cart_item import CartItem


def get_items_by_user_id(db: Session, user_id: int) -> list[CartItem]:
    return (
        db.query(CartItem)
        .filter(CartItem.user_id == user_id)
        .order_by(CartItem.added_at.desc(), CartItem.id.desc())
        .all()
    )


def add_item(db: Session, item: CartItem) -> CartItem:
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def get_item_by_id_and_user(
    db: Session, cart_item_id: int, user_id: int
) -> CartItem | None:
    return (
        db.query(CartItem)
        .filter(CartItem.id == cart_item_id, CartItem.user_id == user_id)
        .first()
    )


def delete_item(db: Session, item: CartItem) -> None:
    db.delete(item)
    db.commit()


def delete_all_for_user(db: Session, user_id: int) -> None:
    db.query(CartItem).filter(CartItem.user_id == user_id).delete()
    db.commit()
