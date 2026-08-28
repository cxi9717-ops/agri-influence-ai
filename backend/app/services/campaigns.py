from collections.abc import Sequence
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import (
    Campaign,
    CampaignTargetCountry,
    CampaignTargetPlatform,
    CampaignTargetRegion,
    ContentCategory,
    Crop,
)
from app.schemas import CampaignCreate, CampaignUpdate


class CampaignNotFoundError(Exception):
    pass


class CampaignConflictError(Exception):
    pass


class InvalidCampaignDataError(Exception):
    pass


CAMPAIGN_LOAD_OPTIONS = (
    selectinload(Campaign.target_countries),
    selectinload(Campaign.target_regions),
    selectinload(Campaign.target_crops),
    selectinload(Campaign.target_platforms),
    selectinload(Campaign.target_content_categories),
)

TARGET_FIELDS = {
    "target_countries",
    "target_regions",
    "target_crop_ids",
    "target_platforms",
    "target_content_category_ids",
}


def _get_campaign_or_raise(session: Session, campaign_id: int) -> Campaign:
    campaign = session.scalar(
        select(Campaign)
        .where(Campaign.id == campaign_id)
        .options(*CAMPAIGN_LOAD_OPTIONS)
    )
    if campaign is None:
        raise CampaignNotFoundError(f"Campaign {campaign_id} was not found")
    return campaign


def _resolve_active_lookups(
    session: Session,
    model: type[Any],
    record_ids: Sequence[int],
    field_name: str,
) -> list[Any]:
    if not record_ids:
        return []
    records = list(session.scalars(select(model).where(model.id.in_(record_ids))).all())
    records_by_id = {record.id: record for record in records}
    missing_ids = sorted(set(record_ids) - records_by_id.keys())
    if missing_ids:
        raise InvalidCampaignDataError(f"Unknown IDs for {field_name}: {missing_ids}")
    inactive_ids = sorted(record.id for record in records if not record.is_active)
    if inactive_ids:
        raise InvalidCampaignDataError(f"Inactive IDs for {field_name}: {inactive_ids}")
    return [records_by_id[record_id] for record_id in record_ids]


def _validate_combined_values(campaign: Campaign, values: dict[str, Any]) -> None:
    minimum = values.get("preferred_min_followers", campaign.preferred_min_followers)
    maximum = values.get("preferred_max_followers", campaign.preferred_max_followers)
    if minimum is not None and maximum is not None and minimum > maximum:
        raise InvalidCampaignDataError(
            "preferred follower minimum cannot exceed maximum"
        )

    start_date = values.get("start_date", campaign.start_date)
    end_date = values.get("end_date", campaign.end_date)
    if start_date is not None and end_date is not None and start_date > end_date:
        raise InvalidCampaignDataError("start_date cannot be after end_date")

    budget = values.get("budget_amount", campaign.budget_amount)
    currency = values.get("budget_currency", campaign.budget_currency)
    if (budget is None) != (currency is None):
        raise InvalidCampaignDataError(
            "budget_amount and budget_currency must be provided together"
        )


def _prepare_targets(
    session: Session,
    campaign: Campaign,
    values: dict[str, Any],
) -> dict[str, Any]:
    countries = values.get("target_countries")
    regions = values.get("target_regions")
    platforms = values.get("target_platforms")

    final_country_codes = (
        countries
        if countries is not None
        else [target.country_code for target in campaign.target_countries]
    )
    final_regions = (
        regions
        if regions is not None
        else campaign.target_regions
    )
    missing_countries = sorted(
        {target.country_code for target in final_regions} - set(final_country_codes)
    )
    if missing_countries:
        raise InvalidCampaignDataError(
            f"target region countries must also be targeted: {missing_countries}"
        )

    prepared: dict[str, Any] = {}
    if countries is not None:
        prepared["target_countries"] = [
            CampaignTargetCountry(country_code=country_code)
            for country_code in countries
        ]
    if regions is not None:
        region_keys = [
            (target.country_code, target.region.casefold()) for target in regions
        ]
        if len(region_keys) != len(set(region_keys)):
            raise InvalidCampaignDataError("target regions must not contain duplicates")
        prepared["target_regions"] = [
            CampaignTargetRegion(
                country_code=target.country_code,
                region=target.region,
            )
            for target in regions
        ]
    if platforms is not None:
        if len(platforms) != len(set(platforms)):
            raise InvalidCampaignDataError("target platforms must not contain duplicates")
        prepared["target_platforms"] = [
            CampaignTargetPlatform(platform=platform) for platform in platforms
        ]
    if "target_crop_ids" in values:
        prepared["target_crops"] = _resolve_active_lookups(
            session,
            Crop,
            values["target_crop_ids"],
            "target_crop_ids",
        )
    if "target_content_category_ids" in values:
        prepared["target_content_categories"] = _resolve_active_lookups(
            session,
            ContentCategory,
            values["target_content_category_ids"],
            "target_content_category_ids",
        )
    return prepared


def _apply_targets(campaign: Campaign, prepared: dict[str, Any]) -> None:
    for relationship_name, relationship_value in prepared.items():
        setattr(campaign, relationship_name, relationship_value)


def _commit(session: Session) -> None:
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise CampaignConflictError("Campaign targeting contains conflicting values") from error


def list_campaigns(session: Session) -> list[Campaign]:
    statement = select(Campaign).options(*CAMPAIGN_LOAD_OPTIONS).order_by(Campaign.id)
    return list(session.scalars(statement).all())


def get_campaign(session: Session, campaign_id: int) -> Campaign:
    return _get_campaign_or_raise(session, campaign_id)


def create_campaign(session: Session, data: CampaignCreate) -> Campaign:
    values = data.model_dump(exclude=TARGET_FIELDS)
    target_values = {field: getattr(data, field) for field in TARGET_FIELDS}
    campaign = Campaign(**values)
    prepared_targets = _prepare_targets(session, campaign, target_values)
    _apply_targets(campaign, prepared_targets)
    session.add(campaign)
    _commit(session)
    return _get_campaign_or_raise(session, campaign.id)


def update_campaign(
    session: Session,
    campaign_id: int,
    data: CampaignUpdate,
) -> Campaign:
    campaign = _get_campaign_or_raise(session, campaign_id)
    supplied_fields = data.model_fields_set
    values = data.model_dump(exclude_unset=True, exclude=TARGET_FIELDS)
    target_values = {
        field: getattr(data, field) for field in TARGET_FIELDS if field in supplied_fields
    }
    _validate_combined_values(campaign, values)
    prepared_targets = _prepare_targets(session, campaign, target_values)
    _apply_targets(campaign, prepared_targets)
    for field_name, value in values.items():
        setattr(campaign, field_name, value)
    _commit(session)
    return _get_campaign_or_raise(session, campaign.id)


def delete_campaign(session: Session, campaign_id: int) -> None:
    campaign = _get_campaign_or_raise(session, campaign_id)
    session.delete(campaign)
    _commit(session)
