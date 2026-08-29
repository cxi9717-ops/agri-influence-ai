from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.campaigns import router as campaigns_router
from app.api.routes.influencers import router as influencers_router
from app.api.routes.lookups import router as lookups_router
from app.api.routes.collaborations import router as collaborations_router
from app.api.routes.analytics import router as analytics_router

app = FastAPI(
    title="AgriInfluence AI API",
    description="API for the AgriInfluence AI platform.",
    version="0.1.0",
)

app.include_router(health_router, prefix="/api")
app.include_router(campaigns_router, prefix="/api")
app.include_router(influencers_router, prefix="/api")
app.include_router(lookups_router, prefix="/api")
app.include_router(collaborations_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")
