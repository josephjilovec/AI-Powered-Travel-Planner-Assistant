"""Exercise the actual Streamlit application widgets with no external API."""
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"


class AppTests(unittest.TestCase):
    def demo(self):
        app=AppTest.from_file(str(APP),default_timeout=30)
        app.secrets["DEMO_MODE"]=True
        app.run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(len(app.error),0)
        return app

    def test_sample_submit_navigation_clear(self):
        app=self.demo()
        app.text_input(key="form_destination").set_value("Tokyo").run()
        app.button(key="sample_data_btn").click().run()
        self.assertEqual(app.text_input(key="form_destination").value,"Paris, France")
        self.assertEqual(app.number_input(key="form_duration").value,5)
        app.button(key="submit_btn").click().run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(len(app.error),0)
        self.assertTrue(app.success)
        trip=app.session_state["trip_data"]
        self.assertEqual(len(trip["itinerary"]),5)
        self.assertEqual(trip["mode"],"demo")
        self.assertIn("Vegetarian",trip["preferences"]["dietary_restrictions"])
        app.radio(key="top_navigation").set_value("View Itinerary").run()
        self.assertEqual(len(app.exception),0)
        self.assertEqual(len(app.session_state["trip_data"]["itinerary"]),5)
        app.radio(key="top_navigation").set_value("Plan Trip").run()
        app.button(key="clear_btn").click().run()
        self.assertEqual(app.text_input(key="form_destination").value,"")
        self.assertEqual(app.session_state["trip_data"],None)

    def test_blank_destination(self):
        app=self.demo()
        app.button(key="submit_btn").click().run()
        self.assertTrue(any("destination" in w.value.lower() for w in app.warning))
        self.assertIsNone(app.session_state["trip_data"])

    def test_custom_trip_with_no_text(self):
        app=self.demo()
        app.text_input(key="form_destination").set_value("Tokyo")
        app.text_input(key="form_origin").set_value("Phoenix")
        app.number_input(key="form_duration").set_value(2)
        app.multiselect(key="form_dietary").set_value(["Kosher"])
        app.button(key="submit_btn").click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertEqual(app.session_state["trip_data"]["origin"],"Phoenix")
        self.assertEqual(app.session_state["trip_data"]["preferences"]["dietary_restrictions"],["Kosher"])

    def test_live_without_credentials_clear_error(self):
        app=AppTest.from_file(str(APP),default_timeout=30)
        app.secrets["DEMO_MODE"]=False
        app.secrets["GEMINI_API_KEY"]="placeholder"
        app.run()
        self.assertFalse(app.exception)
        self.assertTrue(any("GEMINI_API_KEY" in e.value for e in app.error))


if __name__=="__main__":
    unittest.main()
