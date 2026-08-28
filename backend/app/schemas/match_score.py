from typing import Literal

from pydantic import BaseModel, Field


class ScoreDimension(BaseModel):
    score: float = Field(ge=0)
    maximum_score: float = Field(gt=0)
    reasons: list[str]


class MatchScoreBreakdown(BaseModel):
    crop: ScoreDimension
    content_category: ScoreDimension
    platform: ScoreDimension
    follower_range: ScoreDimension
    engagement: ScoreDimension
    profile_completeness: ScoreDimension


class MatchScoreResponse(BaseModel):
    campaign_id: int
    influencer_id: int
    eligible: bool
    eligibility_reasons: list[str]
    total_score: float | None
    scoring_version: Literal["v1"] = "v1"
    breakdown: MatchScoreBreakdown | None
