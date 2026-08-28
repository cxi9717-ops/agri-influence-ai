from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_database_session
from app.schemas import (
    CampaignCreate,
    CampaignRecommendationResponse,
    CampaignResponse,
    CampaignUpdate,
    MatchScoreResponse,
)
from app.services import campaigns as campaign_service
from app.services import match_scores as match_score_service
from app.services import recommendations as recommendation_service

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


def _http_error(status_code: int, error: Exception) -> HTTPException:
    return HTTPException(status_code=status_code, detail=str(error))


@router.post("", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
def create_campaign(
    data: CampaignCreate,
    session: Session = Depends(get_database_session),
) -> CampaignResponse:
    try:
        return campaign_service.create_campaign(session, data)
    except campaign_service.InvalidCampaignDataError as error:
        raise _http_error(status.HTTP_422_UNPROCESSABLE_CONTENT, error) from error
    except campaign_service.CampaignConflictError as error:
        raise _http_error(status.HTTP_409_CONFLICT, error) from error


@router.get("", response_model=list[CampaignResponse])
def list_campaigns(
    session: Session = Depends(get_database_session),
) -> list[CampaignResponse]:
    return campaign_service.list_campaigns(session)


@router.get(
    "/{campaign_id}/influencers/{influencer_id}/match-score",
    response_model=MatchScoreResponse,
)
def get_influencer_match_score(
    campaign_id: int,
    influencer_id: int,
    session: Session = Depends(get_database_session),
) -> MatchScoreResponse:
    try:
        return match_score_service.get_match_score(
            session,
            campaign_id,
            influencer_id,
        )
    except match_score_service.CampaignNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error
    except match_score_service.InfluencerNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error


@router.get(
    "/{campaign_id}/recommendations",
    response_model=list[CampaignRecommendationResponse],
)
def get_campaign_recommendations(
    campaign_id: int,
    session: Session = Depends(get_database_session),
) -> list[CampaignRecommendationResponse]:
    try:
        return recommendation_service.get_campaign_recommendations(
            session,
            campaign_id,
        )
    except recommendation_service.CampaignNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error


@router.get("/{campaign_id}", response_model=CampaignResponse)
def get_campaign(
    campaign_id: int,
    session: Session = Depends(get_database_session),
) -> CampaignResponse:
    try:
        return campaign_service.get_campaign(session, campaign_id)
    except campaign_service.CampaignNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error


@router.put("/{campaign_id}", response_model=CampaignResponse)
def update_campaign(
    campaign_id: int,
    data: CampaignUpdate,
    session: Session = Depends(get_database_session),
) -> CampaignResponse:
    try:
        return campaign_service.update_campaign(session, campaign_id, data)
    except campaign_service.CampaignNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error
    except campaign_service.InvalidCampaignDataError as error:
        raise _http_error(status.HTTP_422_UNPROCESSABLE_CONTENT, error) from error
    except campaign_service.CampaignConflictError as error:
        raise _http_error(status.HTTP_409_CONFLICT, error) from error


@router.delete("/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_campaign(
    campaign_id: int,
    session: Session = Depends(get_database_session),
) -> Response:
    try:
        campaign_service.delete_campaign(session, campaign_id)
    except campaign_service.CampaignNotFoundError as error:
        raise _http_error(status.HTTP_404_NOT_FOUND, error) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
