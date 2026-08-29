from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import distinct, func, select
from sqlalchemy.orm import Session

from app.enums import (
    CampaignStatus,
    CollaborationStatus,
    InfluencerWorkflowStatus,
    SocialPlatform,
)
from app.models import Campaign, Collaboration, Influencer, InfluencerPlatform
from app.schemas.analytics import (
    AnalyticsBucket,
    AnalyticsOverviewResponse,
    AnalyticsSummary,
    CampaignRecommendationAverage,
    RecommendationAnalyticsResponse,
    ScoreSemantics,
    TopRecommendation,
)
from app.services.match_scores import SCORING_VERSION
from app.services.recommendations import get_campaign_recommendations

TWO_PLACES = Decimal("0.01")

# Every pipeline state except a terminal outcome represents active work.
ACTIVE_COLLABORATION_STATUSES = (
    CollaborationStatus.SHORTLISTED,
    CollaborationStatus.CONTACTED,
    CollaborationStatus.NEGOTIATING,
    CollaborationStatus.PRODUCT_SENT,
    CollaborationStatus.CONTENT_CREATING,
    CollaborationStatus.PUBLISHED,
)


def _label(value: str) -> str:
    return value.replace("_", " ").title()


def _count(session: Session, model: type, *conditions: object) -> int:
    statement = select(func.count()).select_from(model)
    if conditions:
        statement = statement.where(*conditions)
    return session.scalar(statement) or 0


def _enum_buckets(
    session: Session,
    column: object,
    enum_class: type,
) -> list[AnalyticsBucket]:
    rows = session.execute(select(column, func.count()).group_by(column)).all()
    counts = {
        value.value if hasattr(value, "value") else str(value): count
        for value, count in rows
    }
    return [
        AnalyticsBucket(key=value.value, label=_label(value.value), count=counts.get(value.value, 0))
        for value in enum_class
    ]


def get_overview(session: Session) -> AnalyticsOverviewResponse:
    platform_rows = session.execute(
        select(InfluencerPlatform.platform, func.count(distinct(InfluencerPlatform.influencer_id)))
        .group_by(InfluencerPlatform.platform)
    ).all()
    platform_counts = {
        platform.value if hasattr(platform, "value") else str(platform): count
        for platform, count in platform_rows
    }
    return AnalyticsOverviewResponse(
        summary=AnalyticsSummary(
            total_influencers=_count(session, Influencer),
            total_campaigns=_count(session, Campaign),
            active_campaigns=_count(session, Campaign, Campaign.status == CampaignStatus.ACTIVE),
            total_collaborations=_count(session, Collaboration),
            active_collaborations=_count(
                session,
                Collaboration,
                Collaboration.status.in_(ACTIVE_COLLABORATION_STATUSES),
            ),
            completed_collaborations=_count(
                session,
                Collaboration,
                Collaboration.status == CollaborationStatus.COMPLETED,
            ),
        ),
        influencers_by_platform=[
            AnalyticsBucket(
                key=platform.value,
                label=_label(platform.value),
                count=platform_counts.get(platform.value, 0),
            )
            for platform in SocialPlatform
        ],
        influencers_by_workflow_status=_enum_buckets(
            session,
            Influencer.workflow_status,
            InfluencerWorkflowStatus,
        ),
        campaigns_by_status=_enum_buckets(session, Campaign.status, CampaignStatus),
        collaborations_by_status=_enum_buckets(
            session,
            Collaboration.status,
            CollaborationStatus,
        ),
        platform_counting_note=(
            "Each bucket counts distinct influencers on that platform; one influencer may appear in multiple buckets."
        ),
        active_collaboration_statuses=[status.value for status in ACTIVE_COLLABORATION_STATUSES],
    )


def _average(scores: list[float]) -> float | None:
    if not scores:
        return None
    value = sum((Decimal(str(score)) for score in scores), Decimal(0)) / Decimal(len(scores))
    return float(value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP))


def get_recommendation_analytics(
    session: Session,
    limit: int,
) -> RecommendationAnalyticsResponse:
    active_campaigns = session.execute(
        select(Campaign.id, Campaign.name)
        .where(Campaign.status == CampaignStatus.ACTIVE)
        .order_by(Campaign.id)
    ).all()
    all_results: list[TopRecommendation] = []
    campaign_averages: list[CampaignRecommendationAverage] = []

    for campaign_id, campaign_name in active_campaigns:
        recommendations = get_campaign_recommendations(session, campaign_id)
        scores = [item.total_score for item in recommendations]
        average = _average(scores)
        if average is not None:
            campaign_averages.append(
                CampaignRecommendationAverage(
                    campaign_id=campaign_id,
                    campaign_name=campaign_name,
                    eligible_influencer_count=len(recommendations),
                    average_match_score=average,
                )
            )
        all_results.extend(
            TopRecommendation(
                campaign_id=campaign_id,
                campaign_name=campaign_name,
                influencer_id=item.influencer_id,
                influencer_name=item.name,
                country=item.country,
                region=item.region,
                total_score=item.total_score,
                scoring_version=item.scoring_version,
            )
            for item in recommendations
        )

    all_results.sort(key=lambda item: (-item.total_score, item.campaign_id, item.influencer_id))
    campaign_averages.sort(key=lambda item: (-item.average_match_score, item.campaign_id))
    scores = [item.total_score for item in all_results]
    return RecommendationAnalyticsResponse(
        campaign_scope="active",
        scoring_version=SCORING_VERSION,
        eligible_recommendation_count=len(all_results),
        average_match_score=_average(scores),
        top_recommendations=all_results[:limit],
        top_campaigns=campaign_averages[:limit],
        score_semantics=ScoreSemantics(
            current_match_score=(
                "Calculated dynamically from current Campaign and Influencer data."
            ),
            historical_selection_score=(
                "Collaboration match_score_at_selection is a stored historical snapshot and is excluded from current analytics."
            ),
        ),
    )
