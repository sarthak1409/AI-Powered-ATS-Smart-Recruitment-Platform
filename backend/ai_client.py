"""
Shared Gemini AI client utility.
- Centralises model selection and API key loading.
- Adds automatic retry with the delay returned by the API on 429 errors.
- Free-tier safe: uses gemini-1.5-flash (15 RPM / 1,500 RPD free quota).
"""

import os
import time
import re
import google.generativeai as genai
from dotenv import load_dotenv

# Using gemini-flash-latest as tests confirmed this alias respects free-tier quotas on the current API key
GEMINI_MODEL = "gemini-flash-latest"

# Maximum number of automatic retries on quota/rate-limit errors
MAX_RETRIES = 3

# Minimum wait between retries (seconds) — overridden by API-suggested delay when present
DEFAULT_RETRY_DELAY = 45


def _extract_retry_seconds(error_message: str) -> int:
    """Parse the suggested retry delay from a 429 error message."""
    match = re.search(r"retry[_\s]delay\s*\{?\s*seconds:\s*(\d+)", str(error_message), re.IGNORECASE)
    if match:
        return int(match.group(1)) + 2   # add 2s buffer
    return DEFAULT_RETRY_DELAY


def get_model() -> genai.GenerativeModel:
    """Configure and return a Gemini GenerativeModel instance."""
    load_dotenv(override=True)
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in environment variables.")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(GEMINI_MODEL)


def generate_with_retry(prompt: str, model: genai.GenerativeModel = None) -> str:
    """
    Call model.generate_content(prompt) with automatic retry on 429 quota errors.
    Returns the response text, or raises the last exception after MAX_RETRIES attempts.
    """
    if model is None:
        model = get_model()

    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            err_str = str(e)
            last_error = e

            is_quota_error = "429" in err_str or "quota" in err_str.lower() or "rate" in err_str.lower()
            if is_quota_error and attempt < MAX_RETRIES:
                wait = _extract_retry_seconds(err_str)
                print(f"[AI Client] Quota hit (attempt {attempt}/{MAX_RETRIES}). "
                      f"Retrying in {wait}s...")
                time.sleep(wait)
                continue

            # Non-retriable error or exhausted retries — re-raise
            raise last_error

    raise last_error
