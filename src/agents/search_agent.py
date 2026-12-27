"""Generate personalized travel ideas (not a live reservation/search engine)."""
import json

from src.agents.base_agent import BaseAgent
from utils.mock_data import get_mock_recommendations
from utils.structured import array_schema, parse_object, string_list, ResponseFormatError

CATEGORIES = ("attractions", "accommodations", "dining", "transportation", "tips")
SCHEMA = {
    "type": "object",
    "properties": {category: array_schema() for category in CATEGORIES},
    "required": list(CATEGORIES),
}


def recommendations_markdown(destination, recs):
    return f"# Travel recommendations for {destination}\n\n" + "\n\n".join(
        f"## {category.title()}\n" + "\n".join("- " + item for item in recs[category])
        for category in CATEGORIES
    )


class SearchAgent(BaseAgent):
    def __init__(self, config=None, api_client=None):
        super().__init__("Search", config, api_client)

    def process(self, input_data):
        destination = input_data["destination"]
        if self.config.demo_mode:
            recs = get_mock_recommendations(destination, input_data["preferences"])
            raw = recs["full_text"]
        else:
            prompt = self._create_prompt(
                "Suggest relevant attractions, accommodation areas/types, dining ideas, transportation "
                "(including how to research flights or rail options), and practical tips. "
                "Use the trip dates, origin if supplied, budget in USD, and all preferences. "
                "Do not claim that you searched the web, verified fares, opening times, availability, "
                "dietary certification, accessibility or entry requirements. Explain what the traveler "
                "should independently verify and label estimates as illustrative. Do not fabricate bookings, "
                "specific schedules or links. Return an array of concise recommendation strings in each category.",
                json.dumps(input_data, ensure_ascii=False),
            )
            raw = self.api_client.generate_content(prompt, temperature=0.7, max_tokens=4096, schema=SCHEMA)
            recs = self._parse_recommendations(raw, destination)
        return {"success": True, "destination": destination, "recommendations": recs, "raw_response": raw}

    @staticmethod
    def _parse_recommendations(raw, destination):
        obj = parse_object(raw)
        recs = {category: string_list(obj.get(category), category) for category in CATEGORIES}
        if not any(recs.values()):
            raise ResponseFormatError("AI returned no travel recommendations. Please try again.")
        return {"destination": destination, **recs, "full_text": recommendations_markdown(destination, recs)}
