from typing import Literal

from pydantic import BaseModel, Field


class AnalyticsBucket(BaseModel):
    key: str
    label: str
    count: int = Field(ge=0)


class AnalyticsSummary(BaseModel):
    total_influencers: int = Field(ge=0)
    total_campaigns: int = Field(ge=0)
    active_campaigns: int = Field(ge=0)
    total_collaborations: int = Field(ge=0)
    active_collaborations: int = Field(ge=0)
    completed_collaborations: int = Field(ge=0)


class AnalyticsOverviewResponse(BaseModel):
    summary: AnalyticsSummary
    influencers_by_platform: list[AnalyticsBucket]
    influencers_by_workflow_status: list[AnalyticsBucket]
    campaigns_by_status: list[AnalyticsBucket]
    collaborations_by_status: list[AnalyticsBucket]
    platform_counting_note: str
    active_collaboration_statuses: list[str]


class TopRecommendation(BaseModel):
    campaign_id: int
    campaign_name: str
    influencer_id: int
    influencer_name: str
    country: str
    region: str | None
    total_score: float
    scoring_version: Literal["v1"]


class CampaignRecommendationAverage(BaseModel):
    campaign_id: int
    campaign_name: str
    eligible_influencer_count: int = Field(ge=0)
    average_match_score: float


class ScoreSemantics(BaseModel):
    current_match_score: str
    historical_selection_score: str


class RecommendationAnalyticsResponse(BaseModel):
    campaign_scope: Literal["active"]
    scoring_version: Literal["v1"]
    eligible_recommendation_count: int = Field(ge=0)
    average_match_score: float | None
    top_recommendations: list[TopRecommendation]
    top_campaigns: list[CampaignRecommendationAverage]
    score_semantics: ScoreSemantics
