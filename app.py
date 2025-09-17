from fastapi import FastAPI
from api.endpoints import router

app = FastAPI(title="Weather Report Service", version="1.0.0")

app.include_router(router)
