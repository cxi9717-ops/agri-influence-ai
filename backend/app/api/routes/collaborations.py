from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_database_session
from app.schemas import (
    CollaborationCreate,
    CollaborationListFilters,
    CollaborationResponse,
    CollaborationUpdate,
)
from app.services import collaborations as collaboration_service

router = APIRouter(prefix="/collaborations", tags=["collaborations"])


def _http_error(status_code: int, error: Exception) -> HTTPException:
    return HTTPException(status_code=status_code, detail=str(error))


@router.post(
    "",
    response_model=CollaborationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_collaboration(
    data: CollaborationCreate,
    session: Session = Depends(get_database_session),
) -> CollaborationResponse:
    try:
        return collaboration_service.create_collaboration(session, data)
    except (
        collaboration_service.CampaignNotFoundError,
        collaboration_service.InfluencerNotFoundError,
    ) as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error
    except collaboration_service.CollaborationConflictError as error:
        raise _http_error(status.HTTP_409_CONFLICT, error) from error
    except collaboration_service.InvalidCollaborationDataError as error:
        raise _http_error(status.HTTP_422_UNPROCESSABLE_CONTENT, error) from error


@router.get("", response_model=list[CollaborationResponse])
def list_collaborations(
    filters: Annotated[CollaborationListFilters, Query()],
    session: Session = Depends(get_database_session),
) -> list[CollaborationResponse]:
    return collaboration_service.list_collaborations(session, filters)


@router.get("/{collaboration_id}", response_model=CollaborationResponse)
def get_collaboration(
    collaboration_id: int,
    session: Session = Depends(get_database_session),
) -> CollaborationResponse:
    try:
        return collaboration_service.get_collaboration(session, collaboration_id)
    except collaboration_service.CollaborationNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error


@router.put("/{collaboration_id}", response_model=CollaborationResponse)
def update_collaboration(
    collaboration_id: int,
    data: CollaborationUpdate,
    session: Session = Depends(get_database_session),
) -> CollaborationResponse:
    try:
        return collaboration_service.update_collaboration(
            session,
            collaboration_id,
            data,
        )
    except collaboration_service.CollaborationNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error
    except collaboration_service.CollaborationConflictError as error:
        raise _http_error(status.HTTP_409_CONFLICT, error) from error
    except collaboration_service.InvalidCollaborationDataError as error:
        raise _http_error(status.HTTP_422_UNPROCESSABLE_CONTENT, error) from error


@router.delete("/{collaboration_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_collaboration(
    collaboration_id: int,
    session: Session = Depends(get_database_session),
) -> Response:
    try:
        collaboration_service.delete_collaboration(session, collaboration_id)
    except collaboration_service.CollaborationNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
