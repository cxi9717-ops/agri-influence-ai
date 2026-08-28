import argparse
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.enums import FarmSizeUnit, InfluencerWorkflowStatus, SocialPlatform
from app.models import (
    ContentCategory,
    Crop,
    FarmType,
    Influencer,
    InfluencerPlatform,
    TractorBrand,
)


@dataclass(frozen=True)
class InfluencerSeed:
    slug: str
    name: str
    country_code: str
    region: str
    farm_size: Decimal
    farm_type: str
    crops: tuple[str, ...]
    tractor_brands: tuple[str, ...]
    topics: tuple[str, ...]
    platforms: tuple[SocialPlatform, ...]
    base_followers: int
    engagement_rate: Decimal
    workflow_status: InfluencerWorkflowStatus


DEMO_NOTE = (
    "Fictional portfolio demonstration profile. This record does not represent "
    "a real creator or endorsement."
)

SEEDS = (
    InfluencerSeed("prairie-signal-ia", "Demo Prairie Signal", "US", "Iowa", Decimal("1850"), "Row Crop Farm", ("Corn", "Soybeans"), ("John Deere", "Case IH"), ("Precision Agriculture", "Corn Farming"), (SocialPlatform.YOUTUBE, SocialPlatform.INSTAGRAM), 84000, Decimal("4.35"), InfluencerWorkflowStatus.SHORTLISTED),
    InfluencerSeed("cornline-lab-ia", "Demo Cornline Lab", "US", "Iowa", Decimal("960"), "Row Crop Farm", ("Corn",), ("John Deere",), ("AgTech", "Corn Farming"), (SocialPlatform.TIKTOK, SocialPlatform.INSTAGRAM), 126000, Decimal("6.10"), InfluencerWorkflowStatus.NEW),
    InfluencerSeed("field-logic-ia", "Demo Field Logic", "US", "Iowa", Decimal("3200"), "Row Crop Farm", ("Corn", "Soybeans"), ("Case IH", "New Holland"), ("Farm Machinery", "Soybean Farming"), (SocialPlatform.FACEBOOK, SocialPlatform.YOUTUBE), 43000, Decimal("3.25"), InfluencerWorkflowStatus.CONTACTED),
    InfluencerSeed("heartland-pass-il", "Demo Heartland Pass", "US", "Illinois", Decimal("1420"), "Row Crop Farm", ("Corn", "Soybeans"), ("John Deere",), ("Precision Agriculture", "Soybean Farming"), (SocialPlatform.YOUTUBE, SocialPlatform.TIKTOK), 97000, Decimal("5.05"), InfluencerWorkflowStatus.NEGOTIATING),
    InfluencerSeed("machine-row-il", "Demo Machine Row", "US", "Illinois", Decimal("2350"), "Row Crop Farm", ("Corn",), ("Fendt", "Case IH"), ("Farm Machinery", "Tractor Reviews"), (SocialPlatform.INSTAGRAM, SocialPlatform.FACEBOOK), 57000, Decimal("3.80"), InfluencerWorkflowStatus.NEW),
    InfluencerSeed("plains-autonomy-ne", "Demo Plains Autonomy", "US", "Nebraska", Decimal("4100"), "Row Crop Farm", ("Corn", "Soybeans"), ("John Deere", "CLAAS"), ("Precision Agriculture", "AgTech"), (SocialPlatform.YOUTUBE, SocialPlatform.INSTAGRAM), 168000, Decimal("4.60"), InfluencerWorkflowStatus.PRODUCT_SENT),
    InfluencerSeed("pivot-tech-ne", "Demo Pivot Tech", "US", "Nebraska", Decimal("2750"), "Irrigated Farm", ("Corn", "Wheat"), ("New Holland",), ("AgTech", "Corn Farming"), (SocialPlatform.TIKTOK, SocialPlatform.FACEBOOK), 76000, Decimal("5.75"), InfluencerWorkflowStatus.CONTENT_CREATING),
    InfluencerSeed("red-tractor-ne", "Demo Red Tractor Notes", "US", "Nebraska", Decimal("1980"), "Row Crop Farm", ("Corn",), ("Case IH",), ("Tractor Reviews", "Farm Machinery"), (SocialPlatform.YOUTUBE,), 39000, Decimal("3.15"), InfluencerWorkflowStatus.COMPLETED),
    InfluencerSeed("wheat-grid-ks", "Demo Wheat Grid", "US", "Kansas", Decimal("5200"), "Grain Farm", ("Wheat", "Corn"), ("John Deere", "Massey Ferguson"), ("Wheat Farming", "Precision Agriculture"), (SocialPlatform.YOUTUBE, SocialPlatform.FACEBOOK), 68000, Decimal("3.95"), InfluencerWorkflowStatus.PUBLISHED),
    InfluencerSeed("sunflower-telemetry-ks", "Demo Sunflower Telemetry", "US", "Kansas", Decimal("3600"), "Grain Farm", ("Wheat", "Soybeans"), ("Fendt",), ("AgTech", "Wheat Farming"), (SocialPlatform.INSTAGRAM, SocialPlatform.TIKTOK), 112000, Decimal("6.35"), InfluencerWorkflowStatus.SHORTLISTED),
    InfluencerSeed("northstar-row-mn", "Demo Northstar Row", "US", "Minnesota", Decimal("1280"), "Row Crop Farm", ("Corn", "Soybeans"), ("John Deere", "Kubota"), ("Corn Farming", "Soybean Farming"), (SocialPlatform.INSTAGRAM, SocialPlatform.FACEBOOK), 52000, Decimal("4.20"), InfluencerWorkflowStatus.NEW),
    InfluencerSeed("cold-start-machinery-mn", "Demo Cold Start Machinery", "US", "Minnesota", Decimal("890"), "Mixed Farm", ("Corn", "Wheat"), ("New Holland", "Kubota"), ("Farm Machinery", "Tractor Reviews"), (SocialPlatform.YOUTUBE, SocialPlatform.TIKTOK), 91000, Decimal("5.40"), InfluencerWorkflowStatus.CONTACTED),
    InfluencerSeed("lone-star-cotton-tx", "Demo Lone Star Cotton", "US", "Texas", Decimal("6400"), "Cotton Farm", ("Cotton",), ("John Deere", "Case IH"), ("Cotton Farming", "Precision Agriculture"), (SocialPlatform.YOUTUBE, SocialPlatform.INSTAGRAM), 144000, Decimal("4.05"), InfluencerWorkflowStatus.NEGOTIATING),
    InfluencerSeed("cotton-robotics-tx", "Demo Cotton Robotics", "US", "Texas", Decimal("3700"), "Cotton Farm", ("Cotton", "Wheat"), ("Case IH",), ("AgTech", "Cotton Farming"), (SocialPlatform.TIKTOK, SocialPlatform.INSTAGRAM), 218000, Decimal("7.10"), InfluencerWorkflowStatus.PRODUCT_SENT),
    InfluencerSeed("panhandle-iron-tx", "Demo Panhandle Iron", "US", "Texas", Decimal("8100"), "Grain Farm", ("Wheat", "Cotton"), ("Fendt", "New Holland"), ("Tractor Reviews", "Wheat Farming"), (SocialPlatform.FACEBOOK, SocialPlatform.YOUTUBE), 61000, Decimal("3.45"), InfluencerWorkflowStatus.REJECTED),
    InfluencerSeed("orchard-circuit-ca", "Demo Orchard Circuit", "US", "California", Decimal("420"), "Orchard", ("Almonds",), ("Kubota",), ("Orchard Technology", "AgTech"), (SocialPlatform.INSTAGRAM, SocialPlatform.YOUTUBE), 133000, Decimal("5.65"), InfluencerWorkflowStatus.CONTENT_CREATING),
    InfluencerSeed("valley-sensor-ca", "Demo Valley Sensor", "US", "California", Decimal("760"), "Orchard", ("Grapes", "Almonds"), ("New Holland", "Kubota"), ("Precision Agriculture", "Orchard Technology"), (SocialPlatform.TIKTOK, SocialPlatform.INSTAGRAM), 305000, Decimal("7.45"), InfluencerWorkflowStatus.PUBLISHED),
    InfluencerSeed("pacific-tractor-ca", "Demo Pacific Tractor Bench", "US", "California", Decimal("310"), "Specialty Crop Farm", ("Grapes",), ("Massey Ferguson", "Fendt"), ("Tractor Reviews", "Orchard Technology"), (SocialPlatform.YOUTUBE, SocialPlatform.FACEBOOK), 47000, Decimal("3.70"), InfluencerWorkflowStatus.NEW),
    InfluencerSeed("great-lakes-ag-on", "Demo Great Lakes Ag", "CA", "Ontario", Decimal("1180"), "Row Crop Farm", ("Corn", "Soybeans"), ("John Deere",), ("Corn Farming", "AgTech"), (SocialPlatform.YOUTUBE, SocialPlatform.INSTAGRAM), 102000, Decimal("4.80"), InfluencerWorkflowStatus.SHORTLISTED),
    InfluencerSeed("maple-machine-on", "Demo Maple Machine Review", "CA", "Ontario", Decimal("670"), "Mixed Farm", ("Corn", "Wheat"), ("Kubota", "Massey Ferguson"), ("Farm Machinery", "Tractor Reviews"), (SocialPlatform.FACEBOOK, SocialPlatform.TIKTOK), 73000, Decimal("5.25"), InfluencerWorkflowStatus.CONTACTED),
    InfluencerSeed("ontario-field-ai", "Demo Ontario Field AI", "CA", "Ontario", Decimal("2050"), "Row Crop Farm", ("Soybeans", "Corn"), ("Fendt", "John Deere"), ("Precision Agriculture", "Soybean Farming"), (SocialPlatform.INSTAGRAM, SocialPlatform.YOUTUBE), 156000, Decimal("4.95"), InfluencerWorkflowStatus.NEGOTIATING),
    InfluencerSeed("foothills-fleet-ab", "Demo Foothills Fleet", "CA", "Alberta", Decimal("7200"), "Grain Farm", ("Wheat", "Canola"), ("New Holland", "CLAAS"), ("Wheat Farming", "Farm Machinery"), (SocialPlatform.YOUTUBE, SocialPlatform.FACEBOOK), 88000, Decimal("3.60"), InfluencerWorkflowStatus.COMPLETED),
    InfluencerSeed("alberta-autosteer-ab", "Demo Alberta Autosteer", "CA", "Alberta", Decimal("5600"), "Grain Farm", ("Wheat", "Canola"), ("John Deere", "Fendt"), ("Precision Agriculture", "AgTech"), (SocialPlatform.TIKTOK, SocialPlatform.INSTAGRAM), 189000, Decimal("6.55"), InfluencerWorkflowStatus.PRODUCT_SENT),
    InfluencerSeed("prairie-grain-sk", "Demo Prairie Grain Systems", "CA", "Saskatchewan", Decimal("9400"), "Grain Farm", ("Wheat", "Canola"), ("Case IH", "New Holland"), ("Wheat Farming", "Precision Agriculture"), (SocialPlatform.YOUTUBE, SocialPlatform.INSTAGRAM), 119000, Decimal("4.15"), InfluencerWorkflowStatus.PUBLISHED),
    InfluencerSeed("sask-iron-sk", "Demo Sask Iron Lab", "CA", "Saskatchewan", Decimal("6800"), "Grain Farm", ("Wheat", "Canola"), ("CLAAS", "Massey Ferguson"), ("Tractor Reviews", "Farm Machinery"), (SocialPlatform.FACEBOOK, SocialPlatform.TIKTOK), 82000, Decimal("5.10"), InfluencerWorkflowStatus.NEW),
)

