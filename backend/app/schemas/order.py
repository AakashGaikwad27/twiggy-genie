from pydantic import BaseModel, Field, StrictBool


class PlaceOrderRequest(BaseModel):

    confirmation_id: str = Field(
        min_length=20,
        max_length=64
    )

    confirmed: StrictBool = False

    extra_confirmed: StrictBool = False