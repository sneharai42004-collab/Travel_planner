"""
Planner Agent
-------------
Entry point of the graph. Validates the trip request, derives useful
derived fields (trip length, per-night budget ceiling), and leaves a
short note for downstream agents / the final itinerary write-up.

This is intentionally the one agent most likely to be swapped for a
real LLM call (see call_llm below) once you plug in an OPENAI_API_KEY -
right now it runs on simple deterministic logic so the whole pipeline
works with zero external dependencies.
"""
from datetime import date
from app.agents.state import TravelState


def run(state: TravelState) -> TravelState:
    req = state["request"]
    start = date.fromisoformat(req["start_date"])
    end = date.fromisoformat(req["end_date"])
    nights = max((end - start).days, 1)

    note = (
        f"Trip: {req['origin']} -> {req['destination']}, {nights} night(s), "
        f"{req['travelers']} traveler(s), budget ${req['budget_total']:.2f}. "
        f"Preferences: {', '.join(req.get('preferences') or []) or 'none specified'}."
    )

    log = state.get("agent_log", [])
    log.append(f"[Planner] {note}")

    return {**state, "plan_notes": note, "agent_log": log}


async def call_llm_for_plan(req: dict) -> str:
    """
    Optional: use an LLM to turn loose preferences into a structured travel
    brief. Wired up but not required for the pipeline to run.
    """
    from app.config import settings
    if not settings.openai_api_key:
        return ""
    from langchain_openai import ChatOpenAI

    llm = ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key, temperature=0.3)
    prompt = (
        "You are a travel planning assistant. Given this trip request, write a 2-sentence "
        f"planning brief covering pacing and priorities: {req}"
    )
    result = await llm.ainvoke(prompt)
    return result.content
