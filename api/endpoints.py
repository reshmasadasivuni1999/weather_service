from fastapi import APIRouter, Query, Response
from fastapi.responses import JSONResponse
import pandas as pd
from services.weather import fetch_open_meteo, store_weather_data, get_weather_data
from services.export import df_to_excel_bytes, plot_timeseries_png, build_pdf

router = APIRouter()

@router.get("/")
def root():
    """
    Root endpoint: Welcome message and API usage info.
    """
    return {
        "message": "Welcome to the Weather Report API!",
        "usage": {
            "/weather-report": "Fetch and store weather data for a location (lat, lon)",
            "/export/excel": "Download last 48h weather data as Excel (.xlsx)",
            "/export/pdf": "Download last 48h weather report as PDF with chart"
        },
        "docs": "/docs"
    }

@router.get("/weather-report")
async def weather_report(lat: float = Query(...), lon: float = Query(...)):
    """
    Calls Open-Meteo API for past 48h, saves to SQLite, returns summary.
    """
    try:
        df = await fetch_open_meteo(lat, lon)
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Failed to fetch weather data: {str(e)}"})
    summary = store_weather_data(lat, lon, df)
    summary["message"] = "Weather points processed"
    return summary

@router.get("/export/excel")
def export_excel(lat: float = Query(...), lon: float = Query(...)):
    """
    Returns last 48h as .xlsx (timestamp, temperature_2m, relative_humidity_2m).
    """
    try:
        df = get_weather_data(lat, lon, hours=48)
        if df is None:
            return JSONResponse(status_code=404, content={"error": "No data found. Run /weather-report first."})
        content = df_to_excel_bytes(df)
        return Response(
            content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": 'attachment; filename="weather_data.xlsx"'},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Failed to generate Excel: {str(e)}"})

@router.get("/export/pdf")
def export_pdf(lat: float = Query(...), lon: float = Query(...)):
    """
    Generates a PDF with title, metadata, and a line chart.
    """
    try:
        df = get_weather_data(lat, lon, hours=48)
        if df is None:
            return JSONResponse(status_code=404, content={"error": "No data found. Run /weather-report first."})
        chart_png = plot_timeseries_png(df)
        pdf_bytes = build_pdf(
            location=f"({lat:.4f}, {lon:.4f})",
            df=df,
            chart_png=chart_png,
            meta={
                "source": "Open-Meteo API",
                "lat": lat,
                "lon": lon,
                "points": len(df),
                "note": "Data is for the last 48 hours."
            }
        )
        return Response(
            pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="weather_report.pdf"'},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": f"Failed to generate PDF: {str(e)}"})
