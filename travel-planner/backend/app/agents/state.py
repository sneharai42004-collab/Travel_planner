from typing import TypedDict, Any


class TravelState(TypedDict, total=False):
    request: dict          # raw TripRequest.dict()
    plan_notes: str         # planner agent's reasoning / normalized params
    flights: list[dict]
    hotels: list[dict]
    weather: list[dict]
    points_of_interest: list[dict]
    budget: dict
    itinerary: list[dict]
    pdf_path: str
    agent_log: list[str]
    error: str | None
