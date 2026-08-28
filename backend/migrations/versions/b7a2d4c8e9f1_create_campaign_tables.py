"""create campaign tables

Revision ID: b7a2d4c8e9f1
Revises: e0db59d0c9f5
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "b7a2d4c8e9f1"
down_revision: Union[str, Sequence[str], None] = "e0db59d0c9f5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "campaigns",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("product", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "objective",
            sa.Enum(
                "brand_awareness",
                "product_review",
                "lead_generation",
                "product_launch",
                "dealer_promotion",
                name="campaignobjective",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("preferred_min_followers", sa.BigInteger(), nullable=True),
        sa.Column("preferred_max_followers", sa.BigInteger(), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("budget_amount", sa.Numeric(precision=14, scale=2), nullable=True),
        sa.Column("budget_currency", sa.String(length=3), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "draft",
                "planning",
                "active",
                "completed",
                "archived",
                name="campaignstatus",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "budget_amount IS NULL OR budget_amount >= 0",
            name="ck_campaign_budget_nonnegative",
        ),
        sa.CheckConstraint(
            "(budget_amount IS NULL AND budget_currency IS NULL) OR "
            "(budget_amount IS NOT NULL AND budget_currency IS NOT NULL)",
            name="ck_campaign_budget_has_currency",
        ),
        sa.CheckConstraint(
            "start_date IS NULL OR end_date IS NULL OR start_date <= end_date",
            name="ck_campaign_date_range",
        ),
        sa.CheckConstraint(
            "preferred_min_followers IS NULL OR preferred_max_followers IS NULL OR "
            "preferred_min_followers <= preferred_max_followers",
            name="ck_campaign_follower_range",
        ),
        sa.CheckConstraint(
            "preferred_max_followers IS NULL OR preferred_max_followers >= 0",
            name="ck_campaign_max_followers_nonnegative",
        ),
        sa.CheckConstraint(
            "preferred_min_followers IS NULL OR preferred_min_followers >= 0",
            name="ck_campaign_min_followers_nonnegative",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_campaigns_name", "campaigns", ["name"])
    op.create_index("ix_campaigns_objective", "campaigns", ["objective"])
    op.create_index("ix_campaigns_status", "campaigns", ["status"])
    op.create_index(
        "ix_campaigns_status_start_date",
        "campaigns",
        ["status", "start_date"],
    )
    op.create_table(
        "campaign_target_content_categories",
        sa.Column("campaign_id", sa.Integer(), nullable=False),
        sa.Column("content_category_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["campaign_id"], ["campaigns.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(
            ["content_category_id"],
            ["content_categories.id"],
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("campaign_id", "content_category_id"),
    )
    op.create_index(
        "ix_campaign_target_content_categories_category_id",
        "campaign_target_content_categories",
        ["content_category_id"],
    )
    op.create_table(
        "campaign_target_countries",
        sa.Column("campaign_id", sa.Integer(), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False),
        sa.ForeignKeyConstraint(
            ["campaign_id"], ["campaigns.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("campaign_id", "country_code"),
    )
    op.create_table(
        "campaign_target_crops",
        sa.Column("campaign_id", sa.Integer(), nullable=False),
        sa.Column("crop_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["campaign_id"], ["campaigns.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["crop_id"], ["crops.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("campaign_id", "crop_id"),
    )
    op.create_index(
        "ix_campaign_target_crops_crop_id",
        "campaign_target_crops",
        ["crop_id"],
    )
    op.create_table(
        "campaign_target_platforms",
        sa.Column("campaign_id", sa.Integer(), nullable=False),
        sa.Column(
            "platform",
            sa.Enum(
                "youtube",
                "instagram",
                "facebook",
                "tiktok",
                name="socialplatform",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["campaign_id"], ["campaigns.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("campaign_id", "platform"),
    )
    op.create_index(
        "ix_campaign_target_platforms_platform",
        "campaign_target_platforms",
        ["platform"],
    )
    op.create_table(
        "campaign_target_regions",
        sa.Column("campaign_id", sa.Integer(), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False),
        sa.Column("region", sa.String(length=100), nullable=False),
        sa.ForeignKeyConstraint(
            ["campaign_id"], ["campaigns.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("campaign_id", "country_code", "region"),
    )
    op.create_index(
        "ix_campaign_target_regions_location",
        "campaign_target_regions",
        ["country_code", "region"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_campaign_target_regions_location",
        table_name="campaign_target_regions",
    )
    op.drop_table("campaign_target_regions")
    op.drop_index(
        "ix_campaign_target_platforms_platform",
        table_name="campaign_target_platforms",
    )
    op.drop_table("campaign_target_platforms")
    op.drop_index(
        "ix_campaign_target_crops_crop_id",
        table_name="campaign_target_crops",
    )
    op.drop_table("campaign_target_crops")
    op.drop_table("campaign_target_countries")
    op.drop_index(
        "ix_campaign_target_content_categories_category_id",
        table_name="campaign_target_content_categories",
    )
    op.drop_table("campaign_target_content_categories")
    op.drop_index("ix_campaigns_status_start_date", table_name="campaigns")
    op.drop_index("ix_campaigns_status", table_name="campaigns")
    op.drop_index("ix_campaigns_objective", table_name="campaigns")
    op.drop_index("ix_campaigns_name", table_name="campaigns")
    op.drop_table("campaigns")
