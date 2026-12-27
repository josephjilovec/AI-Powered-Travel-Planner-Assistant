"""Generate and validate a complete, consecutively numbered itinerary."""
import json
from datetime import timedelta

from src.agents.base_agent import BaseAgent
from utils.mock_data import get_mock_itinerary
from utils.structured import array_schema, parse_object, string_list, ResponseFormatError
from utils.validators import validate_date, validate_duration

PERIODS = ("morning", "afternoon", "evening")
SCHEMA = {
    "type": "object",
    "properties": {
        "days": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"day": {"type": "integer"},
                               **{name: array_schema() for name in (*PERIODS, "notes")}},
                "required": ["day", *PERIODS, "notes"],
            },
        },
    },
    "required": ["days"],
}


def itinerary_markdown(destination, days):
    lines = [f"# Itinerary for {destination}", ""]
    for day in days:
        lines += [f"## Day {day['day']}" + (f" — {day['date']}" if day["date"] else "")]
        for period in (*PERIODS, "notes"):
            if day[period]:
                lines += [f"**{period.title()}**", *("- " + item for item in day[period]), ""]
    return "\n".join(lines)


class ItineraryAgent(BaseAgent):
    def __init__(self, config=None, api_client=None):
        super().__init__("Itinerary", config, api_client)

    def process(self, input_data):
        destination = input_data["destination"]
        duration = validate_duration(input_data["duration"])
        start = validate_date(input_data["start_date"]).date() if input_data.get("start_date") else None
        if self.config.demo_mode:
            itinerary = get_mock_itinerary(destination, duration, input_data["preferences"])
        else:
            prompt = self._create_prompt(
                f"Create exactly {duration} days numbered consecutively from 1. Use the recommendations "
                "and user preferences, budget, dietary and accessibility needs. Include travel time, meals, "
                "breaks and realistic activity pacing. Each day needs at least one activity. Dates are assigned "
                "by the application. Do not invent confirmed opening times, reservations or fares; flag anything "
                "that must be verified. Return each day's morning, afternoon, evening and notes as arrays of strings.",
                json.dumps(input_data, ensure_ascii=False),
            )
            raw = self.api_client.generate_content(prompt, temperature=0.6, max_tokens=16384, schema=SCHEMA)
            itinerary = self._parse_itinerary(raw, duration)
        for offset, day in enumerate(itinerary):
            day["date"] = (start + timedelta(days=offset)).isoformat() if start else None
        return {"success": True, "destination": destination, "duration": duration,
                "itinerary": itinerary, "raw_response": itinerary_markdown(destination, itinerary)}

    @staticmethod
    def _parse_itinerary(raw, duration):
        obj = parse_object(raw)
        days = obj.get("days")
        if not isinstance(days, list) or len(days) != duration:
            raise ResponseFormatError(f"AI did not return all {duration} requested days. Please try again.")
        result = []
        for expected, day in enumerate(days, 1):
            if not isinstance(day, dict) or type(day.get("day")) is not int or day["day"] != expected:
                raise ResponseFormatError("AI returned duplicate or out-of-order days. Please try again.")
            parsed = {"day": expected, "date": None}
            for period in (*PERIODS, "notes"):
                parsed[period] = string_list(day.get(period), period)
            if not any(parsed[p] for p in PERIODS):
                raise ResponseFormatError(f"AI returned an empty day {expected}. Please try again.")
            result.append(parsed)
        return result
