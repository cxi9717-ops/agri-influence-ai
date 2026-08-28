from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_database_session
from app.db import Base
from app.main import app
from app.models import ContentCategory, Crop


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


def test_lookup_catalogs_return_only_active_records_in_name_order(
    client: TestClient,
    database_session: Session,
) -> None:
    database_session.add_all(
        [
            Crop(name="Wheat", slug="wheat", is_active=True),
            Crop(name="Corn", slug="corn", is_active=True),
            Crop(name="Retired Crop", slug="retired-crop", is_active=False),
            ContentCategory(name="Tractor Reviews", slug="tractor-reviews", is_active=True),
            ContentCategory(name="AgTech", slug="agtech", is_active=True),
            ContentCategory(name="Retired Topic", slug="retired-topic", is_active=False),
        ]
    )
    database_session.commit()

    crops = client.get("/api/lookups/crops")
    categories = client.get("/api/lookups/content-categories")

    assert crops.status_code == 200
    assert [item["name"] for item in crops.json()] == ["Corn", "Wheat"]
    assert categories.status_code == 200
    assert [item["name"] for item in categories.json()] == [
        "AgTech",
        "Tractor Reviews",
    ]
