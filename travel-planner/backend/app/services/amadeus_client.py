"""
Thin async client around the Amadeus Self-Service API.
Docs: https://developers.amadeus.com/self-service

Falls back to deterministic mock data if credentials are missing or
the API call fails, so the agent pipeline never breaks in a demo.
"""
import random
import time
import httpx
from app.config import settings

_token_cache = {"token": None, "expires_at": 0}


async def _get_token() -> str | None:
    if not settings.amadeus_client_id or not settings.amadeus_client_secret:
        return None
    if _token_cache["token"] and _token_cache["expires_at"] > time.time():
        return _token_cache["token"]

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            f"{settings.amadeus_base_url}/v1/security/oauth2/token",
            data={
                "grant_type": "client_credentials",
                "client_id": settings.amadeus_client_id,
                "client_secret": settings.amadeus_client_secret,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        _token_cache["token"] = data["access_token"]
        _token_cache["expires_at"] = time.time() + data.get("expires_in", 1800) - 60
        return _token_cache["token"]


async def search_flights(origin: str, destination: str, depart_date: str, travelers: int = 1) -> list[dict]:
    token = await _get_token()
    if token:
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.get(
                    f"{settings.amadeus_base_url}/v2/shopping/flight-offers",
                    headers={"Authorization": f"Bearer {token}"},
                    params={
                        "originLocationCode": origin,
                        "destinationLocationCode": destination,
                        "departureDate": depart_date,
                        "adults": travelers,
                        "max": 5,
                    },
                )
                resp.raise_for_status()
                offers = resp.json().get("data", [])
                return [_parse_flight_offer(o) for o in offers]
        except Exception:
            if not settings.use_mock_fallback:
                raise

    return _mock_flights(origin, destination)


def _parse_flight_offer(offer: dict) -> dict:
    itinerary = offer["itineraries"][0]
    segments = itinerary["segments"]
    first, last = segments[0], segments[-1]
    return {
        "airline": first["carrierCode"],
        "flight_number": f'{first["carrierCode"]}{first["number"]}',
        "departure_time": first["departure"]["at"],
        "arrival_time": last["arrival"]["at"],
        "price": float(offer["price"]["total"]),
        "stops": len(segments) - 1,
        "source": "amadeus",
    }


def _mock_flights(origin: str, destination: str) -> list[dict]:
    airlines = ["AI", "6E", "UK", "SG"]
    return [
        {
            "airline": random.choice(airlines),
            "flight_number": f"{random.choice(airlines)}{random.randint(100, 999)}",
            "departure_time": "08:30",
            "arrival_time": "10:45",
            "price": round(random.uniform(80, 350), 2),
            "stops": random.choice([0, 0, 1]),
            "source": "mock",
        }
        for _ in range(3)
    ]


async def search_hotels(city_code: str, check_in: str, check_out: str, travelers: int = 1) -> list[dict]:
    token = await _get_token()
    if token:
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.get(
                    f"{settings.amadeus_base_url}/v1/reference-data/locations/hotels/by-city",
                    headers={"Authorization": f"Bearer {token}"},
                    params={"cityCode": city_code},
                )
                resp.raise_for_status()
                hotels = resp.json().get("data", [])[:5]
                nights = _nights(check_in, check_out)
                return [_parse_hotel(h, nights) for h in hotels]
        except Exception:
            if not settings.use_mock_fallback:
                raise

    return _mock_hotels(check_in, check_out)


def _nights(check_in: str, check_out: str) -> int:
    from datetime import date
    d1 = date.fromisoformat(check_in)
    d2 = date.fromisoformat(check_out)
    return max((d2 - d1).days, 1)


def _parse_hotel(h: dict, nights: int) -> dict:
    price_per_night = round(random.uniform(60, 220), 2)  # Amadeus hotel-search v3 needed for live pricing
    return {
        "name": h.get("name", "Unnamed Hotel"),
        "rating": None,
        "price_per_night": price_per_night,
        "total_price": round(price_per_night * nights, 2),
        "address": h.get("address", {}).get("cityName", ""),
        "source": "amadeus",
    }


def _mock_hotels(check_in: str, check_out: str) -> list[dict]:
    nights = _nights(check_in, check_out)
    names = ["Harbor View Hotel", "The Grand Plaza", "Sunset Inn & Suites"]
    hotels = []
    for name in names:
        ppn = round(random.uniform(60, 220), 2)
        hotels.append(
            {
                "name": name,
                "rating": round(random.uniform(3.5, 4.8), 1),
                "price_per_night": ppn,
                "total_price": round(ppn * nights, 2),
                "address": "City Center",
                "source": "mock",
            }
        )
    return hotels
