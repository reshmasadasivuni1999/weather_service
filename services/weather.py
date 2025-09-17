import datetime as dt
import pandas as pd
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from db import SessionLocal
from models import WeatherPoint
import httpx

def build_open_meteo_url(lat: float, lon: float) -> str:
    return (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&hourly=temperature_2m,relative_humidity_2m"
        f"&past_days=2&forecast_days=0&timezone=auto"
    )

async def fetch_open_meteo(lat: float, lon: float) -> pd.DataFrame:
    url = build_open_meteo_url(lat, lon)
    print(f"Fetching Open-Meteo API: {url}")
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url)
        try:
            data = r.json()
        except Exception as e:
            print(f"Failed to parse JSON. Raw response: {r.text[:500]}")
            raise RuntimeError(f"Open-Meteo API did not return valid JSON: {e}")
    print(f"Open-Meteo API response (truncated): {str(data)[:500]}")
    if "hourly" not in data:
        print(f"'hourly' key not found in API response. Full response: {str(data)[:500]}")
        raise RuntimeError("'hourly' key not found in Open-Meteo API response.")
    hours = data["hourly"].get("time")
    temps = data["hourly"].get("temperature_2m")
    hums  = data["hourly"].get("relative_humidity_2m")
    if not (hours and temps and hums):
        print(f"Missing time/temperature/humidity in API response. 'hourly': {str(data['hourly'])[:500]}")
        raise RuntimeError("Missing time/temperature/humidity in Open-Meteo API response.")
    df = pd.DataFrame(
        {"timestamp": hours, "temperature_2m": temps, "relative_humidity_2m": hums}
    )
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").tail(48)
    df["timestamp"] = df["timestamp"].dt.strftime("%Y-%m-%dT%H:%M")
    return df


def store_weather_data(lat: float, lon: float, df: pd.DataFrame) -> dict:
    """
    Store weather data DataFrame in the database. Returns summary dict.
    """
    inserted, skipped = 0, 0
    with SessionLocal() as s:
        for r in df.itertuples():
            wp = WeatherPoint(
                timestamp=r.timestamp,
                latitude=lat,
                longitude=lon,
                temperature_2m=float(r.temperature_2m),
                relative_humidity_2m=float(r.relative_humidity_2m),
            )
            try:
                s.add(wp)
                s.commit()
                inserted += 1
            except IntegrityError:
                s.rollback()
                skipped += 1
    return {
        "inserted": inserted,
        "skipped": skipped,
        "rows": len(df),
        "lat": lat,
        "lon": lon,
        "source": "Open-Meteo API"
    }

def get_weather_data(lat: float, lon: float, hours: int = 48) -> pd.DataFrame:
    """
    Retrieve last `hours` of weather data for a location from the database as a DataFrame.
    """
    now = dt.datetime.now(dt.timezone.utc)
    start = now - dt.timedelta(hours=hours)
    start_iso = start.strftime("%Y-%m-%dT%H:%M")
    with SessionLocal() as s:
        stmt = select(WeatherPoint).where(
            WeatherPoint.latitude == lat,
            WeatherPoint.longitude == lon,
            WeatherPoint.timestamp >= start_iso,
        ).order_by(WeatherPoint.timestamp.asc())
        rows = s.execute(stmt).scalars().all()
    if not rows:
        return None
    df = pd.DataFrame(
        [{
            "timestamp": r.timestamp,
            "temperature_2m": r.temperature_2m,
            "relative_humidity_2m": r.relative_humidity_2m
        } for r in rows]
    )
    return df
