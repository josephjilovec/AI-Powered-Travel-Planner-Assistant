"""
Mock data generator for demo mode.

Provides sample data when API key is not available.
"""

from typing import Any, Dict, List

import logging

logger = logging.getLogger(__name__)


def get_mock_preferences(user_input: str) -> Dict[str, Any]:
    """
    Generate mock preferences based on user input.

    Args:
        user_input: User's natural language input.

    Returns:
        Mock preferences dictionary.
    """
    # Extract some keywords from user input for more realistic mock data
    user_lower = user_input.lower()
    
    interests = []
    if any(word in user_lower for word in ["museum", "art", "gallery"]):
        interests.append("Museums")
    if any(word in user_lower for word in ["beach", "ocean", "sea"]):
        interests.append("Beaches")
    if any(word in user_lower for word in ["food", "dining", "restaurant", "cuisine"]):
        interests.append("Food & Dining")
    if any(word in user_lower for word in ["history", "historic", "ancient"]):
        interests.append("History")
    if any(word in user_lower for word in ["nature", "hiking", "outdoor"]):
        interests.append("Nature")

    travel_style = None
    if any(word in user_lower for word in ["budget", "cheap", "affordable"]):
        travel_style = "Budget"
    elif any(word in user_lower for word in ["luxury", "premium", "high-end"]):
        travel_style = "Luxury"

    accommodation = None
    if any(word in user_lower for word in ["hotel"]):
        accommodation = "Hotel"
    elif any(word in user_lower for word in ["hostel"]):
        accommodation = "Hostel"
    elif any(word in user_lower for word in ["airbnb", "apartment"]):
        accommodation = "Airbnb"

    dietary = []
    if "vegetarian" in user_lower:
        dietary.append("Vegetarian")
    if "vegan" in user_lower:
        dietary.append("Vegan")
    if "kosher" in user_lower:
        dietary.append("Kosher")
    if "halal" in user_lower:
        dietary.append("Halal")
    if "allergy" in user_lower or "allergic" in user_lower:
        dietary.append("Allergy: confirm details with traveler")
    if any(word in user_lower for word in ["gluten", "celiac"]):
        dietary.append("Gluten-free")

    requirements = []
    if any(word in user_lower for word in ("wheelchair", "accessibility", "mobility")):
        requirements.append("Check step-free access and mobility accommodations")
    return {
        "interests": interests,
        "travel_style": travel_style,
        "accommodation_type": accommodation,
        "dietary_restrictions": dietary,
        "special_requirements": requirements,
        "additional_notes": "Demo mode - preferences extracted from keywords",
    }


