import time
import logging
import httpx

from google import genai
from google.genai import types, errors

from app.agent.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    FALLBACK_MODELS,
    REQUEST_TIMEOUT_MS
)

logger = logging.getLogger(__name__)

client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options=types.HttpOptions(
        timeout=REQUEST_TIMEOUT_MS
    )
)


class ModelUnavailableError(RuntimeError):
    pass


def generate_response(contents, config=None):

    models = list(dict.fromkeys(
        [GEMINI_MODEL] + FALLBACK_MODELS
    ))

    attempts = []

    for model in models:

        start = time.perf_counter()

        try:

            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config
            )

            latency = round(
                (time.perf_counter() - start) * 1000,
                2
            )

            usage = response.usage_metadata

            return {
                "response": response,
                "model": model,
                "latency_ms": latency,
                "total_tokens": (
                    usage.total_token_count
                    if usage else None
                ),
                "fallback_used": model != GEMINI_MODEL,
                "failed_attempts": attempts
            }

        except errors.APIError as error:

            if error.code not in {
                404, 429, 500, 502, 503, 504
            }:
                raise

            reason = f"HTTP {error.code}"

        except (httpx.TransportError, TimeoutError):

            reason = "Network or timeout error"

        attempts.append({
            "model": model,
            "reason": reason
        })

        logger.warning(
            "Model %s unavailable: %s",
            model,
            reason
        )

    raise ModelUnavailableError(
        "All configured AI models are unavailable"
    )
