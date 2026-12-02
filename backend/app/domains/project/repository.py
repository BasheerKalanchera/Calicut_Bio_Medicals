import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, noload

from app.db.base import BaseRepository
from app.domains.account.models import Account
from app.domains.organization.models import UserProfile
from app.domains.project.models import Project
from app.domains.reference.models import Role


class ProjectRepository(BaseRepository[Project]):
    def __init__(self, db: Session):
        super().__init__(Project, db)

    def list_by_account(self, account_id: uuid.UUID) -> list[Project]:
        stmt = (
            select(Project)
            .where(Project.account_id == account_id)
            .options(
                noload(Project.account),
                noload(Project.opportunities),
                noload(Project.activities),
                noload(Project.documents),
            )
            .order_by(Project.name)
        )
        return list(self.db.scalars(stmt).unique().all())

    def get_for_update(self, project_id: uuid.UUID) -> "Project | None":
        return self.db.scalar(
            select(Project)
            .where(Project.id == project_id)
            .options(
                noload(Project.account),
                noload(Project.opportunities),
                noload(Project.activities),
                noload(Project.documents),
            )
        )

    def list_all(
        self,
        search: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Project], int]:
        stmt = (
            select(Project)
            .options(
                noload(Project.opportunities),
                noload(Project.activities),
                noload(Project.documents),
            )
            .order_by(Project.name)
        )
        if search:
            stmt = stmt.where(
                or_(
                    Project.name.ilike(f"%{search}%"),
                    Project.account_id.in_(
                        select(Account.id).where(Account.name.ilike(f"%{search}%"))
                    ),
                )
            )

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        results = list(self.db.scalars(stmt.offset(offset).limit(limit)).unique().all())
        return results, total

    def account_exists(self, account_id: uuid.UUID) -> bool:
        return (self.db.scalar(select(1).where(Account.id == account_id)) or 0) > 0

    def get_user_role_name(self, user_id: uuid.UUID) -> str | None:
        # For the Marketing User check on the project owner.
        return self.db.scalar(
            select(Role.role_name).join(UserProfile, UserProfile.role_id == Role.id).where(UserProfile.id == user_id)
        )
