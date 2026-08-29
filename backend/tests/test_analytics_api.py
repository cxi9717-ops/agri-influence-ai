from collections.abc import Generator
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_database_session
from app.db import Base
from app.enums import (
    CampaignObjective,
    CampaignStatus,
    CollaborationStatus,
    CollaborationType,
    InfluencerWorkflowStatus,
    SocialPlatform,
)
from app.main import app
from app.models import (
    Campaign,
    CampaignTargetCountry,
    Collaboration,
    Influencer,
    InfluencerPlatform,
)


@pytest.fixture
def database_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(database_session: Session) -> Generator[TestClient, None, None]:
    def override_database_session() -> Generator[Session, None, None]:
        yield database_session

    app.dependency_overrides[get_database_session] = override_database_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def influencer(
    name: str,
    status: InfluencerWorkflowStatus,
    country: str = "US",
) -> Influencer:
    return Influencer(
        name=name,
        country_code=country,
        language_code="en",
        workflow_status=status,
    )


def campaign(name: str, status: CampaignStatus) -> Campaign:
    return Campaign(
        name=name,
        product=f"{name} Product",
        objective=CampaignObjective.BRAND_AWARENESS,
        status=status,
    )


def collaboration(
    campaign_record: Campaign,
    influencer_record: Influencer,
    status: CollaborationStatus,
    snapshot: str | None = None,
) -> Collaboration:
    return Collaboration(
        campaign=campaign_record,
        influencer=influencer_record,
        collaboration_type=CollaborationType.PRODUCT_REVIEW,
        status=status,
        match_score_at_selection=Decimal(snapshot) if snapshot else None,
        match_score_version_at_selection="v1" if snapshot else None,
    )


def buckets(payload: list[dict[str, object]]) -> dict[str, int]:
    return {str(item["key"]): int(item["count"]) for item in payload}


def test_empty_analytics_are_safe_and_include_zero_buckets(client: TestClient) -> None:
    overview = client.get("/api/analytics/overview")
    recommendations = client.get("/api/analytics/recommendations")

    assert overview.status_code == 200
    body = overview.json()
    assert set(body["summary"].values()) == {0}
    assert all(item["count"] == 0 for item in body["influencers_by_platform"])
    assert all(item["count"] == 0 for item in body["campaigns_by_status"])
    assert recommendations.status_code == 200
    assert recommendations.json()["average_match_score"] is None
    assert recommendations.json()["eligible_recommendation_count"] == 0
    assert recommendations.json()["top_recommendations"] == []
    assert recommendations.json()["top_campaigns"] == []


def test_overview_aggregates_counts_and_distinct_platform_influencers(
    client: TestClient,
    database_session: Session,
) -> None:
    first = influencer("First Demo", InfluencerWorkflowStatus.CONTACTED)
    second = influencer("Second Demo", InfluencerWorkflowStatus.COMPLETED)
    first.platforms = [
        InfluencerPlatform(platform=SocialPlatform.YOUTUBE, profile_url="https://example.com/yt/1", handle="yt-one"),
        InfluencerPlatform(platform=SocialPlatform.YOUTUBE, profile_url="https://example.com/yt/2", handle="yt-two"),
        InfluencerPlatform(platform=SocialPlatform.INSTAGRAM, profile_url="https://example.com/ig/1", handle="ig-one"),
    ]
    second.platforms = [
        InfluencerPlatform(platform=SocialPlatform.YOUTUBE, profile_url="https://example.com/yt/3", handle="yt-three")
    ]
    active = campaign("Active Demo", CampaignStatus.ACTIVE)
    planning = campaign("Planning Demo", CampaignStatus.PLANNING)
    records = [
        collaboration(active, first, CollaborationStatus.SHORTLISTED),
        collaboration(active, second, CollaborationStatus.COMPLETED),
        collaboration(planning, first, CollaborationStatus.REJECTED),
    ]
    database_session.add_all([first, second, active, planning, *records])
    database_session.commit()

    response = client.get("/api/analytics/overview")
    assert response.status_code == 200
    body = response.json()
    assert body["summary"] == {
        "total_influencers": 2,
        "total_campaigns": 2,
        "active_campaigns": 1,
        "total_collaborations": 3,
        "active_collaborations": 1,
        "completed_collaborations": 1,
    }
    assert buckets(body["influencers_by_platform"])["youtube"] == 2
    assert buckets(body["influencers_by_platform"])["instagram"] == 1
    assert buckets(body["influencers_by_workflow_status"])["contacted"] == 1
    assert buckets(body["campaigns_by_status"])["active"] == 1
    assert buckets(body["collaborations_by_status"])["rejected"] == 1
    assert "multiple buckets" in body["platform_counting_note"]
    assert body["active_collaboration_statuses"] == [
        "shortlisted",
        "contacted",
        "negotiating",
        "product_sent",
        "content_creating",
        "published",
    ]


