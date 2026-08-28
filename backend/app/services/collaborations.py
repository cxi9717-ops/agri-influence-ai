from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Campaign, Collaboration, Influencer
from app.schemas import (
    CollaborationCreate,
    CollaborationListFilters,
    CollaborationUpdate,
)
from app.services import match_scores as match_score_service


class CollaborationNotFoundError(Exception):
    pass


class CampaignNotFoundError(Exception):
    pass


class InfluencerNotFoundError(Exception):
    pass


class CollaborationConflictError(Exception):
    pass


class InvalidCollaborationDataError(Exception):
    pass


def _get_collaboration_or_raise(
    session: Session,
    collaboration_id: int,
) -> Collaboration:
    collaboration = session.get(Collaboration, collaboration_id)
    if collaboration is None:
        raise CollaborationNotFoundError(
            f"Collaboration {collaboration_id} was not found"
        )
    return collaboration


def _validate_parents(
    session: Session,
    campaign_id: int,
    influencer_id: int,
) -> None:
    if session.get(Campaign, campaign_id) is None:
        raise CampaignNotFoundError(f"Campaign {campaign_id} was not found")
    if session.get(Influencer, influencer_id) is None:
        raise InfluencerNotFoundError(f"Influencer {influencer_id} was not found")


def _validate_combined_values(
    collaboration: Collaboration,
    values: dict,
) -> None:
    cost = values.get("agreed_cost", collaboration.agreed_cost)
    currency = values.get("currency", collaboration.currency)
    if (cost is None) != (currency is None):
        raise InvalidCollaborationDataError(
            "agreed_cost and currency must be provided together"
        )
    start_date = values.get("start_date", collaboration.start_date)
    deadline = values.get("deadline", collaboration.deadline)
    if start_date is not None and deadline is not None and start_date > deadline:
        raise InvalidCollaborationDataError("start_date cannot be after deadline")


def _commit(session: Session) -> None:
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise CollaborationConflictError(
            "A Collaboration already exists for this Campaign and Influencer"
        ) from error


def create_collaboration(
    session: Session,
    data: CollaborationCreate,
) -> Collaboration:
    _validate_parents(session, data.campaign_id, data.influencer_id)
    existing = session.scalar(
        select(Collaboration).where(
            Collaboration.campaign_id == data.campaign_id,
            Collaboration.influencer_id == data.influencer_id,
        )
    )
    if existing is not None:
        raise CollaborationConflictError(
            "A Collaboration already exists for this Campaign and Influencer"
        )

    values = data.model_dump(exclude={"capture_match_score"})
    if data.capture_match_score:
        match_score = match_score_service.get_match_score(
            session,
            data.campaign_id,
            data.influencer_id,
        )
        if not match_score.eligible or match_score.total_score is None:
            raise InvalidCollaborationDataError(
                "A Match Score snapshot requires a geographically eligible influencer"
            )
        values["match_score_at_selection"] = Decimal(str(match_score.total_score))
        values["match_score_version_at_selection"] = match_score.scoring_version

    collaboration = Collaboration(**values)
    session.add(collaboration)
    _commit(session)
    return _get_collaboration_or_raise(session, collaboration.id)


def list_collaborations(
    session: Session,
    filters: CollaborationListFilters | None = None,
) -> list[Collaboration]:
    filters = filters or CollaborationListFilters()
    statement = select(Collaboration)
    if filters.campaign_id is not None:
        statement = statement.where(
            Collaboration.campaign_id == filters.campaign_id
        )
    if filters.influencer_id is not None:
        statement = statement.where(
            Collaboration.influencer_id == filters.influencer_id
        )
    if filters.status is not None:
        statement = statement.where(Collaboration.status == filters.status)
    statement = statement.order_by(
        Collaboration.created_at.desc(),
        Collaboration.id.desc(),
    )
    return list(session.scalars(statement).all())


def get_collaboration(session: Session, collaboration_id: int) -> Collaboration:
    return _get_collaboration_or_raise(session, collaboration_id)


def update_collaboration(
    session: Session,
    collaboration_id: int,
    data: CollaborationUpdate,
) -> Collaboration:
    collaboration = _get_collaboration_or_raise(session, collaboration_id)
    values = data.model_dump(exclude_unset=True)
    _validate_combined_values(collaboration, values)
    for field_name, value in values.items():
        setattr(collaboration, field_name, value)
    _commit(session)
    return _get_collaboration_or_raise(session, collaboration.id)


def delete_collaboration(session: Session, collaboration_id: int) -> None:
    collaboration = _get_collaboration_or_raise(session, collaboration_id)
    session.delete(collaboration)
    _commit(session)
