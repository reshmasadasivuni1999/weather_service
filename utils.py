import io
import base64
import datetime as dt
from typing import Tuple
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle


def df_to_excel_bytes(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    df.to_excel(buf, index=False, sheet_name="weather")
    buf.seek(0)
    return buf.read()

def plot_timeseries_png(df: pd.DataFrame) -> bytes:
    df_plot = df.copy()
    df_plot["timestamp"] = pd.to_datetime(df_plot["timestamp"])
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df_plot["timestamp"], df_plot["temperature_2m"], label="Temperature (°C)")
    ax.plot(df_plot["timestamp"], df_plot["relative_humidity_2m"], label="Humidity (%)")
    ax.set_xlabel("Time")
    ax.set_ylabel("Value")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    out = io.BytesIO()
    fig.savefig(out, format="png", dpi=160)
    plt.close(fig)
    out.seek(0)
    return out.read()

def build_pdf(location: str, df: pd.DataFrame, chart_png: bytes, meta: dict = None) -> bytes:
    """
    Generate a PDF report with title, metadata, chart, and a data table using ReportLab.
    meta: dict with extra metadata (e.g., source, lat, lon, points, note)
    """
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    width, height = letter
    margin = 40
    y = height - margin

    c.setFont("Helvetica-Bold", 20)
    c.drawString(margin, y, "Weather Report")
    y -= 30

    c.setFont("Helvetica", 12)
    start_iso = df["timestamp"].iloc[0]
    end_iso = df["timestamp"].iloc[-1]
    c.drawString(margin, y, f"Location: {location}")
    y -= 18
    c.drawString(margin, y, f"Date range: {start_iso} to {end_iso}")
    y -= 18
    c.drawString(margin, y, f"Generated: {dt.datetime.now().strftime('%Y-%m-%d %H:%M')}")
    y -= 18
    if meta:
        if "source" in meta:
            c.drawString(margin, y, f"Source: {meta['source']}")
            y -= 18
        if "lat" in meta and "lon" in meta:
            c.drawString(margin, y, f"Coordinates: ({meta['lat']:.4f}, {meta['lon']:.4f})")
            y -= 18
        if "points" in meta:
            c.drawString(margin, y, f"Data points: {meta['points']}")
            y -= 18
        if "note" in meta:
            c.drawString(margin, y, f"Note: {meta['note']}")
            y -= 18
    y -= 12

    img = ImageReader(io.BytesIO(chart_png))
    chart_height = 160
    c.drawImage(img, margin, y - chart_height, width - 2 * margin, chart_height)
    y -= (chart_height + 20)

    preview = df.head(10)
    data = [["timestamp", "temperature_2m (°C)", "relative_humidity_2m (%)"]] + preview.values.tolist()
    table = Table(data, colWidths=[140, 120, 160])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 12),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    table.wrapOn(c, width - 2 * margin, y)
    table.drawOn(c, margin, y - 20 - 20 * len(data))

    c.showPage()
    c.save()
    buf.seek(0)
    return buf.read()

def report_html(location: str, df: pd.DataFrame) -> str:
    png = plot_timeseries_png(df)
    b64 = base64.b64encode(png).decode("ascii")
    start_iso = df["timestamp"].iloc[0]
    end_iso   = df["timestamp"].iloc[-1]
    style = """
    <style>
      body { font-family: Arial, sans-serif; padding: 16px; }
      h1 { margin: 0 0 8px 0; }
      .meta { color: #555; margin-bottom: 16px; }
      table { border-collapse: collapse; width: 100%; margin-top: 16px; font-size: 12px; }
      th, td { border: 1px solid #ddd; padding: 6px 8px; text-align: left; }
      th { background: #f2f2f2; }
      .chart { margin: 16px 0; }
    </style>
    """
    head = f"""
    <h1>Weather Report</h1>
    <div class="meta">
      <div><strong>Location:</strong> {location}</div>
      <div><strong>Date range:</strong> {start_iso} to {end_iso}</div>
      <div><strong>Generated:</strong> {dt.datetime.now().strftime("%Y-%m-%d %H:%M")}</div>
    </div>
    """
    chart = f'<div class="chart"><img src="data:image/png;base64,{b64}" style="width:100%;"/></div>'
    preview = df.head(10)
    rows = "\n".join(
        f"<tr><td>{r.timestamp}</td><td>{r.temperature_2m}</td><td>{r.relative_humidity_2m}</td></tr>"
        for r in preview.itertuples()
    )
    table = f"""
    <table>
      <thead><tr><th>timestamp</th><th>temperature_2m (°C)</th><th>relative_humidity_2m (%)</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
    """
    return f"<!doctype html><html><head>{style}</head><body>{head}{chart}{table}</body></html>"

    