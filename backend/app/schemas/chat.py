from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000
    )

    conversation_id: str = Field(
        default="default",
        min_length=1,
        max_length=100
    )


class ToolTrace(BaseModel):

    tool: str

    arguments: dict[str, Any] = Field(
        default_factory=dict
    )

    success: bool


class CheckoutPreviewItem(BaseModel):

    dish_id: str
    name: str
    quantity: int
    unit_price: int
    subtotal: int


class CheckoutPreview(BaseModel):

    restaurant_id: str
    restaurant_name: str

    items: list[CheckoutPreviewItem]

    total_quantity: int
    subtotal: int
    delivery_fee: int
    taxes: int
    total_amount: int

    budget: int
    remaining_budget: int

    delivery_address: str
    city: str

    distance_km: float
    estimated_delivery_minutes: int

    requires_extra_confirmation: bool

    expires_at: str


class CheckoutState(BaseModel):

    stage: Literal[
        "AWAITING_CONFIRMATION",
        "AWAITING_EXTRA_CONFIRMATION"
    ]

    preview: CheckoutPreview


class ChatResponse(BaseModel):

    conversation_id: str

    reply: str

    tool_calls: list[ToolTrace] = Field(
        default_factory=list
    )

    tool_call_count: int

    order: dict[str, Any] | None = None

    checkout: CheckoutState | None = None


class ResetChatRequest(BaseModel):

    conversation_id: str = Field(
        default="default",
        min_length=1,
        max_length=100
    )