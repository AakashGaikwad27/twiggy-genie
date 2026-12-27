from pydantic import BaseModel, Field


class AddToCartRequest(BaseModel):

    dish_id: str = Field(
        min_length=1,
        max_length=36
    )

    quantity: int = Field(
        default=1,
        ge=1,
        le=20,
        strict=True
    )


class UpdateCartQuantityRequest(BaseModel):

    quantity: int = Field(
        ge=0,
        le=20,
        strict=True
    )