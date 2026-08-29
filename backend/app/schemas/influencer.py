from datetime import datetime
from decimal import Decimal
from typing import Annotated, Self

from pydantic import (
    AnyHttpUrl,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.enums import FarmSizeUnit, InfluencerWorkflowStatus, SocialPlatform

NonEmptyString = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1),
]


class InfluencerPlatformBase(BaseModel):
    platform: SocialPlatform
    profile_url: AnyHttpUrl
    handle: NonEmptyString = Field(max_length=100)
    followers: int | None = Field(default=None, ge=0)
    average_views: int | None = Field(default=None, ge=0)
    engagement_rate: Decimal | None = Field(default=None, ge=0, le=100, decimal_places=2)

    @field_validator("handle")
    @classmethod
    def normalize_handle(cls, value: str) -> str:
        normalized = value.removeprefix("@").strip()
        if not normalized:
            raise ValueError("handle must contain characters other than @")
        return normalized

    @model_validator(mode="after")
    def validate_platform_url(self) -> Self:
        expected_domains = {
            SocialPlatform.YOUTUBE: ("youtube.com", "youtu.be"),
            SocialPlatform.INSTAGRAM: ("instagram.com",),
            SocialPlatform.FACEBOOK: ("facebook.com", "fb.com"),
            SocialPlatform.TIKTOK: ("tiktok.com",),
        }
        hostname = self.profile_url.host or ""
        if not any(
            hostname == domain or hostname.endswith(f".{domain}")
            for domain in expected_domains[self.platform]
        ):
            raise ValueError("profile_url must match the selected platform")
        return self


class InfluencerPlatformCreate(InfluencerPlatformBase):
    model_config = ConfigDict(extra="forbid")


class InfluencerPlatformUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    platform: SocialPlatform | None = None
    profile_url: AnyHttpUrl | None = None
    handle: NonEmptyString | None = Field(default=None, max_length=100)
    followers: int | None = Field(default=None, ge=0)
    average_views: int | None = Field(default=None, ge=0)
    engagement_rate: Decimal | None = Field(default=None, ge=0, le=100, decimal_places=2)

    @field_validator("platform", "profile_url", "handle", mode="before")
    @classmethod
    def reject_null_required_fields(cls, value: object) -> object:
        if value is None:
            raise ValueError("field cannot be null")
        return value

    @field_validator("handle")
    @classmethod
    def normalize_handle(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.removeprefix("@").strip()
        if not normalized:
            raise ValueError("handle must contain characters other than @")
        return normalized

    @model_validator(mode="after")
    def validate_platform_url(self) -> Self:
        if self.platform is None or self.profile_url is None:
            return self
        expected_domains = {
            SocialPlatform.YOUTUBE: ("youtube.com", "youtu.be"),
            SocialPlatform.INSTAGRAM: ("instagram.com",),
            SocialPlatform.FACEBOOK: ("facebook.com", "fb.com"),
            SocialPlatform.TIKTOK: ("tiktok.com",),
        }
        hostname = self.profile_url.host or ""
        if not any(
            hostname == domain or hostname.endswith(f".{domain}")
            for domain in expected_domains[self.platform]
        ):
            raise ValueError("profile_url must match the selected platform")
        return self


class InfluencerPlatformResponse(InfluencerPlatformBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    influencer_id: int
    created_at: datetime
    updated_at: datetime


class InfluencerBase(BaseModel):
    name: NonEmptyString = Field(max_length=200)
    email: EmailStr | None = None
    country_code: str = Field(min_length=2, max_length=2)
    region: NonEmptyString | None = Field(default=None, max_length=100)
    language_code: str = Field(min_length=2, max_length=10)
    notes: str | None = Field(default=None, max_length=10_000)
    farm_size: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    farm_size_unit: FarmSizeUnit | None = None
    workflow_status: InfluencerWorkflowStatus = InfluencerWorkflowStatus.NEW

    @field_validator("country_code")
    @classmethod
    def normalize_country_code(cls, value: str) -> str:
        normalized = value.strip().upper()
        if len(normalized) != 2 or not normalized.isalpha():
            raise ValueError("country_code must be a two-letter country code")
        return normalized

    @field_validator("language_code")
    @classmethod
    def normalize_language_code(cls, value: str) -> str:
        normalized = value.strip().lower()
        parts = normalized.split("-")
        if not 2 <= len(normalized) <= 10 or not all(part.isalpha() for part in parts):
            raise ValueError("language_code must be a language code such as en or en-us")
        return normalized

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr | None) -> str | None:
        return str(value).lower() if value is not None else None


class InfluencerCreate(InfluencerBase):
    model_config = ConfigDict(extra="forbid")

    platforms: list[InfluencerPlatformCreate] = Field(default_factory=list)
    farm_type_ids: list[int] = Field(default_factory=list)
    crop_ids: list[int] = Field(default_factory=list)
    tractor_brand_ids: list[int] = Field(default_factory=list)
    content_category_ids: list[int] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_farm_size_pair(self) -> Self:
        if (self.farm_size is None) != (self.farm_size_unit is None):
            raise ValueError("farm_size and farm_size_unit must be provided together")
        platform_keys = [
            (platform.platform, platform.handle.casefold())
            for platform in self.platforms
        ]
        if len(platform_keys) != len(set(platform_keys)):
            raise ValueError("platform accounts must not contain duplicates")
        return self

    @field_validator(
        "farm_type_ids",
        "crop_ids",
        "tractor_brand_ids",
        "content_category_ids",
    )
    @classmethod
    def validate_lookup_ids(cls, values: list[int]) -> list[int]:
        if any(value <= 0 for value in values):
            raise ValueError("lookup IDs must be positive integers")
        if len(values) != len(set(values)):
            raise ValueError("lookup IDs must not contain duplicates")
        return values


class InfluencerUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: NonEmptyString | None = Field(default=None, max_length=200)
    email: EmailStr | None = None
    country_code: str | None = Field(default=None, min_length=2, max_length=2)
    region: NonEmptyString | None = Field(default=None, max_length=100)
    language_code: str | None = Field(default=None, min_length=2, max_length=10)
    notes: str | None = Field(default=None, max_length=10_000)
    farm_size: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    farm_size_unit: FarmSizeUnit | None = None
    workflow_status: InfluencerWorkflowStatus | None = None
    farm_type_ids: list[int] | None = None
    crop_ids: list[int] | None = None
    tractor_brand_ids: list[int] | None = None
    content_category_ids: list[int] | None = None

    @field_validator(
        "name",
        "country_code",
        "language_code",
        "workflow_status",
        mode="before",
    )
    @classmethod
    def reject_null_required_fields(cls, value: object) -> object:
        if value is None:
            raise ValueError("field cannot be null")
        return value

    @field_validator("country_code")
    @classmethod
    def normalize_country_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().upper()
        if len(normalized) != 2 or not normalized.isalpha():
            raise ValueError("country_code must be a two-letter country code")
        return normalized

    @field_validator("language_code")
    @classmethod
    def normalize_language_code(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().lower()
        parts = normalized.split("-")
        if not 2 <= len(normalized) <= 10 or not all(part.isalpha() for part in parts):
            raise ValueError("language_code must be a language code such as en or en-us")
        return normalized

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr | None) -> str | None:
        return str(value).lower() if value is not None else None

    @field_validator(
        "farm_type_ids",
        "crop_ids",
        "tractor_brand_ids",
        "content_category_ids",
    )
    @classmethod
    def validate_lookup_ids(cls, values: list[int] | None) -> list[int] | None:
        if values is None:
            return None
        if any(value <= 0 for value in values):
            raise ValueError("lookup IDs must be positive integers")
        if len(values) != len(set(values)):
            raise ValueError("lookup IDs must not contain duplicates")
        return values


class LookupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class InfluencerListFilters(BaseModel):
    search: str | None = Field(default=None, max_length=200)
    platform: SocialPlatform | None = None
    country: str | None = Field(default=None, min_length=2, max_length=2)
    region: str | None = Field(default=None, max_length=100)
    crop: str | None = Field(default=None, max_length=100)
    category: str | None = Field(default=None, max_length=100)
    min_followers: int | None = Field(default=None, ge=0)
    max_followers: int | None = Field(default=None, ge=0)
    status: InfluencerWorkflowStatus | None = None

    @field_validator("search", "region", "crop", "category")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None

    @field_validator("country")
    @classmethod
    def normalize_filter_country(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip().upper()
        if len(normalized) != 2 or not normalized.isalpha():
            raise ValueError("country must be a two-letter country code")
        return normalized

    @model_validator(mode="after")
    def validate_follower_range(self) -> Self:
        if (
            self.min_followers is not None
            and self.max_followers is not None
            and self.min_followers > self.max_followers
        ):
            raise ValueError("min_followers cannot be greater than max_followers")
        return self


class InfluencerResponse(InfluencerBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
    platforms: list[InfluencerPlatformResponse]
    farm_types: list[LookupResponse]
    crops: list[LookupResponse]
    tractor_brands: list[LookupResponse]
    content_categories: list[LookupResponse]
