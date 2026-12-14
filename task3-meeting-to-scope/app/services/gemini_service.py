import os
import json
import time
import logging

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")

client = genai.Client(api_key=API_KEY)

MAX_RETRIES = 3
RETRY_DELAYS = [2, 4, 8]


def is_retryable_error(error: Exception) -> bool:
    message = str(error).lower()

    retryable_indicators = [
        "503",
        "502",
        "500",
        "504",
        "unavailable",
        "high demand",
        "overloaded",
        "temporarily",
    ]

    return any(item in message for item in retryable_indicators)


def generate_json(prompt: str) -> dict:
    response = None

    for attempt in range(MAX_RETRIES):
        try:
            logger.info(
                "Calling Gemini model %s (attempt %s/%s)",
                MODEL,
                attempt + 1,
                MAX_RETRIES,
            )

            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2,
                ),
            )

            break

        except Exception as error:
            if not is_retryable_error(error):
                logger.exception("Gemini request failed")
                raise

            if attempt == MAX_RETRIES - 1:
                logger.error("Gemini unavailable after all retry attempts")
                raise

            delay = RETRY_DELAYS[attempt]

            logger.warning(
                "Gemini temporarily unavailable. Retrying in %s seconds.",
                delay,
            )

            time.sleep(delay)

    if response is None or not response.text:
        raise ValueError("Gemini returned an empty response")

    try:
        return json.loads(response.text)
    except json.JSONDecodeError as error:
        logger.exception("Gemini returned invalid JSON")
        raise ValueError("Gemini returned invalid JSON") from error