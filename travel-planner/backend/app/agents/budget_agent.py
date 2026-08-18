from datetime import date
from app.agents.state import TravelState

FOOD_PER_PERSON_PER_DAY = 35.0
ACTIVITIES_PER_PERSON_PER_DAY = 25.0
BUFFER_RATE = 0.10  # 10% contingency


def run(state: TravelState) -> TravelState:
    req = state["request"]
    flights = state.get("flights", [])
    hotels = state.get("hotels", [])

    nights = max((date.fromisoformat(req["end_date"]) - date.fromisoformat(req["start_date"])).days, 1)
    travelers = req["travelers"]

    cheapest_flight = flights[0]["price"] * travelers if flights else 0.0
    cheapest_hotel = hotels[0]["total_price"] if hotels else 0.0
    food = FOOD_PER_PERSON_PER_DAY * travelers * (nights + 1)
    activities = ACTIVITIES_PER_PERSON_PER_DAY * travelers * (nights + 1)

    subtotal = cheapest_flight + cheapest_hotel + food + activities
    buffer = subtotal * BUFFER_RATE
    total = subtotal + buffer
    remaining = req["budget_total"] - total

    budget = {
        "flights": round(cheapest_flight, 2),
        "hotel": round(cheapest_hotel, 2),
        "food_estimate": round(food, 2),
        "activities_estimate": round(activities, 2),
        "misc_buffer": round(buffer, 2),
        "total_estimate": round(total, 2),
        "remaining": round(remaining, 2),
        "within_budget": remaining >= 0,
    }

    log = state.get("agent_log", [])
    status = "within budget" if budget["within_budget"] else "OVER budget"
    log.append(f"[BudgetAgent] Estimated total ${total:.2f} vs budget ${req['budget_total']:.2f} -> {status}")

    return {**state, "budget": budget, "agent_log": log}
