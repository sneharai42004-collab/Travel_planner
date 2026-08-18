"""
Google Maps Places API client (Text Search) with mock fallback.
Docs: https://developers.google.com/maps/documentation/places/web-service/text-search
"""
import random
import httpx
from app.config import settings


async def search_points_of_interest(city: str, preferences: list[str]) -> list[dict]:
    if settings.google_maps_api_key:
        try:
            results = []
            async with httpx.AsyncClient(timeout=15) as client:
                queries = preferences or ["top attractions"]
                for pref in queries[:4]:
                    resp = await client.get(
                        "https://maps.googleapis.com/maps/api/place/textsearch/json",
                        params={"query": f"{pref} in {city}", "key": settings.google_maps_api_key},
                    )
                    resp.raise_for_status()
                    for place in resp.json().get("results", [])[:3]:
                        results.append(
                            {
                                "name": place.get("name"),
                                "category": pref,
                                "rating": place.get("rating"),
                                "address": place.get("formatted_address"),
                            }
                        )
            if results:
                return results
        except Exception:
            if not settings.use_mock_fallback:
                raise

    return _mock_places(city, preferences)


def _mock_places(city: str, preferences: list[str]) -> list[dict]:
    prefs = preferences or ["sightseeing", "food", "culture"]
    generic = {
        "sightseeing": ["Old Town Walk", "Scenic Viewpoint", "City Landmark Tour"],
        "food": ["Local Food Market", "Rooftop Restaurant", "Street Food Lane"],
        "beaches": ["Sunset Beach", "Coral Bay", "Palm Cove"],
        "museums": [f"{city} History Museum", "Modern Art Gallery", "Heritage Museum"],
        "culture": ["Traditional Dance Show", "Local Craft Workshop", "Temple Visit"],
        "nightlife": ["Live Music Bar", "Night Market", "Rooftop Lounge"],
    }
    places = []
    for p in prefs:
        options = generic.get(p.lower(), [f"{p.title()} Spot 1", f"{p.title()} Spot 2"])
        for name in options[:2]:
            places.append(
                {
                    "name": name,
                    "category": p,
                    "rating": round(random.uniform(3.8, 4.9), 1),
                    "address": f"{city} city center",
                }
            )
    return places
