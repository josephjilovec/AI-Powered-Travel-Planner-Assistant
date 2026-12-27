"""Streamlit application for the three-agent travel planner."""
from typing import Any, Dict

import logging
import streamlit as st

from components.ui_components import (render_about_page, render_header, render_itinerary,
                                       render_navigation, render_preferences_summary,
                                       render_recommendations, render_trip_form)
from config import get_config
from src.orchestrator import TravelPlannerOrchestrator
from utils.api_client import GeminiAPIError
from utils.export import export_json, export_markdown
from utils.structured import ResponseFormatError
from utils.validators import ValidationError

logger = logging.getLogger(__name__)

st.set_page_config(page_title="AI Travel Planner", page_icon="✈️", layout="wide",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
.stButton>button { min-height: 2.75rem; border-radius: 7px; }
@media (max-width: 768px) {
    [data-testid="stColumn"] { flex: 1 1 100% !important; min-width: 100% !important; }
}
</style>
""", unsafe_allow_html=True)


def main():
    try:
        config = get_config()
        config.validate()
    except ValueError as exc:
        st.error(f"Configuration error: {exc}")
        st.info("Check the local .env file or Streamlit secrets, or use DEMO_MODE=true.")
        return
    if config.demo_mode:
        st.info("Demo mode — illustrative sample recommendations; no AI or live search requests.")
    else:
        st.info(f"AI mode — {config.model_name}. Suggestions are not verified bookings, fares or live availability.")
    render_header()
    page = render_navigation()
    if "trip_data" not in st.session_state:
        st.session_state.trip_data = None
    if page == "Plan Trip":
        render_plan_trip_page(config)
    elif page == "View Itinerary":
        if st.session_state.trip_data:
            render_trip_results(st.session_state.trip_data, itinerary_only=True)
        else:
            st.info("Plan a trip first using the Plan Trip page.")
    elif page == "About":
        render_about_page()


def render_plan_trip_page(config):
    st.header("Plan Your Trip")
    data = render_trip_form()
    if data["submit"]:
        st.session_state.trip_data = None
        if not data["destination"].strip():
            st.warning("Please enter a destination.")
            return
        preferences = {
            "travel_style": data["travel_style"], "accommodation_type": data["accommodation"],
            "interests": data["interests"], "dietary_restrictions": data["dietary"],
        }
        orchestrator = None
        try:
            with st.spinner("Generating your itinerary…"):
                orchestrator = TravelPlannerOrchestrator(config)
                trip = orchestrator.plan_trip(
                    destination=data["destination"], origin=data["origin"] or None,
                    user_input=data["user_input"], duration=int(data["duration"]),
                    start_date=data["start_date"].isoformat() if data["start_date"] else None,
                    budget=data["budget"], additional_preferences=preferences,
                )
                st.session_state.trip_data = trip
            st.success("Itinerary ready!")
        except (ValidationError, GeminiAPIError, ResponseFormatError) as exc:
            st.error(str(exc))
            return
        except Exception:
            logger.error("Trip planning failed (unexpected error; details omitted).")
            st.error("Unable to generate a trip. Verify your configuration and try again.")
            return
        finally:
            if orchestrator is not None:
                orchestrator.close()
    if st.session_state.trip_data:
        render_trip_results(st.session_state.trip_data)


def render_trip_results(trip: Dict[str, Any], itinerary_only=False):
    if trip["mode"] == "demo":
        st.caption("Illustrative demo plan — check the actual destination before traveling.")
    else:
        st.caption("AI-generated draft. Independently verify hours, prices, availability, travel rules, dietary requirements and accessibility.")
    if not itinerary_only:
        render_preferences_summary(trip["preferences"])
        st.divider()
        render_recommendations(trip["recommendations_result"])
        st.divider()
    render_itinerary(trip["itinerary_result"])
    col1, col2 = st.columns(2)
    with col1:
        st.download_button("Download itinerary (Markdown)", export_markdown(trip),
                           file_name="travel-itinerary.md", mime="text/markdown", width="stretch")
    with col2:
        st.download_button("Download full plan (JSON)", export_json(trip),
                           file_name="travel-plan.json", mime="application/json", width="stretch")


if __name__ == "__main__":
    main()
