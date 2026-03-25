from typing import Annotated, Union
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pydantic import BaseModel, Field, ConfigDict, PlainSerializer, field_validator
from app.core.config import settings


def normalize_price(v: Union[int, float, Decimal]) -> Decimal:
    """Normalizes price input to Decimal. Rejects strings to enforce strict numeric contract."""
    if isinstance(v, str):
        raise ValueError("Price must be a number, not a string")
    if isinstance(v, (int, float)):
        v = Decimal(str(v))
    if isinstance(v, Decimal):
        return v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return v


Price = Annotated[
    Decimal,
    PlainSerializer(
        lambda v: float(v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        return_type=float,
    ),
]


class CreateProductRequest(BaseModel):
    seller_id: Annotated[int, Field(alias="sellerId", strict=True, ge=1)]
    title: Annotated[str, Field(min_length=1, pattern=r".*\S.*")]
    description: str
    price: Annotated[Decimal, Field(ge=0.01, le=settings.MAX_PRODUCT_PRICE)]

    @field_validator("price", mode="before")
    @classmethod
    def quantize_price(cls, v):
        return normalize_price(v)


class UpdateProductRequest(BaseModel):
    title: Annotated[str, Field(min_length=1, pattern=r".*\S.*")]
    description: str
    price: Annotated[Decimal, Field(ge=0.01, le=settings.MAX_PRODUCT_PRICE)]

    @field_validator("price", mode="before")
    @classmethod
    def quantize_price(cls, v):
        return normalize_price(v)


class ProductResponse(BaseModel):
    id: int
    seller_id: Annotated[int, Field(alias="sellerId")]
    title: str
    description: str
    price: Price = 0.01
    created_at: Annotated[datetime, Field(alias="createdAt")]
    updated_at: Annotated[datetime, Field(alias="updatedAt")]

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )


class ProductDataResponse(BaseModel):
    data: ProductResponse


class ProductListResponse(BaseModel):
    data: list[ProductResponse]