def get_mock_recommendations(destination: str, preferences: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate mock recommendations for a destination.

    Args:
        destination: Travel destination.
        preferences: User preferences.

    Returns:
        Mock recommendations dictionary.
    """
    interests = {str(i).casefold() for i in preferences.get("interests", [])}
    
    attractions = [
        f"Explore the historic city center of {destination}",
        "Visit local museums and art galleries",
        "Take a guided walking tour",
        "Experience local markets and shopping districts",
    ]
    
    if "beaches" in interests:
        attractions.append("Relax at beautiful beaches")
    if "nature" in interests:
        attractions.append("Hike scenic nature trails")

    accommodations = [
        f"Compare accommodation options in convenient areas of {destination}",
        "Check location, cancellation terms and recent guest reviews",
    ]

    if preferences.get("accommodation_type"):
        accommodations.insert(0, f"Research {preferences['accommodation_type']} options matching your needs")

    dining = [
        "Fine dining restaurants with local cuisine",
        "Street food markets for authentic flavors",
        "Cafes and bistros for casual dining",
    ]

    if preferences.get("dietary_restrictions"):
        dietary_list = ", ".join(preferences["dietary_restrictions"])
        dining.append(f"Research dining for {dietary_list}; confirm ingredients, certification and cross-contact directly")

    transportation = [
        "Public transportation system (metro/bus)",
        "Taxi and ride-sharing services",
        "Walking and bike rentals",
    ]

    tips = [
        "Research seasonal weather and opening hours for your actual dates",
        "Learn a few basic phrases in the local language",
        "Carry cash for small vendors and markets",
        "Respect local customs and traditions",
    ]

    if preferences.get("special_requirements"):
        tips.append("Confirm accessibility or other special requirements directly with every provider")

    full_text = f"""
# Travel Recommendations for {destination}

## Top Attractions
{chr(10).join(f"- {attr}" for attr in attractions)}

## Accommodations
{chr(10).join(f"- {acc}" for acc in accommodations)}

## Dining
{chr(10).join(f"- {din}" for din in dining)}

## Transportation
{chr(10).join(f"- {trans}" for trans in transportation)}

## Tips & Advice
{chr(10).join(f"- {tip}" for tip in tips)}

*Illustrative demo only. No live search, availability or prices were checked.*
    """.strip()

    return {
        "destination": destination,
        "attractions": attractions,
        "accommodations": accommodations,
        "dining": dining,
        "transportation": transportation,
        "tips": tips,
        "full_text": full_text,
    }


def get_mock_itinerary(
    destination: str, duration: int, preferences: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Generate mock itinerary for a destination.

    Args:
        destination: Travel destination.
        duration: Number of days.
        preferences: User preferences.

    Returns:
        List of day dictionaries.
    """
    itinerary = []
    interests = {str(i).casefold() for i in preferences.get("interests", [])}

    for day in range(1, duration + 1):
        day_data = {
            "day": day,
            "date": None,
            "morning": [],
            "afternoon": [],
            "evening": [],
            "notes": [],
        }

        if day == 1:
            day_data["morning"] = [
                f"Arrive in {destination} and check into accommodation",
                "Get oriented with a city map and transportation pass",
            ]
            day_data["afternoon"] = [
                "Take a guided walking tour of the historic center",
                "Visit a local market to experience the culture",
            ]
            day_data["evening"] = [
                "Enjoy dinner at a local restaurant",
                "Take a leisurely evening stroll",
            ]
            day_data["notes"] = [
                "Take it easy on the first day to adjust to time zone",
            ]

        elif day == duration:
            day_data["morning"] = [
                "Visit any remaining must-see attractions",
                "Last-minute souvenir shopping",
            ]
            day_data["afternoon"] = [
                "Enjoy a final meal at a favorite restaurant",
                "Prepare for departure",
            ]
            day_data["evening"] = [
                "Departure or final evening in the city",
            ]
            day_data["notes"] = [
                "Check out time and airport transfer arrangements",
            ]

        else:
            if "museums" in interests:
                day_data["morning"] = [
                    f"Visit museums and art galleries in {destination}",
                ]
            else:
                day_data["morning"] = [
                    f"Explore {destination}'s main attractions",
                ]

            if "beaches" in interests:
                day_data["afternoon"] = [
                    "Relax at the beach or waterfront",
                    "Enjoy water activities",
                ]
            elif "nature" in interests:
                day_data["afternoon"] = [
                    "Hike nature trails or visit parks",
                    "Enjoy outdoor activities",
                ]
            else:
                day_data["afternoon"] = [
                    "Continue exploring the city",
                    "Visit local neighborhoods",
                ]

            if "food & dining" in interests:
                day_data["evening"] = [
                    "Food tour or cooking class",
                    "Dinner at a recommended restaurant",
                ]
            else:
                day_data["evening"] = [
                    "Evening entertainment or nightlife",
                    "Dinner and relaxation",
                ]

            day_data["notes"] = [
                "Wear comfortable walking shoes",
                "Check opening hours for attractions",
            ]

        if preferences.get("dietary_restrictions"):
            day_data["notes"].append("Verify dietary requirements with meal providers before visiting")
        if preferences.get("special_requirements"):
            day_data["notes"].append("Confirm special requirements and accessibility before traveling")
        itinerary.append(day_data)

    return itinerary

