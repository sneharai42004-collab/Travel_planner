from app.agents.state import TravelState
from app.services import amadeus_client


async def run(state: TravelState) -> TravelState:
    req = state["request"]
    hotels = await amadeus_client.search_hotels(
        city_code=req["destination"],
        check_in=req["start_date"],
        check_out=req["end_date"],
        travelers=req["travelers"],
    )
    hotels = sorted(hotels, key=lambda h: h["total_price"])

    log = state.get("agent_log", [])
    log.append(f"[HotelAgent] Found {len(hotels)} hotel option(s), cheapest total ${hotels[0]['total_price']:.2f}" if hotels else "[HotelAgent] No hotels found")

    return {**state, "hotels": hotels, "agent_log": log}
