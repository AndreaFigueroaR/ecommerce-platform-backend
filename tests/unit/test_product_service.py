from unittest.mock import MagicMock
from decimal import Decimal
import pytest
from app.services import product_service
from app.dtos.product_dto import CreateProductRequest, UpdateProductRequest
from app.domain.product import Product
from app.domain.exceptions import ProductNotFoundException


def test_create_product_should_call_repository(monkeypatch):
    """Checks that product_service.create_product correctly calls the repository."""
    # Arrange
    mock_repo = MagicMock()
    monkeypatch.setattr("app.services.product_service.product_repository", mock_repo)

    db = MagicMock()
    data = CreateProductRequest(
        sellerId=1,
        title="Test Product",
        description="Test Description",
        price=Decimal("10.50"),
    )

    # Act
    product_service.create_product(db, data)

    # Assert
    assert mock_repo.create.called
    args, _ = mock_repo.create.call_args
    created_product = args[1]
    assert created_product.title == "Test Product"
    assert created_product.price == Decimal("10.50")


def test_update_product_should_raise_exception_if_not_found(monkeypatch):
    """Unit test: checks that update_product raises ProductNotFoundException if the product does not exist."""
    # Arrange
    mock_repo = MagicMock()
    mock_repo.get_by_id_for_update.return_value = None
    monkeypatch.setattr("app.services.product_service.product_repository", mock_repo)

    db = MagicMock()
    data = UpdateProductRequest(title="New", description="New", price=Decimal("20.00"))

    # Act & Assert
    with pytest.raises(ProductNotFoundException) as excinfo:
        product_service.update_product(db, 1, data)
    assert excinfo.value.product_id == 1
    assert not mock_repo.update.called


def test_update_product_should_update_and_save(monkeypatch):
    """Unit test: checks that update_product modifies and saves the existing product."""
    # Arrange
    existing_product = Product(
        id=1, seller_id=1, title="Old", description="Old", price=Decimal("10.00")
    )
    mock_repo = MagicMock()
    mock_repo.get_by_id_for_update.return_value = existing_product
    # We must also mock .update because it is called at the end
    mock_repo.update.return_value = existing_product
    monkeypatch.setattr("app.services.product_service.product_repository", mock_repo)

    db = MagicMock()
    data = UpdateProductRequest(
        title="New Title", description="New Desc", price=Decimal("20.00")
    )

    # Act
    product_service.update_product(db, 1, data)

    # Assert
    assert existing_product.title == "New Title"
    assert existing_product.price == Decimal("20.00")
    assert mock_repo.update.called


def test_delete_product_should_raise_exception_if_not_found(monkeypatch):
    """Unit test: checks that delete_product raises ProductNotFoundException if the product does not exist."""
    # Arrange
    mock_repo = MagicMock()
    mock_repo.get_by_id_for_update.return_value = None
    monkeypatch.setattr("app.services.product_service.product_repository", mock_repo)

    db = MagicMock()

    # Act & Assert
    with pytest.raises(ProductNotFoundException) as excinfo:
        product_service.delete_product(db, 1)
    assert excinfo.value.product_id == 1
    assert not mock_repo.delete.called
