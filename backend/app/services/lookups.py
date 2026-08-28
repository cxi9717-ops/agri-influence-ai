from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ContentCategory, Crop


def list_active_crops(session: Session) -> list[Crop]:
    return list(
        session.scalars(
            select(Crop).where(Crop.is_active.is_(True)).order_by(Crop.name, Crop.id)
        ).all()
    )


def list_active_content_categories(session: Session) -> list[ContentCategory]:
    return list(
        session.scalars(
            select(ContentCategory)
            .where(ContentCategory.is_active.is_(True))
            .order_by(ContentCategory.name, ContentCategory.id)
        ).all()
    )
