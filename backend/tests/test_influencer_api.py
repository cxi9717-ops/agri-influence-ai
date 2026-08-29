from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_database_session
from app.db import Base
from app.main import app
from app.models import ContentCategory, Crop, InfluencerPlatform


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


def influencer_payload(email: str = "farmer@example.com") -> dict[str, object]:
    return {
        "name": "Prairie Farmer",
        "email": email,
        "country_code": "CA",
        "region": "Alberta",
        "language_code": "en",
        "farm_size": "2500.00",
        "farm_size_unit": "acres",
        "platforms": [
            {
                "platform": "youtube",
                "profile_url": "https://youtube.com/@prairiefarmer",
                "handle": "prairiefarmer",
                "followers": 50_000,
                "average_views": 12_000,
                "engagement_rate": "4.25",
            },
            {
                "platform": "instagram",
                "profile_url": "https://instagram.com/prairiefarmer",
                "handle": "prairiefarmer",
                "followers": 20_000,
            },
        ],
    }


def test_create_rejects_unknown_field(client: TestClient) -> None:
    payload = influencer_payload()
    payload["workfow_status"] = "new"

    response = client.post("/api/influencers", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "extra_forbidden"


def test_create_influencer_with_platform_accounts(client: TestClient) -> None:
    response = client.post("/api/influencers", json=influencer_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["email"] == "farmer@example.com"
    assert len(body["platforms"]) == 2
    assert {platform["platform"] for platform in body["platforms"]} == {
        "youtube",
        "instagram",
    }


def test_list_and_get_influencers(client: TestClient) -> None:
    created = client.post("/api/influencers", json=influencer_payload()).json()

    list_response = client.get("/api/influencers")
    get_response = client.get(f"/api/influencers/{created['id']}")

    assert list_response.status_code == 200
    assert [item["id"] for item in list_response.json()] == [created["id"]]
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Prairie Farmer"


def test_list_filters_combine_across_influencer_and_lookup_fields(
    client: TestClient,
    database_session: Session,
) -> None:
    corn = Crop(name="Corn", slug="corn", is_active=True)
    precision_ag = ContentCategory(
        name="Precision Agriculture",
        slug="precision-agriculture",
        is_active=True,
    )
    database_session.add_all([corn, precision_ag])
    database_session.commit()

    matching_payload = influencer_payload("matching@example.com")
    matching_payload.update(
        {
            "name": "Iowa Precision Farmer",
            "country_code": "US",
            "region": "Iowa",
            "workflow_status": "shortlisted",
            "crop_ids": [corn.id],
            "content_category_ids": [precision_ag.id],
        }
    )
    other_payload = influencer_payload("other@example.com")
    other_payload.update({"name": "Alberta Wheat Grower", "platforms": []})

    matching = client.post("/api/influencers", json=matching_payload).json()
    assert client.post("/api/influencers", json=other_payload).status_code == 201

    response = client.get(
        "/api/influencers",
        params={
            "search": "precision",
            "platform": "youtube",
            "country": "us",
            "region": "iowa",
            "crop": "corn",
            "category": "precision-agriculture",
            "min_followers": 40_000,
            "max_followers": 60_000,
            "status": "shortlisted",
        },
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [matching["id"]]


def test_list_filters_search_platform_handle_and_require_same_account_range(
    client: TestClient,
) -> None:
    payload = influencer_payload("handles@example.com")
    payload["platforms"] = [
        {
            "platform": "youtube",
            "profile_url": "https://youtube.com/@smallchannel",
            "handle": "smallchannel",
            "followers": 5_000,
        },
        {
            "platform": "instagram",
            "profile_url": "https://instagram.com/fieldsignals",
            "handle": "fieldsignals",
            "followers": 80_000,
        },
    ]
    created = client.post("/api/influencers", json=payload).json()

    handle_response = client.get(
        "/api/influencers",
        params={"search": "fieldsignals"},
    )
    mismatched_account_response = client.get(
        "/api/influencers",
        params={"platform": "youtube", "min_followers": 50_000},
    )

    assert [item["id"] for item in handle_response.json()] == [created["id"]]
    assert mismatched_account_response.json() == []


def test_list_rejects_invalid_filter_values(client: TestClient) -> None:
    response = client.get(
        "/api/influencers",
        params={"min_followers": 1000, "max_followers": 100},
    )

    assert response.status_code == 422


def test_update_influencer(client: TestClient) -> None:
    created = client.post("/api/influencers", json=influencer_payload()).json()

    response = client.put(
        f"/api/influencers/{created['id']}",
        json={"name": "Updated Prairie Farmer", "workflow_status": "shortlisted"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Prairie Farmer"
    assert response.json()["workflow_status"] == "shortlisted"
    assert len(response.json()["platforms"]) == 2


def test_delete_influencer_cascades_platforms(
    client: TestClient,
    database_session: Session,
) -> None:
    created = client.post("/api/influencers", json=influencer_payload()).json()

    response = client.delete(f"/api/influencers/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert database_session.scalar(select(InfluencerPlatform)) is None
    assert client.get(f"/api/influencers/{created['id']}").status_code == 404


@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_missing_influencer_returns_not_found(
    client: TestClient,
    method: str,
) -> None:
    request = getattr(client, method)
    kwargs = {"json": {"name": "Updated"}} if method == "put" else {}

    response = request("/api/influencers/999999", **kwargs)

    assert response.status_code == 404


def test_duplicate_email_returns_conflict(client: TestClient) -> None:
    first_payload = influencer_payload()
    first_payload["platforms"] = []
    second_payload = influencer_payload()
    second_payload["platforms"] = []

    assert client.post("/api/influencers", json=first_payload).status_code == 201
    response = client.post("/api/influencers", json=second_payload)

    assert response.status_code == 409


def test_invalid_lookup_id_returns_unprocessable_content(client: TestClient) -> None:
    payload = influencer_payload()
    payload["platforms"] = []
    payload["crop_ids"] = [999999]

    response = client.post("/api/influencers", json=payload)

    assert response.status_code == 422


def test_inactive_lookup_id_is_rejected_during_create(
    client: TestClient,
    database_session: Session,
) -> None:
    crop = Crop(name="Inactive Crop", slug="inactive-crop", is_active=False)
    database_session.add(crop)
    database_session.commit()
    payload = influencer_payload()
    payload["platforms"] = []
    payload["crop_ids"] = [crop.id]

    response = client.post("/api/influencers", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"] == f"Inactive IDs for crop_ids: [{crop.id}]"


def test_inactive_lookup_id_is_rejected_during_update(
    client: TestClient,
    database_session: Session,
) -> None:
    payload = influencer_payload()
    payload["platforms"] = []
    created = client.post("/api/influencers", json=payload).json()
    crop = Crop(name="Retired Crop", slug="retired-crop", is_active=False)
    database_session.add(crop)
    database_session.commit()

    response = client.put(
        f"/api/influencers/{created['id']}",
        json={"crop_ids": [crop.id]},
    )

    assert response.status_code == 422
    assert response.json()["detail"] == f"Inactive IDs for crop_ids: [{crop.id}]"


def test_active_lookup_id_can_be_assigned(
    client: TestClient,
    database_session: Session,
) -> None:
    crop = Crop(name="Corn", slug="corn", is_active=True)
    database_session.add(crop)
    database_session.commit()
    payload = influencer_payload()
    payload["platforms"] = []
    payload["crop_ids"] = [crop.id]

    response = client.post("/api/influencers", json=payload)

    assert response.status_code == 201
    assert response.json()["crops"] == [
        {"id": crop.id, "name": "Corn", "slug": "corn"}
    ]
