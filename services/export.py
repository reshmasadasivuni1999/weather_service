import io
import datetime as dt
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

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
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Weather Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    
    start_iso = df["timestamp"].iloc[0]
    end_iso = df["timestamp"].iloc[-1]
    meta_lines = [
        f"Location: {location}",
        f"Date range: {start_iso} to {end_iso}",
        f"Generated: {dt.datetime.now().strftime('%Y-%m-%d %H:%M')}"
    ]
    if meta:
        if "source" in meta:
            meta_lines.append(f"Source: {meta['source']}")
        if "lat" in meta and "lon" in meta:
            meta_lines.append(f"Coordinates: ({meta['lat']:.4f}, {meta['lon']:.4f})")
        if "points" in meta:
            meta_lines.append(f"Data points: {meta['points']}")
        if "note" in meta:
            meta_lines.append(f"Note: {meta['note']}")
    for line in meta_lines:
        elements.append(Paragraph(line, styles["Normal"]))
    elements.append(Spacer(1, 12))

    img = Image(io.BytesIO(chart_png))
    img.drawHeight = 160
    img.drawWidth = 500
    elements.append(img)
    elements.append(Spacer(1, 12))

    data = [["timestamp", "temperature_2m (°C)", "relative_humidity_2m (%)"]] + df.values.tolist()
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
    elements.append(table)

    doc.build(elements)
    buf.seek(0)
    return buf.read()
