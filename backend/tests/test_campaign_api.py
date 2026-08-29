from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_database_session
from app.db import Base
from app.main import app
from app.enums import CampaignObjective, SocialPlatform
from app.models import (
    Campaign,
    CampaignTargetCountry,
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


def campaign_payload(crop_id: int, category_id: int) -> dict[str, object]:
    return {
        "name": "Precision Planting Launch",
        "product": "Demo SeedSense Monitor",
        "description": "Fictional product launch campaign.",
        "objective": "product_launch",
        "target_countries": ["us", "ca"],
        "target_regions": [
            {"country_code": "us", "region": "Iowa"},
            {"country_code": "ca", "region": "Ontario"},
        ],
        "target_crop_ids": [crop_id],
        "target_platforms": ["youtube", "instagram"],
        "target_content_category_ids": [category_id],
        "preferred_min_followers": 10_000,
        "preferred_max_followers": 100_000,
        "start_date": "2026-09-01",
        "end_date": "2026-11-30",
        "budget_amount": "25000.00",
        "budget_currency": "usd",
        "status": "planning",
    }


def add_lookups(session: Session, active: bool = True) -> tuple[Crop, ContentCategory]:
    crop = Crop(name=f"Corn {active}", slug=f"corn-{active}", is_active=active)
    category = ContentCategory(
        name=f"Precision Agriculture {active}",
        slug=f"precision-agriculture-{active}",
        is_active=active,
    )
    session.add_all([crop, category])
    session.commit()
    return crop, category


def test_create_rejects_unknown_field(
    client: TestClient,
    database_session: Session,
) -> None:
    crop_record, category_record = add_lookups(database_session)
    payload = campaign_payload(crop_record.id, category_record.id)
    payload["budet_currency"] = "USD"

    response = client.post("/api/campaigns", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "extra_forbidden"


def test_match_score_endpoint_returns_dynamic_breakdown(
    client: TestClient,
    database_session: Session,
) -> None:
    crop_record, category_record = add_lookups(database_session)
    campaign_response = client.post(
        "/api/campaigns",
        json=campaign_payload(crop_record.id, category_record.id),
    )
    influencer = Influencer(
        name="Demo Match Candidate",
        country_code="US",
        region="Iowa",
        language_code="en",
        crops=[crop_record],
        content_categories=[category_record],
        platforms=[
            InfluencerPlatform(
                platform=SocialPlatform.YOUTUBE,
                profile_url="https://youtube.com/@demo-match-candidate",
                handle="demo-match-candidate",
                followers=50_000,
                engagement_rate="5.00",
            )
        ],
    )
    database_session.add(influencer)
    database_session.commit()

    response = client.get(
        f"/api/campaigns/{campaign_response.json()['id']}"
        f"/influencers/{influencer.id}/match-score"
    )

    assert response.status_code == 200
    body = response.json()
    assert body["eligible"] is True
    assert body["scoring_version"] == "v1"
    assert body["total_score"] == 89.5
    assert body["breakdown"]["crop"]["score"] == 10.0
    assert body["breakdown"]["engagement"]["score"] == 20.0


def test_match_score_endpoint_returns_not_found(client: TestClient) -> None:
    response = client.get("/api/campaigns/999/influencers/999/match-score")

    assert response.status_code == 404
    assert response.json() == {"detail": "Campaign 999 was not found"}


def test_create_campaign_with_all_targets(
    client: TestClient,
    database_session: Session,
) -> None:
    crop, category = add_lookups(database_session)

    response = client.post(
        "/api/campaigns",
        json=campaign_payload(crop.id, category.id),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["budget_currency"] == "USD"
    assert body["status"] == "planning"
    assert {target["country_code"] for target in body["target_countries"]} == {
        "US",
        "CA",
    }
    assert {target["platform"] for target in body["target_platforms"]} == {
        "youtube",
        "instagram",
    }
    assert body["target_crops"][0]["id"] == crop.id


def test_list_get_update_and_delete_campaign(
    client: TestClient,
    database_session: Session,
) -> None:
    crop, category = add_lookups(database_session)
    created = client.post(
        "/api/campaigns",
        json=campaign_payload(crop.id, category.id),
    ).json()

    assert [item["id"] for item in client.get("/api/campaigns").json()] == [
        created["id"]
    ]
    assert client.get(f"/api/campaigns/{created['id']}").status_code == 200

    update_response = client.put(
        f"/api/campaigns/{created['id']}",
        json={"status": "active", "preferred_max_followers": 150_000},
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "active"
    assert update_response.json()["target_crops"][0]["id"] == crop.id

    delete_response = client.delete(f"/api/campaigns/{created['id']}")
    assert delete_response.status_code == 204
    assert database_session.scalar(select(CampaignTargetCountry)) is None
    assert client.get(f"/api/campaigns/{created['id']}").status_code == 404


@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_missing_campaign_returns_not_found(
    client: TestClient,
    method: str,
) -> None:
    request = getattr(client, method)
    kwargs = {"json": {"status": "active"}} if method == "put" else {}
    assert request("/api/campaigns/999999", **kwargs).status_code == 404


@pytest.mark.parametrize(
    "changes",
    [
        {"preferred_min_followers": 100, "preferred_max_followers": 10},
        {"start_date": "2026-12-01", "end_date": "2026-11-01"},
        {"budget_currency": None},
        {
            "target_countries": ["US"],
            "target_regions": [{"country_code": "CA", "region": "Ontario"}],
        },
    ],
)
def test_create_rejects_invalid_campaign_ranges_and_targets(
    client: TestClient,
    database_session: Session,
    changes: dict[str, object],
) -> None:
    crop, category = add_lookups(database_session)
    payload = campaign_payload(crop.id, category.id)
    payload.update(changes)

    assert client.post("/api/campaigns", json=payload).status_code == 422


def test_create_rejects_inactive_lookup_targets(
    client: TestClient,
    database_session: Session,
) -> None:
    crop, category = add_lookups(database_session, active=False)

    response = client.post(
        "/api/campaigns",
        json=campaign_payload(crop.id, category.id),
    )

    assert response.status_code == 422
    assert "Inactive IDs" in response.json()["detail"]


def test_update_validates_against_preserved_values(
    client: TestClient,
    database_session: Session,
) -> None:
    crop, category = add_lookups(database_session)
    created = client.post(
        "/api/campaigns",
        json=campaign_payload(crop.id, category.id),
    ).json()

    follower_response = client.put(
        f"/api/campaigns/{created['id']}",
        json={"preferred_min_followers": 200_000},
    )
    country_response = client.put(
        f"/api/campaigns/{created['id']}",
        json={"target_countries": ["US"]},
    )

    assert follower_response.status_code == 422
    assert country_response.status_code == 422


def test_update_rejects_inactive_lookup_target(
    client: TestClient,
    database_session: Session,
) -> None:
    crop, category = add_lookups(database_session)
    inactive_crop = Crop(name="Retired Crop", slug="retired-crop", is_active=False)
    database_session.add(inactive_crop)
    database_session.commit()
    created = client.post(
        "/api/campaigns",
        json=campaign_payload(crop.id, category.id),
    ).json()

    response = client.put(
        f"/api/campaigns/{created['id']}",
        json={"target_crop_ids": [inactive_crop.id]},
    )

    assert response.status_code == 422
    assert "Inactive IDs" in response.json()["detail"]
    stored = client.get(f"/api/campaigns/{created['id']}").json()
    assert stored["target_crops"][0]["id"] == crop.id


def test_failed_multi_target_update_keeps_all_previous_targets(
    client: TestClient,
    database_session: Session,
) -> None:
    crop, category = add_lookups(database_session)
    inactive_crop = Crop(name="Inactive Crop", slug="inactive-crop", is_active=False)
    database_session.add(inactive_crop)
    database_session.commit()
    created = client.post(
        "/api/campaigns",
        json=campaign_payload(crop.id, category.id),
    ).json()

    response = client.put(
        f"/api/campaigns/{created['id']}",
        json={
            "target_countries": ["US"],
            "target_regions": [{"country_code": "US", "region": "Iowa"}],
            "target_platforms": ["tiktok"],
            "target_crop_ids": [inactive_crop.id],
            "target_content_category_ids": [],
        },
    )

    assert response.status_code == 422
    stored = client.get(f"/api/campaigns/{created['id']}").json()
    assert {target["country_code"] for target in stored["target_countries"]} == {
        "US",
        "CA",
    }
    assert {target["region"] for target in stored["target_regions"]} == {
        "Iowa",
        "Ontario",
    }
    assert {target["platform"] for target in stored["target_platforms"]} == {
        "youtube",
        "instagram",
    }
    assert [target["id"] for target in stored["target_crops"]] == [crop.id]
    assert [target["id"] for target in stored["target_content_categories"]] == [
        category.id
    ]


def test_target_relationship_responses_have_deterministic_order(
    client: TestClient,
    database_session: Session,
) -> None:
    first_crop, first_category = add_lookups(database_session)
    second_crop = Crop(name="Alfalfa", slug="alfalfa", is_active=True)
    second_category = ContentCategory(
        name="AgTech", slug="agtech", is_active=True
    )
    database_session.add_all([second_crop, second_category])
    database_session.commit()
    payload = campaign_payload(first_crop.id, first_category.id)
    payload.update(
        {
            "target_countries": ["US", "CA"],
            "target_regions": [
                {"country_code": "US", "region": "Iowa"},
                {"country_code": "CA", "region": "Ontario"},
            ],
            "target_platforms": ["tiktok", "facebook", "youtube"],
            "target_crop_ids": [first_crop.id, second_crop.id],
            "target_content_category_ids": [first_category.id, second_category.id],
        }
    )

    body = client.post("/api/campaigns", json=payload).json()

    assert [item["country_code"] for item in body["target_countries"]] == ["CA", "US"]
    assert [(item["country_code"], item["region"]) for item in body["target_regions"]] == [
        ("CA", "Ontario"),
        ("US", "Iowa"),
    ]
    assert [item["platform"] for item in body["target_platforms"]] == [
        "facebook",
        "tiktok",
        "youtube",
    ]
    assert [item["name"] for item in body["target_crops"]] == ["Alfalfa", "Corn True"]
    assert [item["name"] for item in body["target_content_categories"]] == [
        "AgTech",
        "Precision Agriculture True",
    ]


def test_database_rejects_invalid_follower_range(
    database_session: Session,
) -> None:
    database_session.add(
        Campaign(
            name="Invalid Range Campaign",
            product="Demo Product",
            objective=CampaignObjective.BRAND_AWARENESS,
            preferred_min_followers=1000,
            preferred_max_followers=100,
        )
    )

    with pytest.raises(IntegrityError):
        database_session.commit()

    database_session.rollback()
