from fastapi import FastAPI

from app.api.routes.health import router as health_router

app = FastAPI(
    title="AgriInfluence AI API",
    description="API for the AgriInfluence AI platform.",
    version="0.1.0",
)

app.include_router(health_router, prefix="/api")

