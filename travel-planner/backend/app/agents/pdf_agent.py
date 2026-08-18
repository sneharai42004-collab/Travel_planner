from app.agents.state import TravelState
from app.services.pdf_generator import generate_itinerary_pdf


def run(state: TravelState) -> TravelState:
    trip_plan_dict = {
        "request": state["request"],
        "flights": state.get("flights", []),
        "hotels": state.get("hotels", []),
        "weather": state.get("weather", []),
        "budget": state.get("budget", {}),
        "itinerary": state.get("itinerary", []),
    }
    path = generate_itinerary_pdf(trip_plan_dict)

    log = state.get("agent_log", [])
    log.append(f"[PDFAgent] Exported itinerary to {path}")

    return {**state, "pdf_path": path, "agent_log": log}
