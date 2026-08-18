from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class TripRequest(BaseModel):
    origin: str = Field(..., description="Origin city or IATA code, e.g. 'DEL'")
    destination: str = Field(..., description="Destination city or IATA code, e.g. 'GOI'")
    start_date: date
    end_date: date
    travelers: int = 1
    budget_total: float = Field(..., description="Total trip budget in USD")
    currency: str = "USD"
    preferences: list[str] = Field(default_factory=list, description="e.g. ['beaches','food','museums']")


class Flight(BaseModel):
    airline: str
    flight_number: str
    departure_time: str
    arrival_time: str
    price: float
    stops: int
    source: str  # "amadeus" | "mock"


class Hotel(BaseModel):
    name: str
    rating: Optional[float] = None
    price_per_night: float
    total_price: float
    address: str
    source: str


class WeatherDay(BaseModel):
    date: str
    temp_high_c: float
    temp_low_c: float
    condition: str
    precipitation_chance: int


class BudgetBreakdown(BaseModel):
    flights: float
    hotel: float
    food_estimate: float
    activities_estimate: float
    misc_buffer: float
    total_estimate: float
    remaining: float
    within_budget: bool


class ItineraryDay(BaseModel):
    day_number: int
    date: str
    summary: str
    activities: list[str]


class TripPlan(BaseModel):
    request: TripRequest
    flights: list[Flight]
    hotels: list[Hotel]
    weather: list[WeatherDay]
    budget: BudgetBreakdown
    itinerary: list[ItineraryDay]
    pdf_path: Optional[str] = None
    agent_log: list[str] = Field(default_factory=list)
