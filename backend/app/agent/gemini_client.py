from functools import lru_cache

from google import genai

from app.config import settings


GEMINI_MODEL = "gemini-3.5-flash-lite"


@lru_cache(maxsize=1)
def get_gemini_client():

    if not settings.GEMINI_API_KEY:

        raise RuntimeError(
            "GEMINI_API_KEY is not configured."
        )

    return genai.Client(
        api_key=settings.GEMINI_API_KEY
    )


def generate_text(prompt: str) -> str:

    if not prompt.strip():

        raise ValueError("Prompt cannot be empty.")

    client = get_gemini_client()

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    if not response.text:

        raise RuntimeError(
            "Gemini returned an empty response."
        )

    return response.text