"""
UI components for Streamlit application.

Provides reusable UI components for the travel planner interface.
"""

from typing import Any, Dict, List, Optional

import streamlit as st

import logging

# Use standard logging instead of custom logger to avoid import issues
logger = logging.getLogger(__name__)


def safe_text(value):
    """Render untrusted user/model strings as visible text, not Markdown links."""
    import re
    return re.sub(r"([\\`*_{}\[\]()#.!<>|])", r"\\\1", str(value))


def render_header() -> None:
    """Render the application header."""
    st.title("✈️ AI-Powered Travel Planner Assistant")
    st.markdown(
        """
        <div style='text-align: center; color: #666; margin-bottom: 2rem;'>
            <p style='font-size: 1.1em;'>
                Plan your perfect trip with AI-powered recommendations and personalized itineraries
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_navigation() -> str:
    """
    Render navigation at the top of the page (mobile-friendly).
    
    Returns:
        Selected page name.
    """
    # Use radio buttons for navigation (compatible with all Streamlit versions)
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Plan Trip"
    
    # Navigation at top - mobile responsive
    # Using horizontal radio buttons
    page = st.radio(
        "Navigation",
        options=["Plan Trip", "View Itinerary", "About"],
        index=["Plan Trip", "View Itinerary", "About"].index(st.session_state.current_page) if st.session_state.current_page in ["Plan Trip", "View Itinerary", "About"] else 0,
        key="top_navigation",
        horizontal=True,  # Makes it horizontal and mobile-friendly
    )
    
    st.session_state.current_page = page
    st.divider()
    
    return page


def render_sidebar() -> Dict[str, Any]:
    """
    Render the sidebar with settings (optional, for desktop users).

    Returns:
        Dictionary with sidebar state.
    """
    with st.sidebar:
        st.header("⚙️ Settings")
        temperature = st.slider(
            "AI Creativity",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1,
            help="Higher values = more creative, Lower values = more focused",
        )

        st.divider()

        st.markdown(
            """
            <div style='text-align: center; color: #888; font-size: 0.9em;'>
                <p>Powered by Google Gemini AI</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return {"temperature": temperature}


def _fill_sample():
    from datetime import date, timedelta

    st.session_state.update({
        "form_destination": "Paris, France",
        "form_origin": "",
        "form_start_date": date.today() + timedelta(days=30),
        "form_duration": 5,
        "form_budget": 2000.0,
        "form_user_input": "I love museums, art galleries and history. I enjoy local cuisine.",
        "form_travel_style": "Mid-range",
        "form_accommodation": "Hotel",
        "form_interests": ["Museums", "Art Galleries", "Food & Dining", "History"],
        "form_dietary": ["Vegetarian"],
    })
    st.session_state.trip_data = None


def _clear_form():
    for key in list(st.session_state):
        if key.startswith("form_"):
            del st.session_state[key]
    st.session_state.trip_data = None


def render_trip_form() -> Dict[str, Any]:
    """Keep widget state consistent when loading sample data or clearing."""
    from utils.validators import MAX_TRIP_DAYS, MAX_PREF_LENGTH

    st.subheader("Trip Details")
    st.button("Fill with Sample Data (Paris)", width="stretch", key="sample_data_btn",
              on_click=_fill_sample)
    col1, col2 = st.columns(2)
    with col1:
        destination = st.text_input("Destination *", placeholder="e.g., Paris, France",
                                    key="form_destination", max_chars=200)
        origin = st.text_input("Departure city (optional)", placeholder="e.g., Phoenix",
                               key="form_origin", max_chars=200)
        start_date = st.date_input("Start date (optional)", value=None, key="form_start_date")
    with col2:
        duration = st.number_input("Duration (days)", min_value=1, max_value=MAX_TRIP_DAYS,
                                   value=7, step=1, key="form_duration")
        budget = st.number_input("Total budget (USD, optional)", min_value=0.0,
                                 max_value=10000000.0, value=0.0, step=100.0,
                                 help="0 = not specified", key="form_budget")

    st.divider()
    st.subheader("Your Preferences")
    user_input = st.text_area("Describe your preferences", height=130, max_chars=MAX_PREF_LENGTH,
                              placeholder="Interests, travel style, dietary or accessibility needs",
                              key="form_user_input")
    col1, col2 = st.columns(2)
    with col1:
        travel_style = st.selectbox("Travel Style",
                                    ["", "Budget", "Mid-range", "Luxury", "Adventure", "Relaxation", "Family"],
                                    key="form_travel_style")
        accommodation = st.selectbox("Accommodation Type",
                                     ["", "Hotel", "Hostel", "Airbnb", "Resort", "Boutique Hotel", "No preference"],
                                     key="form_accommodation")
    with col2:
        interests = st.multiselect("Interests",
                                   ["Museums", "Art Galleries", "Beaches", "Mountains", "Nightlife",
                                    "Shopping", "Food & Dining", "History", "Nature", "Adventure Sports",
                                    "Religious Sites", "Architecture"], key="form_interests")
        dietary = st.multiselect("Dietary Restrictions",
                                 ["Vegetarian", "Vegan", "Halal", "Kosher", "Gluten-free", "Dairy-free", "Nut allergy"],
                                 key="form_dietary")
    st.caption("In AI mode, your trip details are sent to Google Gemini. Avoid entering sensitive personal information.")
    col1, col2 = st.columns(2)
    with col1:
        submit = st.button("Plan My Trip", type="primary", width="stretch", key="submit_btn")
    with col2:
        st.button("Clear Form", width="stretch", key="clear_btn", on_click=_clear_form)
    return {"destination": destination, "origin": origin, "start_date": start_date, "duration": duration,
            "budget": budget or None, "user_input": user_input, "travel_style": travel_style,
            "accommodation": accommodation, "interests": interests, "dietary": dietary, "submit": submit}


def render_preferences_summary(preferences: Dict[str, Any]) -> None:
    """
    Render a summary of extracted preferences (mobile-responsive).

    Args:
        preferences: Preferences dictionary.
    """
    st.subheader("✅ Extracted Preferences")

    if not preferences:
        st.info("No preferences extracted yet.")
        return

    # Responsive columns - stack on mobile
    cols = st.columns(3)

    with cols[0]:
        if preferences.get("interests"):
            st.markdown("**Interests:**")
            for interest in preferences["interests"]:
                st.markdown(f"- {safe_text(interest)}")

    with cols[1]:
        if preferences.get("travel_style"):
            st.markdown("**Travel Style:**")
            st.markdown(f"- {safe_text(preferences['travel_style'])}")

        if preferences.get("accommodation_type"):
            st.markdown("**Accommodation:**")
            st.markdown(f"- {safe_text(preferences['accommodation_type'])}")

    with cols[2]:
        if preferences.get("dietary_restrictions"):
            st.markdown("**Dietary Restrictions:**")
            for restriction in preferences["dietary_restrictions"]:
                st.markdown(f"- {safe_text(restriction)}")

    if preferences.get("special_requirements"):
        st.markdown("**Special requirements:**")
        for requirement in preferences["special_requirements"]:
            st.markdown(f"- {safe_text(requirement)}")
    if preferences.get("additional_notes"):
        st.caption(safe_text(preferences["additional_notes"]))


def render_recommendations(recommendations: Dict[str, Any]) -> None:
    """
    Render travel recommendations.

    Args:
        recommendations: Recommendations dictionary.
    """
    st.subheader(f"🌟 Recommendations for {safe_text(recommendations.get('destination', 'Destination'))}")

    if "recommendations" not in recommendations:
        st.warning("No recommendations available.")
        return

    recs = recommendations["recommendations"]

    tabs = st.tabs(["Attractions", "Accommodations", "Dining", "Transportation", "Tips"])

    with tabs[0]:
        if recs.get("attractions"):
            for attraction in recs["attractions"]:
                st.markdown(f"• {safe_text(attraction)}")
        else:
            st.info("No specific attractions listed. Check the full recommendations below.")

    with tabs[1]:
        if recs.get("accommodations"):
            for accommodation in recs["accommodations"]:
                st.markdown(f"• {safe_text(accommodation)}")
        else:
            st.info("No specific accommodations listed. Check the full recommendations below.")

    with tabs[2]:
        if recs.get("dining"):
            for restaurant in recs["dining"]:
                st.markdown(f"• {safe_text(restaurant)}")
        else:
            st.info("No specific dining options listed. Check the full recommendations below.")

    with tabs[3]:
        if recs.get("transportation"):
            for transport in recs["transportation"]:
                st.markdown(f"• {safe_text(transport)}")
        else:
            st.info("No specific transportation options listed.")

    with tabs[4]:
        if recs.get("tips"):
            for tip in recs["tips"]:
                st.markdown(f"• {safe_text(tip)}")
        else:
            st.info("No specific tips provided.")

    # Full recommendations in expander
    with st.expander("📄 View Full Recommendations"):
        st.text(recs.get("full_text", "No full text available."))


def render_itinerary(itinerary_data: Dict[str, Any]) -> None:
    """
    Render the travel itinerary (mobile-responsive).

    Args:
        itinerary_data: Itinerary dictionary.
    """
    if "itinerary" not in itinerary_data:
        st.warning("No itinerary available.")
        return

    st.subheader(
        f"📅 {itinerary_data.get('duration', 'N')}-Day Itinerary for "
        f"{safe_text(itinerary_data.get('destination', 'Destination'))}"
    )

    itinerary = itinerary_data["itinerary"]

    for day_data in itinerary:
        day_num = day_data.get("day", 1)
        date = day_data.get("date")

        with st.container():
            day_header = f"Day {day_num}"
            if date:
                day_header += f" - {date}"

            st.markdown(f"### {day_header}")

            # Responsive columns - stack on mobile
            col1, col2, col3 = st.columns(3)

            with col1:
                if day_data.get("morning"):
                    st.markdown("**🌅 Morning**")
                    for activity in day_data["morning"]:
                        st.markdown(f"• {safe_text(activity)}")

            with col2:
                if day_data.get("afternoon"):
                    st.markdown("**☀️ Afternoon**")
                    for activity in day_data["afternoon"]:
                        st.markdown(f"• {safe_text(activity)}")

            with col3:
                if day_data.get("evening"):
                    st.markdown("**🌙 Evening**")
                    for activity in day_data["evening"]:
                        st.markdown(f"• {safe_text(activity)}")

            if day_data.get("notes"):
                with st.expander("📝 Notes & Tips"):
                    for note in day_data["notes"]:
                        st.markdown(f"• {safe_text(note)}")

            st.divider()

    # Full itinerary in expander
    with st.expander("📄 View Full Itinerary Text"):
        st.text(itinerary_data.get("raw_response", "No full text available."))


def render_about_page() -> None:
    st.header("About AI-Powered Travel Planner Assistant")
    st.markdown(
        """
Three agents coordinate preference extraction, travel ideas, and a day-by-day itinerary.

- **Demo mode:** local, illustrative sample data; no API key or external requests.
- **AI mode:** Google Gemini generates suggestions. It does not query live flight or hotel inventory, make bookings, or verify prices, schedules, accessibility, dietary certification or entry requirements.
- **Privacy:** trip results stay in the current Streamlit session; AI mode sends trip details to Google. Hosting and provider policies may apply. Avoid entering unnecessary sensitive information.
- **Export:** download the completed plan as Markdown or JSON.

For setup, source code and support, visit the [GitHub repository](https://github.com/josephjilovec/AI-Powered-Travel-Planner-Assistant).
"""
    )


def render_error_message(error: Exception) -> None:
    """
    Render a friendly error message to the user.

    Args:
        error: Exception that occurred.
    """
    # Friendly error message - UX Safety Feature
    st.error("😅 Oops! The travel spirits are busy. Please try again in a moment.")
    st.info(
        "If this problem persists, check your internet connection or try again later. "
        "You can also try using the 'Fill with Sample Data' button to test the app."
    )


def render_loading_state(message: str = "Processing...") -> None:
    """
    Render a loading state.

    Args:
        message: Loading message to display.
    """
    st.info(f"⏳ {message} Please wait while we process your request...")

