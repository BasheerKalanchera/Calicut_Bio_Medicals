import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import BaseRepository
from app.domains.help.models import HelpFaq, HelpPage


class HelpPageRepository(BaseRepository[HelpPage]):
    def __init__(self, db: Session):
        super().__init__(HelpPage, db)

    def list_all(self) -> list[HelpPage]:
        return list(self.db.scalars(select(HelpPage).order_by(HelpPage.view_id)).all())

    def list_faqs(self) -> list[HelpFaq]:
        return list(self.db.scalars(select(HelpFaq).order_by(HelpFaq.created_at, HelpFaq.id)).all())

    def get_faq(self, faq_id: uuid.UUID) -> HelpFaq | None:
        return self.db.get(HelpFaq, faq_id)

    def get_by_view_id(self, view_id: str) -> HelpPage | None:
        return self.db.scalars(select(HelpPage).where(HelpPage.view_id == view_id)).first()
