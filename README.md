# Weather Report Service

A FastAPI-based web service to fetch, store, and export weather data for any location using the Open-Meteo API. The service supports exporting weather data as Excel and PDF reports, and stores historical data in an SQLite database.

---

## Features
- Fetches past 48 hours of temperature and humidity data for any latitude/longitude
- Stores weather data in a local SQLite database
- Export weather data as Excel (.xlsx) or PDF (with chart)
- RESTful API built with FastAPI
- Docker support for easy deployment

---

## Requirements
- Python 3.11+
- Docker

---

## Setup (Local)

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd weather-service
   ```
2. **Create a virtual environment and activate it:**
   ```bash
   python -m venv venv
   source venv/bin/activate  (On Windows)
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the app:**
   ```bash
   uvicorn app:app --reload
   ```
5. **Access the API docs:**
   - Open [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Setup (Docker)

1. **Build the Docker image:**
   ```bash
   docker build -t weather-service .
   ```
2. **Run the container:**
   ```bash
   docker run -d -p 8000:8000 -v $(pwd)/weather.db:/app/weather.db weather-service
   ```
3. **Access the API docs:**
   - Open [http://localhost:8000/docs](http://localhost:8000/docs)

---

## API Endpoints

### `GET /`
- Welcome message and API usage info.

### `GET /weather-report?lat={lat}&lon={lon}`
- Fetches and stores the past 48 hours of weather data for the given latitude and longitude.
- Returns a summary of points processed.

### `GET /export/excel?lat={lat}&lon={lon}`
- Downloads the last 48 hours of weather data as an Excel file.

### `GET /export/pdf?lat={lat}&lon={lon}`
- Downloads the last 48 hours of weather data as a PDF report (with chart).

---

## Project Structure

```
weather-service/
├── api/
│   └── endpoints.py         # API route definitions
├── app.py                  # FastAPI app entry point
├── db.py                   # Database setup (SQLite, SQLAlchemy)
├── models.py               # Database models
├── services/
│   ├── weather.py          # Weather data fetching/storage logic
│   └── export.py           # Export to Excel/PDF, chart generation
├── utils.py                # Helper functions (charts, PDF, HTML)
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker build instructions
└── README.md               # Project documentation
```

---

## License

This project is provided for educational and demonstration purposes.
