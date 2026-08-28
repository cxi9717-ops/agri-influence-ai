from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Campaign, Influencer
from app.schemas import (
    CampaignRecommendationResponse,
    MatchScoreBreakdown,
    RecommendationPlatform,
)
from app.services.match_scores import calculate_match_score


class CampaignNotFoundError(Exception):
    pass


CAMPAIGN_LOAD_OPTIONS = (
    selectinload(Campaign.target_countries),
    selectinload(Campaign.target_regions),
    selectinload(Campaign.target_crops),
    selectinload(Campaign.target_platforms),
    selectinload(Campaign.target_content_categories),
)

INFLUENCER_LOAD_OPTIONS = (
    selectinload(Influencer.platforms),
    selectinload(Influencer.farm_types),
    selectinload(Influencer.crops),
    selectinload(Influencer.tractor_brands),
    selectinload(Influencer.content_categories),
)


def _relevant_platforms(
    campaign: Campaign,
    influencer: Influencer,
) -> list[RecommendationPlatform]:
    target_platforms = {target.platform for target in campaign.target_platforms}
    accounts = [
        account
        for account in influencer.platforms
        if not target_platforms or account.platform in target_platforms
    ]
    accounts.sort(key=lambda account: (account.platform.value, account.id))
    return [RecommendationPlatform.model_validate(account) for account in accounts]


def _match_reasons(
    score_breakdown: MatchScoreBreakdown,
    eligibility_reasons: list[str],
) -> list[str]:
    dimensions = (
        score_breakdown.crop,
        score_breakdown.content_category,
        score_breakdown.platform,
        score_breakdown.follower_range,
        score_breakdown.engagement,
        score_breakdown.profile_completeness,
    )
    return eligibility_reasons + [
        reason for dimension in dimensions for reason in dimension.reasons
    ]


def get_campaign_recommendations(
    session: Session,
    campaign_id: int,
) -> list[CampaignRecommendationResponse]:
    campaign = session.scalar(
        select(Campaign)
        .where(Campaign.id == campaign_id)
        .options(*CAMPAIGN_LOAD_OPTIONS)
    )
    if campaign is None:
        raise CampaignNotFoundError(f"Campaign {campaign_id} was not found")

    influencers = session.scalars(
        select(Influencer).options(*INFLUENCER_LOAD_OPTIONS).order_by(Influencer.id)
    ).all()
    recommendations: list[CampaignRecommendationResponse] = []
    for influencer in influencers:
        match_score = calculate_match_score(campaign, influencer)
        if not match_score.eligible:
            continue
        if match_score.total_score is None or match_score.breakdown is None:
            raise RuntimeError("Eligible Match Score result is missing its numeric breakdown")
        recommendations.append(
            CampaignRecommendationResponse(
                influencer_id=influencer.id,
                name=influencer.name,
                country=influencer.country_code,
                region=influencer.region,
                platforms=_relevant_platforms(campaign, influencer),
                total_score=match_score.total_score,
                scoring_version=match_score.scoring_version,
                breakdown=match_score.breakdown,
                match_reasons=_match_reasons(
                    match_score.breakdown,
                    match_score.eligibility_reasons,
                ),
            )
        )

    return sorted(
        recommendations,
        key=lambda recommendation: (
            -recommendation.total_score,
            recommendation.influencer_id,
        ),
    )
