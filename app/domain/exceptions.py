class ProductNotFoundException(Exception):
    """Raised when a product is not found."""

    def __init__(self, product_id: int):
        self.product_id = product_id
        super().__init__(f"Product with id {product_id} not found")


class CartItemNotFoundException(Exception):
    """Raised when a cart item is not found for a given user."""

    def __init__(self, cart_item_id: int):
        self.cart_item_id = cart_item_id
        super().__init__(f"Cart item with id {cart_item_id} not found for this user")
