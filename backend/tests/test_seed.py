from collections.abc import Generator

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import Base
from app.enums import CampaignObjective, CollaborationType, SocialPlatform
from app.models import (
    Campaign,
    Collaboration,
    ContentCategory,
    Crop,
    Influencer,
    InfluencerPlatform,
)
from scripts.seed import SEEDS, demo_emails, seed_database


@pytest.fixture
def session() -> Generator[Session, None, None]:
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


def test_seed_creates_expected_fictional_dataset(session: Session) -> None:
    count = seed_database(session)

    influencers = list(session.scalars(select(Influencer)).all())
    regions = {influencer.region for influencer in influencers}
    platforms = set(session.scalars(select(InfluencerPlatform.platform)).all())
    topics = set(session.scalars(select(ContentCategory.name)).all())

    assert count == 25
    assert len(influencers) == 25
    assert all(influencer.name.startswith("Demo ") for influencer in influencers)
    assert all("Fictional" in (influencer.notes or "") for influencer in influencers)
    assert regions == {
        "Iowa",
        "Illinois",
        "Nebraska",
        "Kansas",
        "Minnesota",
        "Texas",
        "California",
        "Ontario",
        "Alberta",
        "Saskatchewan",
    }
    assert platforms == set(SocialPlatform)
    assert {
        "Precision Agriculture",
        "Farm Machinery",
        "Tractor Reviews",
        "AgTech",
        "Corn Farming",
        "Soybean Farming",
        "Wheat Farming",
        "Cotton Farming",
        "Orchard Technology",
    } <= topics


def test_seed_is_repeatable_without_duplicates(session: Session) -> None:
    seed_database(session)
    seed_database(session)

    influencer_count = session.scalar(select(func.count()).select_from(Influencer))
    platform_count = session.scalar(
        select(func.count()).select_from(InfluencerPlatform)
    )

    assert influencer_count == len(SEEDS)
    assert platform_count == sum(len(seed.platforms) for seed in SEEDS)


def test_demo_reset_recreates_demo_records_and_preserves_unrelated_data(
    session: Session,
) -> None:
    seed_database(session)
    original_demo_ids = set(
        session.scalars(
            select(Influencer.id).where(Influencer.email.in_(demo_emails()))
        ).all()
    )
    custom_crop = Crop(name="Custom Demo Test Crop", slug="custom-test-crop")
    unrelated_influencer = Influencer(
        name="Unrelated Non-Demo Record",
        email="unrelated@customer.test",
        country_code="US",
        language_code="en",
        crops=[custom_crop],
    )
    session.add(unrelated_influencer)
    session.commit()
    unrelated_id = unrelated_influencer.id
    custom_crop_id = custom_crop.id

    seed_database(session, reset_demo=True)

    recreated_demo_ids = set(
        session.scalars(
            select(Influencer.id).where(Influencer.email.in_(demo_emails()))
        ).all()
    )
    preserved = session.get(Influencer, unrelated_id)
    assert recreated_demo_ids == original_demo_ids
    assert preserved is not None
    assert preserved.email == "unrelated@customer.test"
    assert {crop.id for crop in preserved.crops} == {custom_crop_id}
    assert session.get(Crop, custom_crop_id) is not None

    seed_database(session, reset_demo=True)

    all_emails = list(session.scalars(select(Influencer.email)).all())
    assert len(all_emails) == len(SEEDS) + 1
    assert len(all_emails) == len(set(all_emails))
    assert "unrelated@customer.test" in all_emails


def test_demo_reset_preserves_collaboration_and_influencer_identity(
    session: Session,
) -> None:
    seed_database(session)
    demo = session.scalar(
        select(Influencer).where(Influencer.email == demo_emails()[0])
    )
    assert demo is not None
    original_influencer_id = demo.id
    campaign = Campaign(
        name="Seed Reset Safety Campaign",
        product="Fictional Demo Product",
        objective=CampaignObjective.BRAND_AWARENESS,
    )
    collaboration = Collaboration(
        campaign=campaign,
        influencer=demo,
        collaboration_type=CollaborationType.PRODUCT_REVIEW,
    )
    session.add(collaboration)
    session.commit()
    collaboration_id = collaboration.id

    seed_database(session, reset_demo=True)

    preserved_collaboration = session.get(Collaboration, collaboration_id)
    preserved_influencer = session.get(Influencer, original_influencer_id)
    assert preserved_collaboration is not None
    assert preserved_influencer is not None
    assert preserved_collaboration.influencer_id == original_influencer_id
    assert preserved_influencer.email == demo_emails()[0]
