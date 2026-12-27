"""User-initiated, local exports without raw model responses or credentials."""
import json
from src.agents.itinerary_agent import itinerary_markdown


def export_json(trip):
    return json.dumps({key: trip.get(key) for key in (
        "mode", "destination", "origin", "duration", "start_date", "budget",
        "preferences", "recommendations", "itinerary"
    )}, ensure_ascii=False, indent=2)


def export_markdown(trip):
    disclaimer = ("Illustrative demo data; not a verified travel plan." if trip["mode"] == "demo"
                  else "AI-generated suggestions; verify availability, prices, dietary needs and travel requirements.")
    return f"{disclaimer}\n\n" + itinerary_markdown(trip["destination"], trip["itinerary"])
