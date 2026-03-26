from unittest.mock import MagicMock
import pytest
from app.services import cart_service
from app.dtos.cart_dto import AddCartItemRequest
from app.domain.product import Product
from app.domain.exceptions import ProductNotFoundException, CartItemNotFoundException


def test_add_item_to_cart_should_raise_exception_if_product_not_found(monkeypatch):
    """Unit test: checks that add_item_to_cart raises ProductNotFoundException if product is missing."""
    # Arrange
    mock_prod_repo = MagicMock()
    mock_prod_repo.get_by_id.return_value = None
    monkeypatch.setattr("app.services.cart_service.product_repository", mock_prod_repo)

    db = MagicMock()
    request = AddCartItemRequest(productId=999)

    # Act & Assert
    with pytest.raises(ProductNotFoundException) as excinfo:
        cart_service.add_item_to_cart(db, 1, request)
    assert excinfo.value.product_id == 999


def test_add_item_to_cart_should_call_cart_repository_on_success(monkeypatch):
    """Unit test: checks that add_item_to_cart creates a CartItem and calls the repository."""
    from datetime import datetime

    # Arrange
    product = Product(id=1, title="Test Product", price=10.0)
    mock_prod_repo = MagicMock()
    mock_prod_repo.get_by_id.return_value = product
    monkeypatch.setattr("app.services.cart_service.product_repository", mock_prod_repo)

    mock_cart_repo = MagicMock()

    # Mock the return value of add_item to include id and added_at for Pydantic validation
    def mock_add_item(db, item):
        item.id = 123
        item.added_at = datetime.now()
        return item

    mock_cart_repo.add_item.side_effect = mock_add_item
    monkeypatch.setattr("app.services.cart_service.cart_repository", mock_cart_repo)

    db = MagicMock()
    request = AddCartItemRequest(productId=1)

    # Act
    result = cart_service.add_item_to_cart(db, 1, request)

    # Assert
    assert mock_cart_repo.add_item.called
    assert result.id == 123
    assert result.product_id == 1
    assert result.title == "Test Product"
    assert result.unit_price == 10.0


def test_remove_item_from_cart_should_raise_exception_if_item_not_found(monkeypatch):
    """Unit test: checks that remove_item_from_cart raises CartItemNotFoundException if the item doesn't exist."""
    # Arrange
    mock_cart_repo = MagicMock()
    mock_cart_repo.get_item_by_id_and_user.return_value = None
    monkeypatch.setattr("app.services.cart_service.cart_repository", mock_cart_repo)

    db = MagicMock()

    # Act & Assert
    with pytest.raises(CartItemNotFoundException) as excinfo:
        cart_service.remove_item_from_cart(db, 1, 999)
    assert excinfo.value.cart_item_id == 999
