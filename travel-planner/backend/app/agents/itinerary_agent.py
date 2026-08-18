from datetime import date, timedelta
from app.agents.state import TravelState


def run(state: TravelState) -> TravelState:
    req = state["request"]
    weather = state.get("weather", [])
    poi = state.get("points_of_interest", [])

    start = date.fromisoformat(req["start_date"])
    end = date.fromisoformat(req["end_date"])
    nights = max((end - start).days, 1)
    total_days = nights + 1

    # round-robin points of interest across days so activities don't repeat
    itinerary = []
    poi_pool = poi.copy()
    for i in range(total_days):
        day_date = start + timedelta(days=i)
        day_weather = next((w for w in weather if w["date"] == day_date.isoformat()), None)

        activities = []
        for _ in range(min(3, len(poi_pool)) or 0):
            if poi_pool:
                activities.append(poi_pool.pop(0))
        if not poi_pool and poi:
            poi_pool = poi.copy()  # recycle if we ran out

        activity_lines = [f'{a["name"]} ({a["category"]})' for a in activities] or ["Free time to explore"]

        rainy = day_weather and day_weather["precipitation_chance"] > 50
        summary = "Indoor-friendly day (rain likely)" if rainy else "Outdoor exploration day"
        if i == 0:
            summary = "Arrival & settling in"
        elif i == total_days - 1:
            summary = "Last-minute shopping & departure"

        itinerary.append(
            {
                "day_number": i + 1,
                "date": day_date.isoformat(),
                "summary": summary,
                "activities": activity_lines,
            }
        )

    log = state.get("agent_log", [])
    log.append(f"[ItineraryAgent] Built {len(itinerary)}-day itinerary")

    return {**state, "itinerary": itinerary, "agent_log": log}
