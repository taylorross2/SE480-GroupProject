from datetime import datetime
from decimal import Decimal
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


Title = Annotated[str, Field(min_length=1, max_length=150)]

Description = Annotated[
    str,
    Field(min_length=1, max_length=3000),
]

Price = Annotated[
    Decimal,
    Field(
        ge=0,
        max_digits=10,
        decimal_places=2,
        allow_inf_nan=False,
    ),
]

Course = Annotated[str, Field(max_length=50)]


class ListingInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    @field_validator(
        "title",
        "description",
        mode="before",
        check_fields=False,
    )
    @classmethod
    def trim_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator(
        "course",
        mode="before",
        check_fields=False,
    )
    @classmethod
    def normalize_course(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().upper() or None
        return value


class ListingCreate(ListingInput):
    title: Title
    description: Description
    price: Price
    course: Course | None = None


class ListingUpdate(ListingInput):
    title: Title | None = None
    description: Description | None = None
    price: Price | None = None
    course: Course | None = None
    is_sold: bool | None = None

    @model_validator(mode="after")
    def reject_null_required_fields(self) -> Self:
        for name in ("title", "description", "price", "is_sold"):
            if (
                name in self.model_fields_set
                and getattr(self, name) is None
            ):
                raise ValueError(f"{name} cannot be null")

        return self


class ListingPhotoResponse(BaseModel):
    id: int
    position: int
    photo_url: str

    model_config = ConfigDict(from_attributes=True)


class ListingResponse(BaseModel):
    id: int
    seller_id: int
    title: str
    description: str
    price: Decimal
    course: str | None
    is_sold: bool
    photos: list[ListingPhotoResponse]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)