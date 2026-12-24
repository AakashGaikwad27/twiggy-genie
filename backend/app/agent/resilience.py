import asyncio
import re
import random

from google.genai import errors


MAX_RETRIES = 3

RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504
}


class GenieUnavailableError(RuntimeError):
    pass


async def generate_content_with_retry(
    client,
    **kwargs
):

    for attempt in range(MAX_RETRIES + 1):

        try:

            return await asyncio.to_thread(
                client.models.generate_content,
                **kwargs
            )

        except errors.APIError as exc:

            status_code = getattr(
                exc,
                "code",
                None
            )

            if status_code not in RETRYABLE_STATUS_CODES:
                raise

            if attempt >= MAX_RETRIES:

                raise GenieUnavailableError(
                    "Genie AI is temporarily unavailable. "
                    "Please try again later."
                ) from exc

            if status_code == 429:

                match = re.search(
                    r"retry in\s+([\d.]+)s",
                    str(exc),
                    re.IGNORECASE
                )

                delay = (
                    float(match.group(1)) + 2
                    if match
                    else 60
                )

            else:

                delay = (
                    5 * (2 ** attempt)
                    + random.uniform(0, 2)
                )

            print(
                f"[GENIE] Temporary API error "
                f"{status_code}. "
                f"Retrying in {delay:.1f} seconds. "
                f"Attempt {attempt + 1}/{MAX_RETRIES}"
            )

            await asyncio.sleep(delay)