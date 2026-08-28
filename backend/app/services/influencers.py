from collections.abc import Sequence
from decimal import Decimal
from typing import Any

from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models import (
    ContentCategory,
    Crop,
    FarmType,
    Influencer,
    InfluencerPlatform,
    TractorBrand,
)
from app.schemas import InfluencerCreate, InfluencerListFilters, InfluencerUpdate


class InfluencerNotFoundError(Exception):
    pass


class InfluencerConflictError(Exception):
    pass


class InvalidInfluencerDataError(Exception):
    pass


INFLUENCER_LOAD_OPTIONS = (
    selectinload(Influencer.platforms),
    selectinload(Influencer.farm_types),
    selectinload(Influencer.crops),
    selectinload(Influencer.tractor_brands),
    selectinload(Influencer.content_categories),
)

LOOKUP_RELATIONSHIPS = {
    "farm_type_ids": (FarmType, "farm_types"),
    "crop_ids": (Crop, "crops"),
    "tractor_brand_ids": (TractorBrand, "tractor_brands"),
    "content_category_ids": (ContentCategory, "content_categories"),
}


def _get_influencer_or_raise(session: Session, influencer_id: int) -> Influencer:
    statement = (
        select(Influencer)
        .where(Influencer.id == influencer_id)
        .options(*INFLUENCER_LOAD_OPTIONS)
    )
    influencer = session.scalar(statement)
    if influencer is None:
        raise InfluencerNotFoundError(f"Influencer {influencer_id} was not found")
    return influencer


def _resolve_lookup_records(
    session: Session,
    model: type[Any],
    record_ids: Sequence[int],
    field_name: str,
) -> list[Any]:
    if not record_ids:
        return []

    records = list(session.scalars(select(model).where(model.id.in_(record_ids))).all())
    found_ids = {record.id for record in records}
    missing_ids = sorted(set(record_ids) - found_ids)
    if missing_ids:
        raise InvalidInfluencerDataError(
            f"Unknown IDs for {field_name}: {missing_ids}"
        )
    inactive_ids = sorted(record.id for record in records if not record.is_active)
    if inactive_ids:
        raise InvalidInfluencerDataError(
            f"Inactive IDs for {field_name}: {inactive_ids}"
        )
    records_by_id = {record.id: record for record in records}
    return [records_by_id[record_id] for record_id in record_ids]


def _assign_lookup_relationships(
    session: Session,
    influencer: Influencer,
    values: dict[str, list[int] | None],
) -> None:
    for input_name, (model, relationship_name) in LOOKUP_RELATIONSHIPS.items():
        record_ids = values.get(input_name)
        if record_ids is None:
            continue
        records = _resolve_lookup_records(session, model, record_ids, input_name)
        setattr(influencer, relationship_name, records)


def _platform_from_create_data(platform_data: Any) -> InfluencerPlatform:
    values = platform_data.model_dump()
    values["profile_url"] = str(values["profile_url"])
    return InfluencerPlatform(**values)


def _commit(session: Session) -> None:
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise InfluencerConflictError(
            "An influencer or platform account already uses one of these unique values"
        ) from error


def list_influencers(
    session: Session,
    filters: InfluencerListFilters | None = None,
) -> list[Influencer]:
    filters = filters or InfluencerListFilters()
    statement = (
        select(Influencer)
        .options(*INFLUENCER_LOAD_OPTIONS)
        .order_by(Influencer.id)
    )

    if filters.search:
        statement = statement.where(
            or_(
                Influencer.name.icontains(filters.search, autoescape=True),
                Influencer.email.icontains(filters.search, autoescape=True),
                Influencer.platforms.any(
                    InfluencerPlatform.handle.icontains(
                        filters.search,
                        autoescape=True,
                    )
                ),
            )
        )
    if filters.country:
        statement = statement.where(Influencer.country_code == filters.country)
    if filters.region:
        statement = statement.where(
            func.lower(Influencer.region) == filters.region.casefold()
        )
    if filters.crop:
        statement = statement.where(
            Influencer.crops.any(
                or_(
                    func.lower(Crop.name) == filters.crop.casefold(),
                    func.lower(Crop.slug) == filters.crop.casefold(),
                )
            )
        )
    if filters.category:
        statement = statement.where(
            Influencer.content_categories.any(
                or_(
                    func.lower(ContentCategory.name)
                    == filters.category.casefold(),
                    func.lower(ContentCategory.slug)
                    == filters.category.casefold(),
                )
            )
        )
    if filters.status:
        statement = statement.where(
            Influencer.workflow_status == filters.status
        )

    platform_conditions = []
    if filters.platform:
        platform_conditions.append(
            InfluencerPlatform.platform == filters.platform
        )
    if filters.min_followers is not None:
        platform_conditions.append(
            InfluencerPlatform.followers >= filters.min_followers
        )
    if filters.max_followers is not None:
        platform_conditions.append(
            InfluencerPlatform.followers <= filters.max_followers
        )
    if platform_conditions:
        statement = statement.where(
            Influencer.platforms.any(and_(*platform_conditions))
        )

    return list(session.scalars(statement).all())


def get_influencer(session: Session, influencer_id: int) -> Influencer:
    return _get_influencer_or_raise(session, influencer_id)


def create_influencer(session: Session, data: InfluencerCreate) -> Influencer:
    lookup_values = {
        input_name: getattr(data, input_name)
        for input_name in LOOKUP_RELATIONSHIPS
    }
    influencer_values = data.model_dump(
        exclude={"platforms", *LOOKUP_RELATIONSHIPS.keys()}
    )
    influencer = Influencer(
        **influencer_values,
        platforms=[
            _platform_from_create_data(platform_data)
            for platform_data in data.platforms
        ],
    )
    _assign_lookup_relationships(session, influencer, lookup_values)
    session.add(influencer)
    _commit(session)
    return _get_influencer_or_raise(session, influencer.id)


def _validate_farm_size_update(
    influencer: Influencer,
    values: dict[str, Any],
) -> None:
    farm_size: Decimal | None = values.get("farm_size", influencer.farm_size)
    farm_size_unit = values.get("farm_size_unit", influencer.farm_size_unit)
    if (farm_size is None) != (farm_size_unit is None):
        raise InvalidInfluencerDataError(
            "farm_size and farm_size_unit must both contain values or both be null"
        )


def update_influencer(
    session: Session,
    influencer_id: int,
    data: InfluencerUpdate,
) -> Influencer:
    influencer = _get_influencer_or_raise(session, influencer_id)
    supplied_values = data.model_dump(exclude_unset=True)
    lookup_values = {
        input_name: supplied_values.pop(input_name)
        for input_name in LOOKUP_RELATIONSHIPS
        if input_name in supplied_values
    }
    _validate_farm_size_update(influencer, supplied_values)

    for field_name, value in supplied_values.items():
        setattr(influencer, field_name, value)
    _assign_lookup_relationships(session, influencer, lookup_values)
    _commit(session)
    return _get_influencer_or_raise(session, influencer.id)


def delete_influencer(session: Session, influencer_id: int) -> None:
    influencer = _get_influencer_or_raise(session, influencer_id)
    session.delete(influencer)
    _commit(session)
