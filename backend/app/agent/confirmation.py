import re
import unicodedata

from enum import Enum


class ConfirmationIntent(str, Enum):

    APPROVE = "approve"
    REJECT = "reject"
    UNKNOWN = "unknown"


APPROVAL_PHRASES = {

    "yes",
    "yes please",
    "yes confirm",
    "confirm",
    "confirm order",
    "confirm my order",
    "yes confirm my order",
    "yes place the order",
    "place the order",
    "place my order",
    "proceed with the order",
    "i confirm",
    "i confirm the order",
    "yes i confirm",
    "haan",
    "ha",
    "haan confirm karo",
    "haan order karo",
    "order kar do",
    "order kardo",
    "confirm kar do",
    "confirm kardo",
    "हाँ",
    "हाँ ऑर्डर करो"
}


REJECTION_PHRASES = {

    "no",
    "no thanks",
    "no thank you",
    "do not confirm",
    "don't confirm",
    "do not place the order",
    "don't place the order",
    "cancel checkout",
    "reject",
    "not now",
    "nahi",
    "nahin",
    "nahi chahiye",
    "order mat karo",
    "नहीं"
}


def normalize_message(message: str) -> str:

    message = unicodedata.normalize(
        "NFKC",
        message
    )

    message = message.casefold().strip()

    message = re.sub(
        r"[.!?]+$",
        "",
        message
    )

    message = re.sub(
        r"\s+",
        " ",
        message
    )

    return message.strip()


def detect_confirmation_intent(
    message: str
) -> ConfirmationIntent:

    normalized = normalize_message(message)

    if normalized in REJECTION_PHRASES:

        return ConfirmationIntent.REJECT

    if normalized in APPROVAL_PHRASES:

        return ConfirmationIntent.APPROVE

    return ConfirmationIntent.UNKNOWN