"""Coordinate the three planning agents and preserve validated trip context."""
from __future__ import annotations

from config import get_config
from src.agents import PreferenceAgent, SearchAgent, ItineraryAgent
from utils.api_client import GeminiAPIClient
from utils.validators import (MAX_PREF_LENGTH, ValidationError, validate_budget,
                              validate_date, validate_destination, validate_duration,
                              merge_preferences)


class TravelPlannerOrchestrator:
    def __init__(self, config=None, api_client=None):
        self.config = config or get_config()
        self.config.validate()
        self._owns_client = not self.config.demo_mode and api_client is None
        self.api_client = (api_client if api_client is not None else GeminiAPIClient(self.config)) if not self.config.demo_mode else None
        self.preference_agent = PreferenceAgent(self.config, self.api_client)
        self.search_agent = SearchAgent(self.config, self.api_client)
        self.itinerary_agent = ItineraryAgent(self.config, self.api_client)

    def close(self):
        if self._owns_client:
            self.api_client.close()

    def plan_trip(self, destination, user_input, duration, start_date=None, budget=None,
                  additional_preferences=None, origin=None):
        destination = validate_destination(destination)
        duration = validate_duration(duration)
        budget = validate_budget(budget)
        if start_date is not None:
            start_date = validate_date(start_date).date().isoformat()
        if origin:
            origin = validate_destination(origin)
        if not isinstance(user_input, str) or len(user_input) > MAX_PREF_LENGTH:
            raise ValidationError(f"Preferences must be text of at most {MAX_PREF_LENGTH} characters.")
        extracted = self.preference_agent.process({"user_input": user_input.strip()})
        preferences = merge_preferences(extracted["preferences"], additional_preferences)
        context = {"destination": destination, "origin": origin, "duration": duration,
                   "start_date": start_date, "budget": budget, "preferences": preferences}
        recommendations = self.search_agent.process(context)
        itinerary = self.itinerary_agent.process({**context, "recommendations": recommendations["recommendations"]})
        return {"success": True, "mode": "demo" if self.config.demo_mode else "ai",
                **context, "recommendations": recommendations["recommendations"],
                "itinerary": itinerary["itinerary"], "preferences_result": extracted,
                "recommendations_result": recommendations, "itinerary_result": itinerary}
