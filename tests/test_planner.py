"""Offline regression coverage, including the real SDK over a mock HTTP transport."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

from google import genai
from google.genai import types
import httpx

from config import Config, DEFAULT_MODEL
from src.orchestrator import TravelPlannerOrchestrator
from src.agents.itinerary_agent import ItineraryAgent
from src.agents.preference_agent import PreferenceAgent
from src.agents.search_agent import SearchAgent
from utils.api_client import GeminiAPIClient, GeminiAPIError
from utils.export import export_json, export_markdown
from utils.structured import ResponseFormatError
from utils.validators import ValidationError, validate_budget, validate_duration


def settings(env=None, secrets=None, dotenv_path=None):
    return Config(environ=env or {}, secrets=secrets or {},
                  dotenv_path=dotenv_path or Path(tempfile.gettempdir()) / "nonexistent-travel-test.env")


def day(n):
    return {"day": n, "morning": ["Museum visit"], "afternoon": ["Lunch and a walk"],
            "evening": ["Dinner"], "notes": ["Verify hours"]}


class ConfigTests(unittest.TestCase):
    def test_demo_auto_no_key(self):
        cfg = settings()
        self.assertTrue(cfg.demo_mode)
        self.assertTrue(cfg.validate())

    def test_local_environment_without_secrets(self):
        class MissingSecrets:
            def keys(self):
                raise FileNotFoundError
        with patch("config.st.secrets", MissingSecrets()):
            cfg = Config(environ={"GEMINI_API_KEY": "test-key", "TIMEOUT": "90"},
                         dotenv_path="/nonexistent-travel-test.env")
        self.assertFalse(cfg.demo_mode)
        self.assertEqual(cfg.timeout, 90)
        self.assertEqual(cfg.model_name, DEFAULT_MODEL)

    def test_precedence_and_dotenv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env"
            path.write_text("GEMINI_API_KEY=local-key\nDEMO_MODE=false\nTIMEOUT=25\n", encoding="utf-8")
            cfg = settings({"TIMEOUT": "45"}, {"TIMEOUT": 80}, path)
            self.assertEqual(cfg.api_key, "local-key")
            self.assertEqual(cfg.timeout, 80)
            self.assertFalse(cfg.demo_mode)
            self.assertEqual(settings({"GEMINI_API_KEY": "env-key"}, {}, path).api_key, "env-key")

    def test_explicit_live_without_key_fails(self):
        with self.assertRaisesRegex(ValueError, "requires GEMINI_API_KEY"):
            settings({"DEMO_MODE": "false", "GEMINI_API_KEY": "placeholder"}).validate()
        self.assertTrue(settings({"GEMINI_API_KEY": "real-test-key"}, {"DEMO_MODE": True}).demo_mode)

    def test_invalid_settings(self):
        for env in ({"DEMO_MODE": "maybe"}, {"TIMEOUT": "0"}, {"MAX_RETRIES": "100"}):
            with self.subTest(env=env), self.assertRaises(ValueError):
                settings(env)


class PlannerTests(unittest.TestCase):
    def test_demo_no_sdk_and_full_dates(self):
        with patch("utils.api_client.genai.Client") as constructor:
            p = TravelPlannerOrchestrator(settings()).plan_trip(
                "Paris, France", "museums and kosher food, wheelchair access", 3,
                "2027-01-31", 3000, {"interests": ["History"], "dietary_restrictions": ["Vegetarian"]},
                origin="Phoenix")
            constructor.assert_not_called()
        self.assertEqual(p["mode"], "demo")
        self.assertEqual([d["date"] for d in p["itinerary"]], ["2027-01-31", "2027-02-01", "2027-02-02"])
        self.assertEqual([d["day"] for d in p["itinerary"]], [1,2,3])
        self.assertIn("Kosher", p["preferences"]["dietary_restrictions"])
        self.assertIn("Vegetarian", p["preferences"]["dietary_restrictions"])
        self.assertIn("History", p["preferences"]["interests"])
        self.assertTrue(p["preferences"]["special_requirements"])
        self.assertEqual(p["budget"], 3000)
        self.assertEqual(p["origin"], "Phoenix")
        self.assertTrue(all(d["morning"] or d["afternoon"] or d["evening"] for d in p["itinerary"]))

    def test_max_duration_and_invalid_inputs(self):
        o = TravelPlannerOrchestrator(settings())
        self.assertEqual(len(o.plan_trip("Rome", "", 30)["itinerary"]),30)
        for args in (("", "", 1),("Rome", "", 0),("Rome", "", 31),("Rome", "x"*4001, 1),
                     ("Rome", "", 1,"2027-02-30"),("Rome", "", 1,None,float("nan"))):
            with self.subTest(args=args), self.assertRaises(ValidationError):
                o.plan_trip(*args)
        for value in (True, float("inf"), -1):
            with self.assertRaises(ValidationError):
                validate_budget(value)
        with self.assertRaises(ValidationError):
            validate_duration(True)

    def test_exports(self):
        p=TravelPlannerOrchestrator(settings()).plan_trip("Rome","art",1)
        data=json.loads(export_json(p))
        self.assertEqual(len(data["itinerary"]),1)
        self.assertNotIn("preferences_result", data)
        self.assertIn("Illustrative demo",export_markdown(p))

    def test_invalid_ai_shapes(self):
        with self.assertRaises(ResponseFormatError):
            PreferenceAgent._parse_json_response("[]")
        with self.assertRaises(ResponseFormatError):
            SearchAgent._parse_recommendations('{"attractions": []}',"Rome")
        for payload in ({"days":[day(1)]}, {"days":[day(1),day(1)]},
                        {"days":[day(1),{"day":2,"morning":[],"afternoon":[],"evening":[],"notes":[]}]}):
            with self.assertRaises(ResponseFormatError):
                ItineraryAgent._parse_itinerary(json.dumps(payload),2)

    def test_sdk_real_serialization_full_pipeline(self):
        responses = [
            {"interests":["Museums"],"travel_style":None,"accommodation_type":None,
             "dietary_restrictions":["Kosher"],"special_requirements":["Step-free access"],"additional_notes":None},
            {c:["Verify "+c] for c in ("attractions","accommodations","dining","transportation","tips")},
            {"days":[day(1),day(2)]},
        ]
        calls=[]
        def handler(req):
            body=json.loads(req.content)
            calls.append(body)
            self.assertEqual(req.method,"POST")
            self.assertIn(DEFAULT_MODEL+":generateContent",req.url.path)
            self.assertEqual(req.headers["x-goog-api-key"],"test-key")
            self.assertEqual(body["generationConfig"]["responseMimeType"],"application/json")
            self.assertIn("responseJsonSchema",body["generationConfig"])
            result=responses[len(calls)-1]
            return httpx.Response(200,json={"candidates":[{"content":{"parts":[{"text":json.dumps(result)}],"role":"model"},"finishReason":"STOP"}]})
        transport=httpx.MockTransport(handler)
        with httpx.Client(transport=transport) as sync:
            async_client=httpx.AsyncClient(transport=transport)
            sdk=genai.Client(api_key="test-key",http_options=types.HttpOptions(
                httpx_client=sync,httpx_async_client=async_client,retry_options=types.HttpRetryOptions(attempts=1)))
            config=settings({"GEMINI_API_KEY":"test-key"})
            try:
                client=GeminiAPIClient(config,client=sdk)
                p=TravelPlannerOrchestrator(config,client).plan_trip(
                    "Rome","museums and kosher",2,"2027-01-03",1200,
                    {"dietary_restrictions":["Gluten-free"]},origin="Phoenix")
                self.assertEqual(p["mode"],"ai")
                self.assertEqual(len(calls),3)
                self.assertEqual(p["itinerary"][1]["date"],"2027-01-04")
                self.assertEqual(p["preferences"]["dietary_restrictions"],["Kosher","Gluten-free"])
                self.assertIn("Phoenix",json.dumps(calls[1]))
                self.assertIn("2027-01-03",json.dumps(calls[2]))
            finally:
                sdk.close()
                import asyncio
                asyncio.run(async_client.aclose())

    def test_api_retries_and_no_secrets_in_error(self):
        cfg=settings({"GEMINI_API_KEY":"test-key","MAX_RETRIES":"2"})
        sdk=Mock()
        sdk.models.generate_content.side_effect=[httpx.ReadTimeout("sensitive-token"),Mock(text="ok")]
        client=GeminiAPIClient(cfg,client=sdk,sleeper=lambda _:None)
        self.assertEqual(client.generate_content("test"),"ok")
        self.assertEqual(sdk.models.generate_content.call_count,2)
        sdk.models.generate_content.side_effect=httpx.ReadTimeout("sensitive-token")
        with self.assertRaises(GeminiAPIError) as ctx:
            client.generate_content("test")
        self.assertNotIn("sensitive-token",str(ctx.exception))
        self.assertEqual(sdk.models.generate_content.call_count,4)

    def test_live_failure_not_silently_demo(self):
        cfg=settings({"GEMINI_API_KEY":"test-key"})
        broken=Mock()
        broken.generate_content.side_effect=GeminiAPIError("Provider unavailable")
        with self.assertRaises(GeminiAPIError):
            TravelPlannerOrchestrator(cfg,broken).plan_trip("Rome","art",1)
        self.assertFalse(cfg.demo_mode)


if __name__ == "__main__":
    unittest.main()
