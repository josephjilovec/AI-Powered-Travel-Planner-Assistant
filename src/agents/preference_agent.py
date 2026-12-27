"""Extract travel preferences from free text."""
import json

from src.agents.base_agent import BaseAgent
from utils.mock_data import get_mock_preferences
from utils.structured import array_schema, parse_object, string_list, ResponseFormatError
from utils.validators import LIST_FIELDS, TEXT_FIELDS, validate_preferences

SCHEMA = {
    "type": "object",
    "properties": {
        **{field: array_schema() for field in LIST_FIELDS},
        **{field: {"type": ["string", "null"]} for field in TEXT_FIELDS},
    },
    "required": list(LIST_FIELDS + TEXT_FIELDS),
}


class PreferenceAgent(BaseAgent):
    def __init__(self, config=None, api_client=None):
        super().__init__("Preference", config, api_client)

    def process(self, input_data):
        user_input = input_data["user_input"]
        if self.config.demo_mode:
            preferences = get_mock_preferences(user_input)
            raw = json.dumps(preferences, ensure_ascii=False)
        else:
            prompt = self._create_prompt(
                "Extract only stated or clearly implied travel interests, travel style, accommodation, "
                "dietary restrictions, accessibility/special requirements and additional notes. "
                "Use empty arrays and nulls when unspecified. Preserve all dietary restrictions and mobility needs.",
                json.dumps({"preferences": user_input}, ensure_ascii=False),
            )
            raw = self.api_client.generate_content(prompt, temperature=0.3, max_tokens=2048, schema=SCHEMA)
            preferences = self._parse_json_response(raw)
        return {"success": True, "preferences": validate_preferences(preferences), "raw_response": raw}

    @staticmethod
    def _parse_json_response(text):
        preferences = parse_object(text)
        for field in LIST_FIELDS:
            string_list(preferences.get(field), field)
        for field in TEXT_FIELDS:
            if field not in preferences or (preferences[field] is not None and not isinstance(preferences[field], str)):
                raise ResponseFormatError(f"AI returned invalid {field}. Please try again.")
        return preferences
