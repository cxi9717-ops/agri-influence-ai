from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_database_session
from app.schemas import (
    InfluencerCreate,
    InfluencerListFilters,
    InfluencerResponse,
    InfluencerUpdate,
)
from app.services import influencers as influencer_service

router = APIRouter(prefix="/influencers", tags=["influencers"])


def _not_found(error: Exception) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))


def _conflict(error: Exception) -> HTTPException:
    return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))


def _invalid_data(error: Exception) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        detail=str(error),
    )


@router.post(
    "",
    response_model=InfluencerResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_influencer(
    data: InfluencerCreate,
    session: Session = Depends(get_database_session),
) -> InfluencerResponse:
    try:
        return influencer_service.create_influencer(session, data)
    except influencer_service.InfluencerConflictError as error:
        raise _conflict(error) from error
    except influencer_service.InvalidInfluencerDataError as error:
        raise _invalid_data(error) from error


@router.get("", response_model=list[InfluencerResponse])
def list_influencers(
    filters: Annotated[InfluencerListFilters, Query()],
    session: Session = Depends(get_database_session),
) -> list[InfluencerResponse]:
    return influencer_service.list_influencers(session, filters)


@router.get("/{influencer_id}", response_model=InfluencerResponse)
def get_influencer(
    influencer_id: int,
    session: Session = Depends(get_database_session),
) -> InfluencerResponse:
    try:
        return influencer_service.get_influencer(session, influencer_id)
    except influencer_service.InfluencerNotFoundError as error:
        raise _not_found(error) from error


@router.put("/{influencer_id}", response_model=InfluencerResponse)
def update_influencer(
    influencer_id: int,
    data: InfluencerUpdate,
    session: Session = Depends(get_database_session),
) -> InfluencerResponse:
    try:
        return influencer_service.update_influencer(session, influencer_id, data)
    except influencer_service.InfluencerNotFoundError as error:
        raise _not_found(error) from error
    except influencer_service.InfluencerConflictError as error:
        raise _conflict(error) from error
    except influencer_service.InvalidInfluencerDataError as error:
        raise _invalid_data(error) from error


@router.delete("/{influencer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_influencer(
    influencer_id: int,
    session: Session = Depends(get_database_session),
) -> Response:
    try:
        influencer_service.delete_influencer(session, influencer_id)
    except influencer_service.InfluencerNotFoundError as error:
        raise _not_found(error) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
