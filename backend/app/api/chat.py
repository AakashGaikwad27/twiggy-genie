import logging

from fastapi import APIRouter, Depends, HTTPException

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from app.models.user import User

from app.security.dependencies import get_current_user

from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ResetChatRequest
)

from app.agent.engine import run_genie

from app.agent.memory import conversation_memory

from app.agent.pending_confirmation import (
    pending_confirmations
)

from app.agent.checkout_state import (
    get_checkout_state
)

from app.agent.request_guard import (
    request_guard,
    ChatBusyError
)

from app.agent.resilience import GenieUnavailableError


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/chat",
    tags=["Genie AI Chat"]
)


bearer_scheme = HTTPBearer(
    auto_error=False
)


def contains_exception(
    exc: BaseException,
    exception_type
) -> bool:

    if isinstance(exc, exception_type):

        return True

    if isinstance(exc, BaseExceptionGroup):

        return any(
            contains_exception(
                child,
                exception_type
            )
            for child in exc.exceptions
        )

    return False


@router.post(
    "",
    response_model=ChatResponse
)
async def chat(
    request: ChatRequest,

    user: User = Depends(
        get_current_user
    ),

    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    )
):

    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    if not request.message.strip():

        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    if not request.conversation_id.strip():

        raise HTTPException(
            status_code=400,
            detail="Conversation ID cannot be empty"
        )

    try:

        async with request_guard.acquire(user.id):

            # Remove expired or invalid pending checkout
            # before processing the next user message.

            get_checkout_state(
                user_id=user.id,
                conversation_id=request.conversation_id
            )

            result = await run_genie(
                message=request.message,
                token=credentials.credentials,
                conversation_id=request.conversation_id
            )

            checkout = get_checkout_state(
                user_id=user.id,
                conversation_id=request.conversation_id
            )

            result["checkout"] = checkout

            return ChatResponse(**result)

    except ChatBusyError:

        raise HTTPException(
            status_code=409,
            detail=(
                "Another message is being processed. "
                "Please wait before sending another message."
            )
        )

    except Exception as exc:

        if contains_exception(
            exc,
            GenieUnavailableError
        ):

            raise HTTPException(
                status_code=503,
                detail=(
                    "Genie AI is temporarily unavailable. "
                    "Check your cart or order status before retrying."
                )
            )

        logger.error(
            "Chat processing failed: %s",
            type(exc).__name__
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Genie couldn't complete your request. "
                "Check your cart or order status before retrying."
            )
        )


@router.post("/reset")
async def reset_chat(

    request: ResetChatRequest,

    user: User = Depends(
        get_current_user
    )
):

    if not request.conversation_id.strip():

        raise HTTPException(
            status_code=400,
            detail="Conversation ID cannot be empty"
        )

    try:

        async with request_guard.acquire(user.id):

            conversation_memory.clear(
                user_id=user.id,
                conversation_id=request.conversation_id
            )

            pending_confirmations.clear(
                user_id=user.id,
                conversation_id=request.conversation_id
            )

            return {
                "success": True,
                "conversation_id": request.conversation_id,
                "message": "Conversation reset successfully"
            }

    except ChatBusyError:

        raise HTTPException(
            status_code=409,
            detail="A chat request is currently processing"
        )