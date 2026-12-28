import uuid

from sqlalchemy import UUID, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import AuditMixin, Base


class HelpPage(AuditMixin, Base):
    """The `?` help of one screen or pop-up (migration 0078)."""

    __tablename__ = "help_page"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    view_id: Mapped[str] = mapped_column(String(50), unique=True)
    title: Mapped[str] = mapped_column(String(100))
    sections: Mapped[list[dict[str, str]]] = mapped_column(JSONB)
    manager_note: Mapped[str | None] = mapped_column(Text, nullable=True)
