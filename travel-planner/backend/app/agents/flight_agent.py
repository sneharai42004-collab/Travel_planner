from app.agents.state import TravelState
from app.services import amadeus_client


async def run(state: TravelState) -> TravelState:
    req = state["request"]
    flights = await amadeus_client.search_flights(
        origin=req["origin"],
        destination=req["destination"],
        depart_date=req["start_date"],
        travelers=req["travelers"],
    )
    flights = sorted(flights, key=lambda f: f["price"])

    log = state.get("agent_log", [])
    log.append(f"[FlightAgent] Found {len(flights)} flight option(s), cheapest ${flights[0]['price']:.2f}" if flights else "[FlightAgent] No flights found")

    return {**state, "flights": flights, "agent_log": log}
