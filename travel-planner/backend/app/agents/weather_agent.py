from app.agents.state import TravelState
from app.services import weather_client, maps_client


async def run(state: TravelState) -> TravelState:
    req = state["request"]
    weather = await weather_client.get_forecast(req["destination"], req["start_date"], req["end_date"])
    poi = await maps_client.search_points_of_interest(req["destination"], req.get("preferences", []))

    log = state.get("agent_log", [])
    log.append(f"[WeatherAgent] {len(weather)}-day forecast retrieved, {len(poi)} point(s) of interest found")

    return {**state, "weather": weather, "points_of_interest": poi, "agent_log": log}
