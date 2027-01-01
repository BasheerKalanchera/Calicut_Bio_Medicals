import uuid

from sqlalchemy import UUID, Boolean, String, Text, text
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
    # The old copy of the questions (moved to help_faq in 0081); dropped after
    # the "How do I...?" E2E.
    sections: Mapped[list[dict[str, str]]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))
    purpose: Mapped[str | None] = mapped_column(Text, nullable=True)
    manager_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    question_order: Mapped[list[str]] = mapped_column(JSONB, server_default=text("'[]'::jsonb"))


class HelpFaq(AuditMixin, Base):
    """One help question, shown on every screen it is tagged to (0081)."""

    __tablename__ = "help_faq"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    question: Mapped[str] = mapped_column(String(100))
    answer: Mapped[str] = mapped_column(Text)
    audience: Mapped[str] = mapped_column(String(20))
    is_common_task: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    screens: Mapped[list[str]] = mapped_column(JSONB)
    is_hidden: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
