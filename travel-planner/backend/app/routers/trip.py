from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.schemas import TripRequest, TripPlan
from app.graph import run_trip_pipeline

router = APIRouter(prefix="/api", tags=["trip"])


@router.post("/plan-trip", response_model=TripPlan)
async def plan_trip(req: TripRequest):
    if req.end_date < req.start_date:
        raise HTTPException(400, "end_date must be after start_date")

    final_state = await run_trip_pipeline(req.model_dump(mode="json"))

    return TripPlan(
        request=req,
        flights=final_state.get("flights", []),
        hotels=final_state.get("hotels", []),
        weather=final_state.get("weather", []),
        budget=final_state.get("budget", {}),
        itinerary=final_state.get("itinerary", []),
        pdf_path=final_state.get("pdf_path"),
        agent_log=final_state.get("agent_log", []),
    )


@router.get("/download-pdf")
async def download_pdf(path: str):
    return FileResponse(path, media_type="application/pdf", filename=path.split("/")[-1])
