from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import trip

app = FastAPI(
    title="Multi-Agent Travel Planner",
    description="LangGraph-orchestrated agents for flights, hotels, weather, budget and itinerary planning.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(trip.router)


@app.get("/")
async def root():
    return {"status": "ok", "service": "multi-agent-travel-planner"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
