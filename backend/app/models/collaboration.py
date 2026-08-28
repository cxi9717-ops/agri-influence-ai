from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.enums import CollaborationStatus, CollaborationType


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def enum_values(enum_class: type) -> list[str]:
    return [member.value for member in enum_class]


class Collaboration(Base):
    __tablename__ = "collaborations"
    __table_args__ = (
        UniqueConstraint(
            "campaign_id",
            "influencer_id",
            name="uq_collaboration_campaign_influencer",
        ),
        CheckConstraint(
            "agreed_cost IS NULL OR agreed_cost >= 0",
            name="ck_collaboration_cost_nonnegative",
        ),
        CheckConstraint(
            "(agreed_cost IS NULL AND currency IS NULL) OR "
            "(agreed_cost IS NOT NULL AND currency IS NOT NULL)",
            name="ck_collaboration_cost_has_currency",
        ),
        CheckConstraint(
            "start_date IS NULL OR deadline IS NULL OR start_date <= deadline",
            name="ck_collaboration_date_range",
        ),
        CheckConstraint(
            "match_score_at_selection IS NULL OR "
            "(match_score_at_selection >= 0 AND match_score_at_selection <= 100)",
            name="ck_collaboration_match_score_range",
        ),
        CheckConstraint(
            "(match_score_at_selection IS NULL AND "
            "match_score_version_at_selection IS NULL) OR "
            "(match_score_at_selection IS NOT NULL AND "
            "match_score_version_at_selection IS NOT NULL)",
            name="ck_collaboration_match_score_has_version",
        ),
        Index("ix_collaborations_campaign_status", "campaign_id", "status"),
        Index("ix_collaborations_influencer_status", "influencer_id", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id", ondelete="CASCADE"),
    )
    influencer_id: Mapped[int] = mapped_column(
        ForeignKey("influencers.id", ondelete="CASCADE"),
    )
    collaboration_type: Mapped[CollaborationType] = mapped_column(
        Enum(
            CollaborationType,
            native_enum=False,
            values_callable=enum_values,
            validate_strings=True,
        )
    )
    status: Mapped[CollaborationStatus] = mapped_column(
        Enum(
            CollaborationStatus,
            native_enum=False,
            values_callable=enum_values,
            validate_strings=True,
        ),
        default=CollaborationStatus.SHORTLISTED,
    )
    agreed_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    currency: Mapped[str | None] = mapped_column(String(3))
    product_sample: Mapped[str | None] = mapped_column(String(500))
    start_date: Mapped[date | None] = mapped_column(Date)
    deadline: Mapped[date | None] = mapped_column(Date)
    notes: Mapped[str | None] = mapped_column(Text)
    match_score_at_selection: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    match_score_version_at_selection: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )

    campaign: Mapped["Campaign"] = relationship(back_populates="collaborations")
    influencer: Mapped["Influencer"] = relationship(back_populates="collaborations")