PLATFORM_FACTORS = {
    SocialPlatform.YOUTUBE: (Decimal("0.70"), Decimal("0.32"), Decimal("-0.45")),
    SocialPlatform.INSTAGRAM: (Decimal("1.00"), Decimal("0.22"), Decimal("0.35")),
    SocialPlatform.FACEBOOK: (Decimal("0.58"), Decimal("0.18"), Decimal("-0.70")),
    SocialPlatform.TIKTOK: (Decimal("1.35"), Decimal("0.48"), Decimal("0.85")),
}

PLATFORM_URLS = {
    SocialPlatform.YOUTUBE: "https://www.youtube.com/@{handle}",
    SocialPlatform.INSTAGRAM: "https://www.instagram.com/{handle}",
    SocialPlatform.FACEBOOK: "https://www.facebook.com/{handle}",
    SocialPlatform.TIKTOK: "https://www.tiktok.com/@{handle}",
}


def normalized_slug(value: str) -> str:
    return value.lower().replace(" ", "-")


def get_or_create_lookup(session: Session, model: type, name: str):
    slug = normalized_slug(name)
    record = session.scalar(select(model).where(model.slug == slug))
    if record is None:
        record = model(name=name, slug=slug, is_active=True)
        session.add(record)
    else:
        record.name = name
        record.is_active = True
    return record


