"""create collaborations

Revision ID: d3f6a8b1c2e4
Revises: b7a2d4c8e9f1
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "d3f6a8b1c2e4"
down_revision: Union[str, Sequence[str], None] = "b7a2d4c8e9f1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "collaborations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("campaign_id", sa.Integer(), nullable=False),
        sa.Column("influencer_id", sa.Integer(), nullable=False),
        sa.Column(
            "collaboration_type",
            sa.Enum(
                "product_review",
                "sponsored_post",
                "product_seeding",
                "video_collaboration",
                "event_demo_day",
                "affiliate_lead_generation",
                "other",
                name="collaborationtype",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum(
                "shortlisted",
                "contacted",
                "negotiating",
                "product_sent",
                "content_creating",
                "published",
                "completed",
                "rejected",
                name="collaborationstatus",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("agreed_cost", sa.Numeric(precision=14, scale=2), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=True),
        sa.Column("product_sample", sa.String(length=500), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column(
            "match_score_at_selection",
            sa.Numeric(precision=5, scale=2),
            nullable=True,
        ),
        sa.Column(
            "match_score_version_at_selection",
            sa.String(length=20),
            nullable=True,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "agreed_cost IS NULL OR agreed_cost >= 0",
            name="ck_collaboration_cost_nonnegative",
        ),
        sa.CheckConstraint(
            "(agreed_cost IS NULL AND currency IS NULL) OR "
            "(agreed_cost IS NOT NULL AND currency IS NOT NULL)",
            name="ck_collaboration_cost_has_currency",
        ),
        sa.CheckConstraint(
            "start_date IS NULL OR deadline IS NULL OR start_date <= deadline",
            name="ck_collaboration_date_range",
        ),
        sa.CheckConstraint(
            "match_score_at_selection IS NULL OR "
            "(match_score_at_selection >= 0 AND match_score_at_selection <= 100)",
            name="ck_collaboration_match_score_range",
        ),
        sa.CheckConstraint(
            "(match_score_at_selection IS NULL AND "
            "match_score_version_at_selection IS NULL) OR "
            "(match_score_at_selection IS NOT NULL AND "
            "match_score_version_at_selection IS NOT NULL)",
            name="ck_collaboration_match_score_has_version",
        ),
        sa.ForeignKeyConstraint(
            ["campaign_id"],
            ["campaigns.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["influencer_id"],
            ["influencers.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "campaign_id",
            "influencer_id",
            name="uq_collaboration_campaign_influencer",
        ),
    )
    op.create_index(
        "ix_collaborations_campaign_status",
        "collaborations",
        ["campaign_id", "status"],
    )
    op.create_index(
        "ix_collaborations_influencer_status",
        "collaborations",
        ["influencer_id", "status"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_collaborations_influencer_status",
        table_name="collaborations",
    )
    op.drop_index(
        "ix_collaborations_campaign_status",
        table_name="collaborations",
    )
    op.drop_table("collaborations")
