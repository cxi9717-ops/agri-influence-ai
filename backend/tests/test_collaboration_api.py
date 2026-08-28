from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_database_session
from app.db import Base
from app.enums import CampaignObjective
from app.main import app
from app.models import Campaign, Collaboration, Influencer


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


@pytest.fixture
def campaign_and_influencer(
    database_session: Session,
) -> tuple[Campaign, Influencer]:
    campaign = Campaign(
        name="Collaboration Demo Campaign",
        product="Demo Product",
        objective=CampaignObjective.PRODUCT_REVIEW,
    )
    influencer = Influencer(
        name="Collaboration Demo Influencer",
        country_code="US",
        region="Iowa",
        language_code="en",
    )
    database_session.add_all([campaign, influencer])
    database_session.commit()
    return campaign, influencer


def create_payload(campaign_id: int, influencer_id: int) -> dict[str, object]:
    return {
        "campaign_id": campaign_id,
        "influencer_id": influencer_id,
        "collaboration_type": "product_review",
        "status": "shortlisted",
        "agreed_cost": "1500.00",
        "currency": "usd",
        "product_sample": "Demo monitor",
        "start_date": "2026-09-01",
        "deadline": "2026-10-15",
        "notes": "Initial outreach plan.",
        "capture_match_score": True,
    }


def test_create_collaboration_captures_current_match_score(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer

    response = client.post(
        "/api/collaborations",
        json=create_payload(campaign.id, influencer.id),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["campaign_id"] == campaign.id
    assert body["influencer_id"] == influencer.id
    assert body["collaboration_type"] == "product_review"
    assert body["status"] == "shortlisted"
    assert body["currency"] == "USD"
    assert body["match_score_at_selection"] == "75.00"
    assert body["match_score_version_at_selection"] == "v1"


def test_create_without_capture_leaves_optional_snapshot_empty(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    payload = create_payload(campaign.id, influencer.id)
    payload["capture_match_score"] = False

    response = client.post("/api/collaborations", json=payload)

    assert response.status_code == 201
    assert response.json()["match_score_at_selection"] is None
    assert response.json()["match_score_version_at_selection"] is None


def test_create_returns_404_when_campaign_is_missing(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    _, influencer = campaign_and_influencer
    response = client.post(
        "/api/collaborations",
        json=create_payload(999, influencer.id),
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Campaign 999 was not found"}


def test_create_returns_404_when_influencer_is_missing(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, _ = campaign_and_influencer
    response = client.post(
        "/api/collaborations",
        json=create_payload(campaign.id, 999),
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Influencer 999 was not found"}


def test_duplicate_campaign_influencer_pair_returns_conflict(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    payload = create_payload(campaign.id, influencer.id)
    assert client.post("/api/collaborations", json=payload).status_code == 201

    response = client.post("/api/collaborations", json=payload)

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_negative_cost_is_rejected(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    payload = create_payload(campaign.id, influencer.id)
    payload["agreed_cost"] = "-0.01"

    response = client.post("/api/collaborations", json=payload)

    assert response.status_code == 422


def test_cost_and_currency_pairing_is_required(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    payload = create_payload(campaign.id, influencer.id)
    payload["currency"] = None

    response = client.post("/api/collaborations", json=payload)

    assert response.status_code == 422


def test_invalid_date_range_is_rejected(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    payload = create_payload(campaign.id, influencer.id)
    payload["start_date"] = "2026-11-01"

    response = client.post("/api/collaborations", json=payload)

    assert response.status_code == 422


def test_status_update_preserves_match_score_snapshot(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    created = client.post(
        "/api/collaborations",
        json=create_payload(campaign.id, influencer.id),
    ).json()

    response = client.put(
        f"/api/collaborations/{created['id']}",
        json={"status": "contacted", "notes": "Outreach sent."},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "contacted"
    assert body["notes"] == "Outreach sent."
    assert body["match_score_at_selection"] == created["match_score_at_selection"]
    assert body["match_score_version_at_selection"] == "v1"


def test_snapshot_fields_cannot_be_updated(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    created = client.post(
        "/api/collaborations",
        json=create_payload(campaign.id, influencer.id),
    ).json()

    response = client.put(
        f"/api/collaborations/{created['id']}",
        json={"match_score_at_selection": 1},
    )

    assert response.status_code == 422


def test_list_filters_by_campaign_influencer_and_status(
    client: TestClient,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    created = client.post(
        "/api/collaborations",
        json=create_payload(campaign.id, influencer.id),
    ).json()

    response = client.get(
        "/api/collaborations",
        params={
            "campaign_id": campaign.id,
            "influencer_id": influencer.id,
            "status": "shortlisted",
        },
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [created["id"]]


def test_delete_collaboration_preserves_campaign_and_influencer(
    client: TestClient,
    database_session: Session,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    created = client.post(
        "/api/collaborations",
        json=create_payload(campaign.id, influencer.id),
    ).json()

    response = client.delete(f"/api/collaborations/{created['id']}")

    assert response.status_code == 204
    assert database_session.get(Collaboration, created["id"]) is None
    assert database_session.get(Campaign, campaign.id) is not None
    assert database_session.get(Influencer, influencer.id) is not None


@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_missing_collaboration_returns_404(client: TestClient, method: str) -> None:
    request = getattr(client, method)
    response = request(
        "/api/collaborations/999",
        **({"json": {"status": "contacted"}} if method == "put" else {}),
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Collaboration 999 was not found"}


def test_deleting_campaign_cascades_to_collaboration(
    client: TestClient,
    database_session: Session,
    campaign_and_influencer: tuple[Campaign, Influencer],
) -> None:
    campaign, influencer = campaign_and_influencer
    created = client.post(
        "/api/collaborations",
        json=create_payload(campaign.id, influencer.id),
    ).json()
    assert [item.id for item in campaign.collaborations] == [created["id"]]

    database_session.delete(campaign)
    database_session.commit()

    assert database_session.scalar(
        select(Collaboration).where(Collaboration.id == created["id"])
    ) is None
