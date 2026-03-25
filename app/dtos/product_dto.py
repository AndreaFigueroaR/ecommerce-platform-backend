from typing import Annotated
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, PlainSerializer

Price = Annotated[
    Decimal,
    PlainSerializer(lambda v: float(round(v, 2)), return_type=float),
]


class CreateProductRequest(BaseModel):
    seller_id: Annotated[int, Field(alias="sellerId", strict=True, ge=1)]
    title: Annotated[str, Field(min_length=1, pattern=r".*\S.*")]
    description: str
    price: Annotated[Decimal, Field(ge=0.01)]


class UpdateProductRequest(BaseModel):
    title: Annotated[str, Field(min_length=1, pattern=r".*\S.*")]
    description: str
    price: Annotated[Decimal, Field(ge=0.01)]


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
