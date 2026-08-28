from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Table,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.enums import FarmSizeUnit, InfluencerWorkflowStatus, SocialPlatform


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def enum_values(enum_class: type) -> list[str]:
    return [member.value for member in enum_class]


influencer_farm_types = Table(
    "influencer_farm_types",
    Base.metadata,
    Column(
        "influencer_id",
        ForeignKey("influencers.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "farm_type_id",
        ForeignKey("farm_types.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Index("ix_influencer_farm_types_farm_type_id", "farm_type_id"),
)

influencer_crops = Table(
    "influencer_crops",
    Base.metadata,
    Column(
        "influencer_id",
        ForeignKey("influencers.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "crop_id",
        ForeignKey("crops.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Index("ix_influencer_crops_crop_id", "crop_id"),
)

influencer_tractor_brands = Table(
    "influencer_tractor_brands",
    Base.metadata,
    Column(
        "influencer_id",
        ForeignKey("influencers.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "tractor_brand_id",
        ForeignKey("tractor_brands.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Index("ix_influencer_tractor_brands_brand_id", "tractor_brand_id"),
)

influencer_content_categories = Table(
    "influencer_content_categories",
    Base.metadata,
    Column(
        "influencer_id",
        ForeignKey("influencers.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "content_category_id",
        ForeignKey("content_categories.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Index(
        "ix_influencer_content_categories_category_id",
        "content_category_id",
    ),
)


class LookupBase:
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    is_active: Mapped[bool] = mapped_column(default=True)


class FarmType(LookupBase, Base):
    __tablename__ = "farm_types"


class Crop(LookupBase, Base):
    __tablename__ = "crops"


class TractorBrand(LookupBase, Base):
    __tablename__ = "tractor_brands"


class ContentCategory(LookupBase, Base):
    __tablename__ = "content_categories"


class Influencer(Base):
    __tablename__ = "influencers"
    __table_args__ = (
        CheckConstraint("farm_size IS NULL OR farm_size > 0", name="ck_farm_size_positive"),
        CheckConstraint(
            "(farm_size IS NULL AND farm_size_unit IS NULL) OR "
            "(farm_size IS NOT NULL AND farm_size_unit IS NOT NULL)",
            name="ck_farm_size_has_unit",
        ),
        Index("ix_influencers_country_region", "country_code", "region"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    email: Mapped[str | None] = mapped_column(String(320), unique=True, index=True)
    country_code: Mapped[str] = mapped_column(String(2), index=True)
    region: Mapped[str | None] = mapped_column(String(100))
    language_code: Mapped[str] = mapped_column(String(10), index=True)
    notes: Mapped[str | None] = mapped_column(Text)
    farm_size: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    farm_size_unit: Mapped[FarmSizeUnit | None] = mapped_column(
        Enum(
            FarmSizeUnit,
            native_enum=False,
            values_callable=enum_values,
            validate_strings=True,
        )
    )
    workflow_status: Mapped[InfluencerWorkflowStatus] = mapped_column(
        Enum(
            InfluencerWorkflowStatus,
            native_enum=False,
            values_callable=enum_values,
            validate_strings=True,
        ),
        default=InfluencerWorkflowStatus.NEW,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )

    platforms: Mapped[list["InfluencerPlatform"]] = relationship(
        back_populates="influencer",
        cascade="all, delete-orphan",
    )
    farm_types: Mapped[list[FarmType]] = relationship(
        secondary=influencer_farm_types,
    )
    crops: Mapped[list[Crop]] = relationship(secondary=influencer_crops)
    tractor_brands: Mapped[list[TractorBrand]] = relationship(
        secondary=influencer_tractor_brands,
    )
    content_categories: Mapped[list[ContentCategory]] = relationship(
        secondary=influencer_content_categories,
    )
    collaborations: Mapped[list["Collaboration"]] = relationship(
        back_populates="influencer",
        passive_deletes="all",
        order_by="Collaboration.id",
    )


class InfluencerPlatform(Base):
    __tablename__ = "influencer_platforms"
    __table_args__ = (
        UniqueConstraint("platform", "handle", name="uq_platform_handle"),
        CheckConstraint("followers IS NULL OR followers >= 0", name="ck_followers_nonnegative"),
        CheckConstraint(
            "average_views IS NULL OR average_views >= 0",
            name="ck_average_views_nonnegative",
        ),
        CheckConstraint(
            "engagement_rate IS NULL OR "
            "(engagement_rate >= 0 AND engagement_rate <= 100)",
            name="ck_engagement_rate_range",
        ),
        Index("ix_platform_followers", "platform", "followers"),
        Index("ix_platform_engagement_rate", "platform", "engagement_rate"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    influencer_id: Mapped[int] = mapped_column(
        ForeignKey("influencers.id", ondelete="CASCADE"),
        index=True,
    )
    platform: Mapped[SocialPlatform] = mapped_column(
        Enum(
            SocialPlatform,
            native_enum=False,
            values_callable=enum_values,
            validate_strings=True,
        ),
        index=True,
    )
    profile_url: Mapped[str] = mapped_column(String(500), unique=True)
    handle: Mapped[str] = mapped_column(String(100))
    followers: Mapped[int | None] = mapped_column(BigInteger)
    average_views: Mapped[int | None] = mapped_column(BigInteger)
    engagement_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )

    influencer: Mapped[Influencer] = relationship(back_populates="platforms")
