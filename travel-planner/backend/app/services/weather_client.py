"""
OpenWeather One Call / 5-day forecast client with mock fallback.
Docs: https://openweathermap.org/api/one-call-3
"""
import random
from datetime import date, timedelta
import httpx
from app.config import settings


async def get_forecast(city: str, start_date: str, end_date: str) -> list[dict]:
    days = _date_range(start_date, end_date)

    if settings.openweather_api_key:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                geo = await client.get(
                    "https://api.openweathermap.org/geo/1.0/direct",
                    params={"q": city, "limit": 1, "appid": settings.openweather_api_key},
                )
                geo.raise_for_status()
                loc = geo.json()
                if not loc:
                    raise ValueError("city not found")
                lat, lon = loc[0]["lat"], loc[0]["lon"]

                fc = await client.get(
                    "https://api.openweathermap.org/data/2.5/forecast",
                    params={"lat": lat, "lon": lon, "appid": settings.openweather_api_key, "units": "metric"},
                )
                fc.raise_for_status()
                return _aggregate_daily(fc.json().get("list", []), days)
        except Exception:
            if not settings.use_mock_fallback:
                raise

    return _mock_weather(days)


def _date_range(start_date: str, end_date: str) -> list[str]:
    d1 = date.fromisoformat(start_date)
    d2 = date.fromisoformat(end_date)
    n = max((d2 - d1).days + 1, 1)
    return [(d1 + timedelta(days=i)).isoformat() for i in range(n)]


def _aggregate_daily(entries: list[dict], days: list[str]) -> list[dict]:
    by_day: dict[str, list[dict]] = {}
    for e in entries:
        d = e["dt_txt"].split(" ")[0]
        by_day.setdefault(d, []).append(e)

    result = []
    for d in days:
        bucket = by_day.get(d)
        if not bucket:
            result.append(_mock_weather([d])[0])
            continue
        temps = [b["main"]["temp"] for b in bucket]
        result.append(
            {
                "date": d,
                "temp_high_c": round(max(temps), 1),
                "temp_low_c": round(min(temps), 1),
                "condition": bucket[0]["weather"][0]["main"],
                "precipitation_chance": round(bucket[0].get("pop", 0) * 100),
            }
        )
    return result


def _mock_weather(days: list[str]) -> list[dict]:
    conditions = ["Sunny", "Partly Cloudy", "Clear", "Light Rain"]
    return [
        {
            "date": d,
            "temp_high_c": round(random.uniform(24, 34), 1),
            "temp_low_c": round(random.uniform(18, 23), 1),
            "condition": random.choice(conditions),
            "precipitation_chance": random.randint(0, 40),
        }
        for d in days
    ]
