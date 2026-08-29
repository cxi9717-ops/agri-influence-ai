from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_database_session
from app.schemas.analytics import AnalyticsOverviewResponse, RecommendationAnalyticsResponse
from app.services.analytics import get_overview, get_recommendation_analytics

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview", response_model=AnalyticsOverviewResponse)
def analytics_overview(
    session: Session = Depends(get_database_session),
) -> AnalyticsOverviewResponse:
    return get_overview(session)


@router.get("/recommendations", response_model=RecommendationAnalyticsResponse)
def recommendation_analytics(
    limit: int = Query(default=5, ge=1, le=25),
    session: Session = Depends(get_database_session),
) -> RecommendationAnalyticsResponse:
    return get_recommendation_analytics(session, limit)
