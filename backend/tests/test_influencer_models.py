from decimal import Decimal

import pytest
from pydantic import ValidationError
from sqlalchemy import create_engine, delete, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.enums import FarmSizeUnit, SocialPlatform
from app.models import Influencer, InfluencerPlatform
from app.schemas import (
    InfluencerCreate,
    InfluencerPlatformCreate,
    InfluencerPlatformUpdate,
    InfluencerUpdate,
)


@pytest.fixture
def session() -> Session:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    with Session(engine) as database_session:
        yield database_session

    Base.metadata.drop_all(engine)
    engine.dispose()


def test_influencer_has_multiple_platform_accounts(session: Session) -> None:
    influencer = Influencer(
        name="Prairie Farmer",
        email="farmer@example.com",
        country_code="CA",
        region="Alberta",
        language_code="en",
        farm_size=Decimal("2500.00"),
        farm_size_unit=FarmSizeUnit.ACRES,
        platforms=[
            InfluencerPlatform(
                platform=SocialPlatform.YOUTUBE,
                profile_url="https://youtube.com/@prairiefarmer",
                handle="prairiefarmer",
                followers=50_000,
            ),
            InfluencerPlatform(
                platform=SocialPlatform.INSTAGRAM,
                profile_url="https://instagram.com/prairiefarmer",
                handle="prairiefarmer",
                followers=20_000,
            ),
        ],
    )

    session.add(influencer)
    session.commit()

    stored = session.scalar(select(Influencer).where(Influencer.email == "farmer@example.com"))

    assert stored is not None
    assert len(stored.platforms) == 2
    assert {account.platform for account in stored.platforms} == {
        SocialPlatform.YOUTUBE,
        SocialPlatform.INSTAGRAM,
    }


def test_platform_is_deleted_with_influencer(session: Session) -> None:
    influencer = Influencer(
        name="Farm Creator",
        country_code="US",
        language_code="en",
        platforms=[
            InfluencerPlatform(
                platform=SocialPlatform.TIKTOK,
                profile_url="https://tiktok.com/@farmcreator",
                handle="farmcreator",
            )
        ],
    )
    session.add(influencer)
    session.commit()

    session.execute(delete(Influencer).where(Influencer.id == influencer.id))
    session.commit()

    assert session.scalar(select(InfluencerPlatform)) is None


def test_sqlite_foreign_keys_are_enabled(session: Session) -> None:
    enabled = session.scalar(text("PRAGMA foreign_keys"))

    assert enabled == 1


def test_database_rejects_orphan_platform(session: Session) -> None:
    session.add(
        InfluencerPlatform(
            influencer_id=999_999,
            platform=SocialPlatform.FACEBOOK,
            profile_url="https://facebook.com/orphanfarm",
            handle="orphanfarm",
        )
    )

    with pytest.raises(IntegrityError):
        session.commit()

    session.rollback()


def test_create_schema_normalizes_input() -> None:
    data = InfluencerCreate(
        name="  Prairie Farmer  ",
        email="FARMER@example.com",
        country_code="ca",
        language_code="EN",
        farm_size=Decimal("2500"),
        farm_size_unit=FarmSizeUnit.ACRES,
        platforms=[
            InfluencerPlatformCreate(
                platform=SocialPlatform.INSTAGRAM,
                profile_url="https://instagram.com/prairiefarmer",
                handle="@prairiefarmer",
                engagement_rate=Decimal("4.25"),
            )
        ],
    )

    assert data.name == "Prairie Farmer"
    assert data.email == "farmer@example.com"
    assert data.country_code == "CA"
    assert data.language_code == "en"
    assert data.platforms[0].handle == "prairiefarmer"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("followers", -1),
        ("average_views", -1),
        ("engagement_rate", Decimal("100.01")),
    ],
)
def test_platform_schema_rejects_invalid_metrics(field: str, value: object) -> None:
    platform_data = {
        "platform": SocialPlatform.YOUTUBE,
        "profile_url": "https://youtube.com/@farmcreator",
        "handle": "farmcreator",
        field: value,
    }

    with pytest.raises(ValidationError):
        InfluencerPlatformCreate.model_validate(platform_data)


def test_create_schema_requires_farm_size_and_unit_together() -> None:
    with pytest.raises(ValidationError):
        InfluencerCreate(
            name="Farm Creator",
            country_code="US",
            language_code="en",
            farm_size=Decimal("100"),
        )


@pytest.mark.parametrize(
    "field",
    ["name", "country_code", "language_code", "workflow_status"],
)
def test_influencer_update_rejects_null_for_required_fields(field: str) -> None:
    with pytest.raises(ValidationError):
        InfluencerUpdate.model_validate({field: None})


@pytest.mark.parametrize(
    "field",
    ["platform", "profile_url", "handle"],
)
def test_platform_update_rejects_null_for_required_fields(field: str) -> None:
    with pytest.raises(ValidationError):
        InfluencerPlatformUpdate.model_validate({field: None})


def test_update_schemas_allow_omitting_required_fields() -> None:
    influencer_update = InfluencerUpdate(notes="Follow up next month")
    platform_update = InfluencerPlatformUpdate(followers=12_500)

    assert influencer_update.model_fields_set == {"notes"}
    assert platform_update.model_fields_set == {"followers"}
