# Voyage — Multi-Agent Travel Planner

A multi-agent travel planning platform coordinating specialized AI agents
(Planner → Flight → Hotel → Weather → Budget → Itinerary → PDF Export)
via **LangGraph**, served through **FastAPI**, with a **React** frontend.
Real APIs: **Amadeus** (flights/hotels), **OpenWeather**, **Google Maps**.
Every API call has a deterministic mock fallback, so the app runs end-to-end
even before you get keys.

## 1. Prerequisites (install these first)

| Tool | Version | Check |
|---|---|---|
| Python | 3.11+ | `python3 --version` |
| Node.js | 20+ | `node --version` |
| npm | 10+ | `npm --version` |
| git | any | `git --version` |

Optional but recommended: `pyenv`/`venv` for Python isolation, VS Code with the Python + ES7 React extensions.

## 2. Get API keys (free tiers are enough to start)

1. **Amadeus for Developers** (flights + hotels, self-service/test tier, free): https://developers.amadeus.com/register
2. **OpenWeather** (free tier, 1000 calls/day): https://openweathermap.org/api
3. **Google Maps Platform** (Places API — needs a billing-enabled project, but has a monthly free credit): https://console.cloud.google.com/google/maps-apis
4. **OpenAI** (optional — only used if you want the Planner agent to reason with an LLM instead of deterministic logic): https://platform.openai.com/api-keys

You do **not** need all of these to run the project — leave any blank in `.env` and that agent automatically falls back to realistic mock data (`USE_MOCK_FALLBACK=true`).

## 3. Backend setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# open .env and paste in whichever API keys you have

uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` — FastAPI's auto-generated Swagger UI
lets you call `/api/plan-trip` directly and see the full agent pipeline run.

### What's installed and why

| Package | Role |
|---|---|
| `fastapi` + `uvicorn` | Web framework & ASGI server |
| `pydantic` / `pydantic-settings` | Request/response validation, typed config from `.env` |
| `langgraph` | Orchestrates the 7 agents as a directed graph (state machine) |
| `langchain-core` / `langchain-openai` | Optional LLM calls inside the Planner agent |
| `httpx` | Async HTTP client for Amadeus / OpenWeather / Google Maps |
| `reportlab` | Generates the exported PDF itinerary |
| `tenacity` | Retry helper (wire into service clients for production hardening) |
| `python-dotenv` | Loads `.env` in local dev |

## 4. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`. Vite proxies `/api/*` requests to the backend
on port 8000 (see `vite.config.js`), so no CORS setup is needed locally.

### What's installed and why

| Package | Role |
|---|---|
| `react` / `react-dom` | UI library |
| `vite` + `@vitejs/plugin-react` | Dev server & bundler |
| `tailwindcss` / `postcss` / `autoprefixer` | Styling |

## 5. Project structure

```
travel-planner/
├── backend/
│   ├── app/
│   │   ├── agents/          # the 7 agents — one file each, matches your diagram
│   │   │   ├── state.py         # shared TravelState passed node-to-node
│   │   │   ├── planner_agent.py
│   │   │   ├── flight_agent.py
│   │   │   ├── hotel_agent.py
│   │   │   ├── weather_agent.py
│   │   │   ├── budget_agent.py
│   │   │   ├── itinerary_agent.py
│   │   │   └── pdf_agent.py
│   │   ├── services/         # external API clients (mock fallback built in)
│   │   │   ├── amadeus_client.py
│   │   │   ├── weather_client.py
│   │   │   ├── maps_client.py
│   │   │   └── pdf_generator.py
│   │   ├── routers/
│   │   │   └── trip.py        # POST /api/plan-trip, GET /api/download-pdf
│   │   ├── graph.py           # LangGraph wiring: Planner→Flight→Hotel→Weather→Budget→Itinerary→PDF
│   │   ├── schemas.py         # Pydantic models (TripRequest, TripPlan, etc.)
│   │   ├── config.py          # env-driven settings
│   │   └── main.py            # FastAPI app
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── TripForm.jsx       # trip request form
    │   │   ├── AgentPipeline.jsx  # live view of the 7-agent pipeline
    │   │   └── ItineraryView.jsx  # results: flights, hotel, budget, day-by-day plan
    │   └── App.jsx
    └── package.json
```

## 6. How the pipeline works (matches your diagram exactly)

```
Planner Agent        validates trip request, derives trip length & notes
      ↓
Flight Search Agent   Amadeus flight-offers search (mock fallback)
      ↓
Hotel Agent           Amadeus hotel search (mock fallback)
      ↓
Weather Agent         OpenWeather forecast + Google Maps points of interest
      ↓
Budget Agent          reconciles flights+hotel+food+activities vs total budget
      ↓
Itinerary Generator   builds a day-by-day plan, weather-aware pacing
      ↓
PDF Export Agent      reportlab-generated downloadable itinerary PDF
```

Each agent is a plain async function operating on a shared `TravelState`
dict — that's the entire LangGraph contract (`app/agents/state.py` +
`app/graph.py`). This makes it trivial to:
- **Swap CrewAI in instead of LangGraph**: the agent functions don't change,
  only `graph.py`'s wiring would become CrewAI `Agent`/`Task`/`Crew` objects.
- **Add MCP servers**: give the Flight/Hotel/Weather agents MCP tool clients
  instead of direct `httpx` calls — same function signatures, same state flow.
- **Add conditional routing**: e.g. re-run Flight search on a cheaper fare
  class if the Budget agent reports over-budget — use
  `graph.add_conditional_edges()` from `budget` back to `flights`.

## 7. Next steps / where to extend

1. **Real Amadeus hotel pricing** — the current `search_hotels` call uses
   Amadeus's `hotels/by-city` endpoint for hotel IDs only; wire in
   `v3/shopping/hotel-offers` for live pricing once you're comfortable with
   the two-step Amadeus hotel flow.
2. **MCP integration** — expose each agent's service client
   (`amadeus_client`, `weather_client`, `maps_client`) as an MCP tool server
   so the agents become MCP tool-callers instead of direct HTTP callers.
   This is the natural place to add the "MCP" item from your stack list.
3. **CrewAI alternative** — if you'd rather demo CrewAI specifically, keep
   `app/agents/*.py` untouched and write a second `crew.py` that wraps the
   same functions as CrewAI `Task`s — good for a "we support both
   orchestration frameworks" talking point.
4. **Persistence** — add a Postgres/SQLite layer to save past trip plans
   per user (useful if you want auth + trip history in the React app).
5. **Streaming progress** — swap the polling-style frontend for a
   WebSocket/SSE endpoint so the UI reflects real per-agent completion
   instead of a simulated timer (`App.jsx`'s `setInterval` is a placeholder
   for this).

## 8. Quick sanity test (no API keys needed)

With `USE_MOCK_FALLBACK=true` (the default), you can run the whole pipeline
immediately:

```bash
curl -X POST http://localhost:8000/api/plan-trip \
  -H "Content-Type: application/json" \
  -d '{
        "origin": "DEL", "destination": "GOI",
        "start_date": "2026-09-10", "end_date": "2026-09-14",
        "travelers": 2, "budget_total": 1200,
        "preferences": ["beaches", "food"]
      }'
```

You should get back flights, a hotel, a weather forecast, a budget
breakdown, a day-by-day itinerary, and a path to a generated PDF.
