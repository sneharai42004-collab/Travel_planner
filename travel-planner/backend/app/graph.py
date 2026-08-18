"""
Wires the seven agents into a single LangGraph pipeline:

  Planner -> Flight -> Hotel -> Weather -> Budget -> Itinerary -> PDF

Each node reads/writes to the shared TravelState dict, exactly the same
shape the diagram in the brief describes. Swap edges for conditional
routing (e.g. skip PDF export, re-run Flight search if over budget) by
using graph.add_conditional_edges instead of add_edge.
"""
from langgraph.graph import StateGraph, END
from app.agents.state import TravelState
from app.agents import (
    planner_agent,
    flight_agent,
    hotel_agent,
    weather_agent,
    budget_agent,
    itinerary_agent,
    pdf_agent,
)


def build_graph():
    graph = StateGraph(TravelState)

    graph.add_node("planner", planner_agent.run)
    graph.add_node("flights", flight_agent.run)
    graph.add_node("hotels", hotel_agent.run)
    graph.add_node("weather", weather_agent.run)
    graph.add_node("budget", budget_agent.run)
    graph.add_node("itinerary", itinerary_agent.run)
    graph.add_node("pdf", pdf_agent.run)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "flights")
    graph.add_edge("flights", "hotels")
    graph.add_edge("hotels", "weather")
    graph.add_edge("weather", "budget")
    graph.add_edge("budget", "itinerary")
    graph.add_edge("itinerary", "pdf")
    graph.add_edge("pdf", END)

    return graph.compile()


travel_graph = build_graph()


async def run_trip_pipeline(trip_request: dict) -> TravelState:
    initial_state: TravelState = {"request": trip_request, "agent_log": []}
    final_state = await travel_graph.ainvoke(initial_state)
    return final_state
