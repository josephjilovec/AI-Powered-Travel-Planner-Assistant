"""Input validation and preference normalization."""
from __future__ import annotations

from datetime import datetime
import math

MAX_TRIP_DAYS = 30
MAX_PREF_LENGTH = 4000
LIST_FIELDS = ("interests", "dietary_restrictions", "special_requirements")
TEXT_FIELDS = ("travel_style", "accommodation_type", "additional_notes")


class ValidationError(ValueError):
    """Actionable validation error safe to display to the user."""


def validate_destination(destination):
    if not isinstance(destination, str) or not 2 <= len(destination.strip()) <= 200:
        raise ValidationError("Destination must contain 2–200 characters.")
    return destination.strip()


def validate_date(date_str):
    if not isinstance(date_str, str):
        raise ValidationError("Start date must be in YYYY-MM-DD format.")
    try:
        return datetime.strptime(date_str.strip(), "%Y-%m-%d")
    except ValueError:
        raise ValidationError("Start date must be a valid date in YYYY-MM-DD format.") from None


def validate_duration(days):
    if type(days) is not int or not 1 <= days <= MAX_TRIP_DAYS:
        raise ValidationError(f"Duration must be an integer from 1 to {MAX_TRIP_DAYS} days.")
    return days


def validate_budget(budget):
    if budget is None:
        return None
    if isinstance(budget, bool) or not isinstance(budget, (int, float)) or not math.isfinite(budget) or not 0 <= budget <= 10_000_000:
        raise ValidationError("Budget must be a finite USD amount from 0 to 10,000,000.")
    return float(budget)


def normalize_list(value):
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    result = []
    seen = set()
    for item in value:
        if isinstance(item, str) and item.strip() and item.strip().casefold() not in {"none", "no preference", "null"}:
            normalized = item.strip()
            if normalized.casefold() not in seen:
                result.append(normalized)
                seen.add(normalized.casefold())
    return result


def validate_preferences(preferences):
    if not isinstance(preferences, dict):
        raise ValidationError("Preferences must be a dictionary.")
    validated = {}
    for key in LIST_FIELDS:
        if key in preferences:
            validated[key] = normalize_list(preferences[key])
    for key in TEXT_FIELDS:
        value = preferences.get(key)
        if isinstance(value, str) and value.strip() and value.strip().casefold() not in {"none", "null", "no preference"}:
            validated[key] = value.strip()
    return validated


def merge_preferences(extracted, supplied):
    """Merge list fields so explicit choices do not discard dietary/access needs."""
    result = validate_preferences(extracted)
    supplied = validate_preferences(supplied or {})
    for key, value in supplied.items():
        if key in LIST_FIELDS:
            result[key] = normalize_list(result.get(key, []) + value)
        else:
            result[key] = value
    return result
