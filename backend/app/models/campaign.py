from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.enums import CampaignObjective, CampaignStatus, SocialPlatform
from app.models.influencer import ContentCategory, Crop


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def enum_values(enum_class: type) -> list[str]:
    return [member.value for member in enum_class]


campaign_target_crops = Table(
    "campaign_target_crops",
    Base.metadata,
    Column(
        "campaign_id",
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "crop_id",
        ForeignKey("crops.id", ondelete="RESTRICT"),
        primary_key=True,
    ),
    Index("ix_campaign_target_crops_crop_id", "crop_id"),
)

campaign_target_content_categories = Table(
    "campaign_target_content_categories",
    Base.metadata,
    Column(
        "campaign_id",
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "content_category_id",
        ForeignKey("content_categories.id", ondelete="RESTRICT"),
        primary_key=True,
    ),
    Index(
        "ix_campaign_target_content_categories_category_id",
        "content_category_id",
    ),
)


class Campaign(Base):
    __tablename__ = "campaigns"
    __table_args__ = (
        CheckConstraint(
            "preferred_min_followers IS NULL OR preferred_min_followers >= 0",
            name="ck_campaign_min_followers_nonnegative",
        ),
        CheckConstraint(
            "preferred_max_followers IS NULL OR preferred_max_followers >= 0",
            name="ck_campaign_max_followers_nonnegative",
        ),
        CheckConstraint(
            "preferred_min_followers IS NULL OR preferred_max_followers IS NULL OR "
            "preferred_min_followers <= preferred_max_followers",
            name="ck_campaign_follower_range",
        ),
        CheckConstraint(
            "start_date IS NULL OR end_date IS NULL OR start_date <= end_date",
            name="ck_campaign_date_range",
        ),
        CheckConstraint(
            "budget_amount IS NULL OR budget_amount >= 0",
            name="ck_campaign_budget_nonnegative",
        ),
        CheckConstraint(
            "(budget_amount IS NULL AND budget_currency IS NULL) OR "
            "(budget_amount IS NOT NULL AND budget_currency IS NOT NULL)",
            name="ck_campaign_budget_has_currency",
        ),
        Index("ix_campaigns_status_start_date", "status", "start_date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    product: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    objective: Mapped[CampaignObjective] = mapped_column(
        Enum(
            CampaignObjective,
            native_enum=False,
            values_callable=enum_values,
            validate_strings=True,
        ),
        index=True,
    )
    preferred_min_followers: Mapped[int | None] = mapped_column(BigInteger)
    preferred_max_followers: Mapped[int | None] = mapped_column(BigInteger)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    budget_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    budget_currency: Mapped[str | None] = mapped_column(String(3))
    status: Mapped[CampaignStatus] = mapped_column(
        Enum(
            CampaignStatus,
            native_enum=False,
            values_callable=enum_values,
            validate_strings=True,
        ),
        default=CampaignStatus.DRAFT,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )

    target_countries: Mapped[list["CampaignTargetCountry"]] = relationship(
        back_populates="campaign",
        cascade="all, delete-orphan",
        order_by="CampaignTargetCountry.country_code",
    )
    target_regions: Mapped[list["CampaignTargetRegion"]] = relationship(
        back_populates="campaign",
        cascade="all, delete-orphan",
        order_by=lambda: (
            CampaignTargetRegion.country_code,
            CampaignTargetRegion.region,
        ),
    )
    target_platforms: Mapped[list["CampaignTargetPlatform"]] = relationship(
        back_populates="campaign",
        cascade="all, delete-orphan",
        order_by="CampaignTargetPlatform.platform",
    )
    target_crops: Mapped[list[Crop]] = relationship(
        secondary=campaign_target_crops,
        order_by="Crop.name",
    )
    target_content_categories: Mapped[list[ContentCategory]] = relationship(
        secondary=campaign_target_content_categories,
        order_by="ContentCategory.name",
    )
    collaborations: Mapped[list["Collaboration"]] = relationship(
        back_populates="campaign",
        passive_deletes="all",
        order_by="Collaboration.id",
    )


class CampaignTargetCountry(Base):
    __tablename__ = "campaign_target_countries"

    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        primary_key=True,
    )
    country_code: Mapped[str] = mapped_column(String(2), primary_key=True)
    campaign: Mapped[Campaign] = relationship(back_populates="target_countries")


class CampaignTargetRegion(Base):
    __tablename__ = "campaign_target_regions"
    __table_args__ = (Index("ix_campaign_target_regions_location", "country_code", "region"),)

    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        primary_key=True,
    )
    country_code: Mapped[str] = mapped_column(String(2), primary_key=True)
    region: Mapped[str] = mapped_column(String(100), primary_key=True)
    campaign: Mapped[Campaign] = relationship(back_populates="target_regions")


class CampaignTargetPlatform(Base):
    __tablename__ = "campaign_target_platforms"
    __table_args__ = (Index("ix_campaign_target_platforms_platform", "platform"),)

    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        primary_key=True,
    )
    platform: Mapped[SocialPlatform] = mapped_column(
        Enum(
            SocialPlatform,
            native_enum=False,
            values_callable=enum_values,
            validate_strings=True,
        ),
        primary_key=True,
    )
    campaign: Mapped[Campaign] = relationship(back_populates="target_platforms")
