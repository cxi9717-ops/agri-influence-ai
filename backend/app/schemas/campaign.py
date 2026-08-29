from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator

from app.enums import CampaignObjective, CampaignStatus, SocialPlatform
from app.schemas.influencer import LookupResponse

NonEmptyString = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


def normalize_country_code(value: str) -> str:
    normalized = value.strip().upper()
    if len(normalized) != 2 or not normalized.isalpha():
        raise ValueError("country codes must contain two letters")
    return normalized


class CampaignTargetRegionInput(BaseModel):
    country_code: str = Field(min_length=2, max_length=2)
    region: NonEmptyString = Field(max_length=100)

    @field_validator("country_code")
    @classmethod
    def normalize_country(cls, value: str) -> str:
        return normalize_country_code(value)


class CampaignTargetCountryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    country_code: str


class CampaignTargetRegionResponse(CampaignTargetRegionInput):
    model_config = ConfigDict(from_attributes=True)


class CampaignTargetPlatformResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    platform: SocialPlatform


class CampaignBase(BaseModel):
    name: NonEmptyString = Field(max_length=200)
    product: NonEmptyString = Field(max_length=200)
    description: str | None = Field(default=None, max_length=10_000)
    objective: CampaignObjective
    preferred_min_followers: int | None = Field(default=None, ge=0)
    preferred_max_followers: int | None = Field(default=None, ge=0)
    start_date: date | None = None
    end_date: date | None = None
    budget_amount: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    budget_currency: str | None = Field(default=None, min_length=3, max_length=3)
    status: CampaignStatus = CampaignStatus.DRAFT

    @field_validator("budget_currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().upper()
        if len(normalized) != 3 or not normalized.isalpha():
            raise ValueError("budget_currency must be a three-letter currency code")
        return normalized

    @model_validator(mode="after")
    def validate_ranges(self) -> Self:
        if (
            self.preferred_min_followers is not None
            and self.preferred_max_followers is not None
            and self.preferred_min_followers > self.preferred_max_followers
        ):
            raise ValueError("preferred follower minimum cannot exceed maximum")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValueError("start_date cannot be after end_date")
        if (self.budget_amount is None) != (self.budget_currency is None):
            raise ValueError("budget_amount and budget_currency must be provided together")
        return self


class CampaignCreate(CampaignBase):
    model_config = ConfigDict(extra="forbid")

    target_countries: list[str] = Field(default_factory=list)
    target_regions: list[CampaignTargetRegionInput] = Field(default_factory=list)
    target_crop_ids: list[int] = Field(default_factory=list)
    target_platforms: list[SocialPlatform] = Field(default_factory=list)
    target_content_category_ids: list[int] = Field(default_factory=list)

    @field_validator("target_countries")
    @classmethod
    def validate_countries(cls, values: list[str]) -> list[str]:
        normalized = [normalize_country_code(value) for value in values]
        if len(normalized) != len(set(normalized)):
            raise ValueError("target countries must not contain duplicates")
        return normalized

    @field_validator("target_crop_ids", "target_content_category_ids")
    @classmethod
    def validate_lookup_ids(cls, values: list[int]) -> list[int]:
        if any(value <= 0 for value in values):
            raise ValueError("lookup IDs must be positive integers")
        if len(values) != len(set(values)):
            raise ValueError("lookup IDs must not contain duplicates")
        return values

    @model_validator(mode="after")
    def validate_targets(self) -> Self:
        region_keys = [
            (target.country_code, target.region.casefold())
            for target in self.target_regions
        ]
        if len(region_keys) != len(set(region_keys)):
            raise ValueError("target regions must not contain duplicates")
        if len(self.target_platforms) != len(set(self.target_platforms)):
            raise ValueError("target platforms must not contain duplicates")
        missing_countries = sorted(
            {target.country_code for target in self.target_regions}
            - set(self.target_countries)
        )
        if missing_countries:
            raise ValueError(
                f"target region countries must also be targeted: {missing_countries}"
            )
        return self


class CampaignUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: NonEmptyString | None = Field(default=None, max_length=200)
    product: NonEmptyString | None = Field(default=None, max_length=200)
    description: str | None = Field(default=None, max_length=10_000)
    objective: CampaignObjective | None = None
    preferred_min_followers: int | None = Field(default=None, ge=0)
    preferred_max_followers: int | None = Field(default=None, ge=0)
    start_date: date | None = None
    end_date: date | None = None
    budget_amount: Decimal | None = Field(default=None, ge=0, decimal_places=2)
    budget_currency: str | None = Field(default=None, min_length=3, max_length=3)
    status: CampaignStatus | None = None
    target_countries: list[str] | None = None
    target_regions: list[CampaignTargetRegionInput] | None = None
    target_crop_ids: list[int] | None = None
    target_platforms: list[SocialPlatform] | None = None
    target_content_category_ids: list[int] | None = None

    @field_validator("name", "product", "objective", "status", mode="before")
    @classmethod
    def reject_null_required_fields(cls, value: object) -> object:
        if value is None:
            raise ValueError("field cannot be null")
        return value

    @field_validator("budget_currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().upper()
        if len(normalized) != 3 or not normalized.isalpha():
            raise ValueError("budget_currency must be a three-letter currency code")
        return normalized

    @field_validator("target_countries")
    @classmethod
    def validate_countries(cls, values: list[str] | None) -> list[str] | None:
        if values is None:
            return None
        normalized = [normalize_country_code(value) for value in values]
        if len(normalized) != len(set(normalized)):
            raise ValueError("target countries must not contain duplicates")
        return normalized

    @field_validator("target_crop_ids", "target_content_category_ids")
    @classmethod
    def validate_lookup_ids(cls, values: list[int] | None) -> list[int] | None:
        if values is None:
            return None
        if any(value <= 0 for value in values) or len(values) != len(set(values)):
            raise ValueError("lookup IDs must be unique positive integers")
        return values


class CampaignResponse(CampaignBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    target_countries: list[CampaignTargetCountryResponse]
    target_regions: list[CampaignTargetRegionResponse]
    target_crops: list[LookupResponse]
    target_platforms: list[CampaignTargetPlatformResponse]
    target_content_categories: list[LookupResponse]
