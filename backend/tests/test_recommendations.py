from collections.abc import Generator
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_database_session
from app.db import Base
from app.enums import CampaignObjective, SocialPlatform
from app.main import app
from app.models import (
    Campaign,
    CampaignTargetCountry,
    CampaignTargetPlatform,
    CampaignTargetRegion,
    ContentCategory,
    Crop,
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


def add_campaign(
    session: Session,
    *,
    restrict_geography: bool = True,
) -> Campaign:
    corn = Crop(name="Recommendation Corn", slug="recommendation-corn")
    agtech = ContentCategory(
        name="Recommendation AgTech",
        slug="recommendation-agtech",
    )
    campaign = Campaign(
        name="Recommendation Demo Campaign",
        product="Demo Product",
        objective=CampaignObjective.PRODUCT_REVIEW,
        preferred_min_followers=10_000,
        preferred_max_followers=100_000,
        target_crops=[corn],
        target_content_categories=[agtech],
        target_platforms=[CampaignTargetPlatform(platform=SocialPlatform.YOUTUBE)],
    )
    if restrict_geography:
        campaign.target_countries = [CampaignTargetCountry(country_code="US")]
        campaign.target_regions = [
            CampaignTargetRegion(country_code="US", region="Iowa")
        ]
    session.add(campaign)
    session.commit()
    return campaign


def add_influencer(
    session: Session,
    campaign: Campaign,
    *,
    name: str,
    country: str = "US",
    region: str | None = "Iowa",
    strong_match: bool = False,
) -> Influencer:
    suffix = name.casefold().replace(" ", "-")
    platforms = [
        InfluencerPlatform(
            platform=SocialPlatform.YOUTUBE if strong_match else SocialPlatform.FACEBOOK,
            profile_url=f"https://example.com/{suffix}/primary",
            handle=f"{suffix}-primary",
            followers=50_000 if strong_match else 1_000,
            average_views=20_000 if strong_match else 200,
            engagement_rate=Decimal("5.00") if strong_match else Decimal("0.50"),
        )
    ]
    if strong_match:
        platforms.append(
            InfluencerPlatform(
                platform=SocialPlatform.INSTAGRAM,
                profile_url=f"https://example.com/{suffix}/secondary",
                handle=f"{suffix}-secondary",
                followers=999_999,
                average_views=500_000,
                engagement_rate=Decimal("9.00"),
            )
        )
    influencer = Influencer(
        name=name,
        country_code=country,
        region=region,
        language_code="en",
        crops=list(campaign.target_crops) if strong_match else [],
        content_categories=(
            list(campaign.target_content_categories) if strong_match else []
        ),
        platforms=platforms,
    )
    session.add(influencer)
    session.commit()
    return influencer


def recommendation_url(campaign: Campaign) -> str:
    return f"/api/campaigns/{campaign.id}/recommendations"


def test_campaign_not_found_returns_404(client: TestClient) -> None:
    response = client.get("/api/campaigns/999/recommendations")

    assert response.status_code == 404
    assert response.json() == {"detail": "Campaign 999 was not found"}


def test_recommendations_rank_eligible_and_exclude_ineligible_influencers(
    client: TestClient,
    database_session: Session,
) -> None:
    campaign = add_campaign(database_session)
    lower = add_influencer(
        database_session,
        campaign,
        name="Eligible Lower Score",
    )
    higher = add_influencer(
        database_session,
        campaign,
        name="Eligible Higher Score",
        strong_match=True,
    )
    add_influencer(
        database_session,
        campaign,
        name="Ineligible High Score",
        region="Texas",
        strong_match=True,
    )

    response = client.get(recommendation_url(campaign))

    assert response.status_code == 200
    body = response.json()
    assert [item["influencer_id"] for item in body] == [higher.id, lower.id]
    assert body[0]["total_score"] > body[1]["total_score"]
    assert [platform["platform"] for platform in body[0]["platforms"]] == [
        "youtube"
    ]
    assert "combined_followers" not in body[0]


def test_equal_scores_use_influencer_id_for_deterministic_tie_order(
    client: TestClient,
    database_session: Session,
) -> None:
    campaign = add_campaign(database_session)
    first = add_influencer(database_session, campaign, name="Tie First")
    second = add_influencer(database_session, campaign, name="Tie Second")

    response = client.get(recommendation_url(campaign))

    assert response.status_code == 200
    assert [item["influencer_id"] for item in response.json()] == [
        first.id,
        second.id,
    ]


def test_empty_recommendations_when_no_influencer_is_geographically_eligible(
    client: TestClient,
    database_session: Session,
) -> None:
    campaign = add_campaign(database_session)
    add_influencer(
        database_session,
        campaign,
        name="Texas Only",
        region="Texas",
    )

    response = client.get(recommendation_url(campaign))

    assert response.status_code == 200
    assert response.json() == []


def test_no_geographic_restriction_includes_all_influencers(
    client: TestClient,
    database_session: Session,
) -> None:
    campaign = add_campaign(database_session, restrict_geography=False)
    first = add_influencer(
        database_session,
        campaign,
        name="United States Candidate",
    )
    second = add_influencer(
        database_session,
        campaign,
        name="Canadian Candidate",
        country="CA",
        region="Ontario",
    )

    response = client.get(recommendation_url(campaign))

    assert response.status_code == 200
    assert {item["influencer_id"] for item in response.json()} == {
        first.id,
        second.id,
    }


def test_recommendation_breakdown_matches_existing_match_score_endpoint(
    client: TestClient,
    database_session: Session,
) -> None:
    campaign = add_campaign(database_session)
    influencer = add_influencer(
        database_session,
        campaign,
        name="Breakdown Candidate",
        strong_match=True,
    )

    recommendation = client.get(recommendation_url(campaign)).json()[0]
    match_score = client.get(
        f"/api/campaigns/{campaign.id}/influencers/{influencer.id}/match-score"
    ).json()

    assert recommendation["total_score"] == match_score["total_score"]
    assert recommendation["scoring_version"] == match_score["scoring_version"]
    assert recommendation["breakdown"] == match_score["breakdown"]
    assert recommendation["match_reasons"]