def test_recommendation_analytics_use_current_scores_and_active_campaigns_only(
    client: TestClient,
    database_session: Session,
) -> None:
    eligible = influencer("Eligible Demo", InfluencerWorkflowStatus.NEW, "US")
    strong = influencer("Strong Eligible Demo", InfluencerWorkflowStatus.NEW, "US")
    strong.platforms = [
        InfluencerPlatform(
            platform=SocialPlatform.YOUTUBE,
            profile_url="https://example.com/analytics/strong",
            handle="analytics-strong",
            engagement_rate=Decimal("5.00"),
        )
    ]
    ineligible = influencer("Ineligible Demo", InfluencerWorkflowStatus.NEW, "CA")
    active = campaign("Active Scoring Demo", CampaignStatus.ACTIVE)
    active.target_countries = [CampaignTargetCountry(country_code="US")]
    second_active = campaign("Canadian Active Demo", CampaignStatus.ACTIVE)
    second_active.target_countries = [CampaignTargetCountry(country_code="CA")]
    planning = campaign("Planning Scoring Demo", CampaignStatus.PLANNING)
    historical = collaboration(
        active,
        eligible,
        CollaborationStatus.CONTACTED,
        snapshot="1.00",
    )
    database_session.add_all(
        [eligible, strong, ineligible, active, second_active, planning, historical]
    )
    database_session.commit()

    response = client.get("/api/analytics/recommendations")
    assert response.status_code == 200
    body = response.json()
    assert body["campaign_scope"] == "active"
    assert body["eligible_recommendation_count"] == 3
    assert body["average_match_score"] == 81.67
    assert body["top_recommendations"][0]["influencer_id"] == strong.id
    assert body["top_recommendations"][0]["total_score"] == 95.0
    assert body["top_campaigns"][0]["campaign_id"] == active.id
    assert body["top_campaigns"][0]["eligible_influencer_count"] == 2
    assert body["top_campaigns"][0]["average_match_score"] == 85.0
    assert body["top_campaigns"][1]["campaign_id"] == second_active.id
    assert body["top_campaigns"][1]["average_match_score"] == 75.0
    assert "historical snapshot" in body["score_semantics"]["historical_selection_score"]
    assert body["average_match_score"] != float(historical.match_score_at_selection)


def test_recommendation_limit_is_applied_and_validated(
    client: TestClient,
    database_session: Session,
) -> None:
    active = campaign("Limit Demo", CampaignStatus.ACTIVE)
    database_session.add_all(
        [active, influencer("A Demo", InfluencerWorkflowStatus.NEW), influencer("B Demo", InfluencerWorkflowStatus.NEW)]
    )
    database_session.commit()

    assert len(client.get("/api/analytics/recommendations?limit=1").json()["top_recommendations"]) == 1
    assert client.get("/api/analytics/recommendations?limit=0").status_code == 422