def build_platform(seed: InfluencerSeed, platform: SocialPlatform) -> InfluencerPlatform:
    follower_factor, view_factor, engagement_adjustment = PLATFORM_FACTORS[platform]
    followers = int(Decimal(seed.base_followers) * follower_factor)
    average_views = int(Decimal(followers) * view_factor)
    engagement_rate = (seed.engagement_rate + engagement_adjustment).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )
    handle = f"demo_{seed.slug.replace('-', '_')}_{platform.value}"
    return InfluencerPlatform(
        platform=platform,
        profile_url=PLATFORM_URLS[platform].format(handle=handle),
        handle=handle,
        followers=followers,
        average_views=average_views,
        engagement_rate=engagement_rate,
    )


def demo_emails() -> tuple[str, ...]:
    return tuple(f"{seed.slug}@example.com" for seed in SEEDS)


def clear_demo_influencers(session: Session) -> None:
    session.execute(delete(Influencer).where(Influencer.email.in_(demo_emails())))
    session.flush()


def seed_database(session: Session, reset_demo: bool = False) -> int:
    if reset_demo:
        clear_demo_influencers(session)

    for seed in SEEDS:
        email = f"{seed.slug}@example.com"
        influencer = session.scalar(select(Influencer).where(Influencer.email == email))
        if influencer is None:
            influencer = Influencer(email=email)
            session.add(influencer)

        influencer.name = seed.name
        influencer.country_code = seed.country_code
        influencer.region = seed.region
        influencer.language_code = "en"
        influencer.notes = DEMO_NOTE
        influencer.farm_size = seed.farm_size
        influencer.farm_size_unit = FarmSizeUnit.ACRES
        influencer.workflow_status = seed.workflow_status
        influencer.farm_types = [
            get_or_create_lookup(session, FarmType, seed.farm_type)
        ]
        influencer.crops = [
            get_or_create_lookup(session, Crop, name) for name in seed.crops
        ]
        influencer.tractor_brands = [
            get_or_create_lookup(session, TractorBrand, name)
            for name in seed.tractor_brands
        ]
        influencer.content_categories = [
            get_or_create_lookup(session, ContentCategory, name)
            for name in seed.topics
        ]
        influencer.platforms.clear()
        session.flush()
        influencer.platforms = [
            build_platform(seed, platform) for platform in seed.platforms
        ]

    session.commit()
    return len(SEEDS)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Seed fictional demonstration data for the Influencer module."
    )
    parser.add_argument(
        "--reset-demo",
        action="store_true",
        help="Delete only this script's fictional demo influencers before reseeding.",
    )
    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()
    with SessionLocal() as session:
        count = seed_database(session, reset_demo=arguments.reset_demo)
    action = "Reset and seeded" if arguments.reset_demo else "Seeded"
    print(f"{action} {count} fictional influencer demo profiles.")


if __name__ == "__main__":
    main()
