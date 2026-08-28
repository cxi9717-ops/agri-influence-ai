from datetime import date, datetime
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.enums import CollaborationStatus, CollaborationType


def normalize_currency(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().upper()
    if len(normalized) != 3 or not normalized.isalpha():
        raise ValueError("currency must be a three-letter currency code")
    return normalized


class CollaborationBase(BaseModel):
    collaboration_type: CollaborationType
    status: CollaborationStatus = CollaborationStatus.SHORTLISTED
    agreed_cost: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    product_sample: str | None = Field(default=None, max_length=500)
    start_date: date | None = None
    deadline: date | None = None
    notes: str | None = Field(default=None, max_length=10_000)

    @field_validator("currency")
    @classmethod
    def normalize_currency_code(cls, value: str | None) -> str | None:
        return normalize_currency(value)

    @field_validator("product_sample", "notes")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None

    @model_validator(mode="after")
    def validate_combined_values(self) -> Self:
        if (self.agreed_cost is None) != (self.currency is None):
            raise ValueError("agreed_cost and currency must be provided together")
        if self.start_date and self.deadline and self.start_date > self.deadline:
            raise ValueError("start_date cannot be after deadline")
        return self


class CollaborationCreate(CollaborationBase):
    model_config = ConfigDict(extra="forbid")

    campaign_id: int = Field(gt=0)
    influencer_id: int = Field(gt=0)
    capture_match_score: bool = False


class CollaborationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    collaboration_type: CollaborationType | None = None
    status: CollaborationStatus | None = None
    agreed_cost: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    product_sample: str | None = Field(default=None, max_length=500)
    start_date: date | None = None
    deadline: date | None = None
    notes: str | None = Field(default=None, max_length=10_000)

    @field_validator("collaboration_type", "status", mode="before")
    @classmethod
    def reject_null_required_fields(cls, value: object) -> object:
        if value is None:
            raise ValueError("field cannot be null")
        return value

    @field_validator("currency")
    @classmethod
    def normalize_currency_code(cls, value: str | None) -> str | None:
        return normalize_currency(value)

    @field_validator("product_sample", "notes")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class CollaborationListFilters(BaseModel):
    campaign_id: int | None = Field(default=None, gt=0)
    influencer_id: int | None = Field(default=None, gt=0)
    status: CollaborationStatus | None = None


class CollaborationResponse(CollaborationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    campaign_id: int
    influencer_id: int
    match_score_at_selection: Decimal | None
    match_score_version_at_selection: str | None
    created_at: datetime
    updated_at: datetime
