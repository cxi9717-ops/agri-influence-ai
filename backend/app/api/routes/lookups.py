from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_database_session
from app.schemas.lookup import LookupResponse
from app.services.lookups import list_active_content_categories, list_active_crops

router = APIRouter(prefix="/lookups", tags=["lookups"])
DatabaseSession = Annotated[Session, Depends(get_database_session)]


@router.get("/crops", response_model=list[LookupResponse])
def get_crops(session: DatabaseSession) -> list[LookupResponse]:
    return list_active_crops(session)


@router.get("/content-categories", response_model=list[LookupResponse])
def get_content_categories(session: DatabaseSession) -> list[LookupResponse]:
    return list_active_content_categories(session)
