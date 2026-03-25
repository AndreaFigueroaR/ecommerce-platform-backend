from datetime import datetime
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.dtos.product_dto import Price


class CartBaseSchema(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class AddCartItemRequest(CartBaseSchema):
    product_id: Annotated[int, Field(strict=True, ge=1)]


class CartItemResponse(CartBaseSchema):
    id: int
    product_id: int
    title: str
    unit_price: Price
    added_at: datetime


class CartResponse(CartBaseSchema):
    user_id: int
    items: list[CartItemResponse]
    total_price: Price


class CartDataResponse(CartBaseSchema):
    data: CartResponse


class CartItemDataResponse(CartBaseSchema):
    data: CartItemResponse
