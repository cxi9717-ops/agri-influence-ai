from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.enums import SocialPlatform
from app.schemas.match_score import MatchScoreBreakdown


class RecommendationPlatform(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    platform: SocialPlatform
    profile_url: str
    handle: str
    followers: int | None
    average_views: int | None
    engagement_rate: Decimal | None
    updated_at: datetime


class CampaignRecommendationResponse(BaseModel):
    influencer_id: int
    name: str
    country: str
    region: str | None
    platforms: list[RecommendationPlatform]
    total_score: float
    scoring_version: Literal["v1"]
    breakdown: MatchScoreBreakdown
    match_reasons: list[str]
