from typing import Any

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


class ChatResponse(BaseModel):

    conversation_id: str

    reply: str

    tool_calls: list[ToolTrace] = Field(
        default_factory=list
    )

    tool_call_count: int

    order: dict[str, Any] | None = None


class ResetChatRequest(BaseModel):

    conversation_id: str = Field(
        default="default",
        min_length=1,
        max_length=100
    )