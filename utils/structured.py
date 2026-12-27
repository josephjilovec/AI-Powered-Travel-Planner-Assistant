"""Parse and validate JSON model results rather than guessing at headings."""
import json
import re


class ResponseFormatError(RuntimeError):
    """Model output did not meet the application contract."""


def parse_object(text):
    if not isinstance(text, str):
        raise ResponseFormatError("AI returned invalid structured content. Please try again.")
    cleaned = text.strip()
    fence = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if fence:
        cleaned = fence.group(1)
    try:
        value = json.loads(cleaned)
    except json.JSONDecodeError:
        raise ResponseFormatError("AI returned malformed JSON. Please try again.") from None
    if not isinstance(value, dict):
        raise ResponseFormatError("AI returned an unexpected response format. Please try again.")
    return value


def string_list(value, label):
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ResponseFormatError(f"AI returned an invalid {label} list. Please try again.")
    return [item.strip() for item in value]


def array_schema():
    return {"type": "array", "items": {"type": "string"}}
