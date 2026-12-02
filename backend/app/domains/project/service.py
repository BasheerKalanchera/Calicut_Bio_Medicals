import uuid

from app.core.exceptions import NotFoundError
from app.core.user_rules import refuse_marketing_user
from app.domains.project.models import Project
from app.domains.project.repository import ProjectRepository
from app.domains.project.schemas import ProjectCreate, ProjectUpdate


class ProjectService:
    def __init__(self, repository: ProjectRepository):
        self.repository = repository

    def _require_account(self, account_id: uuid.UUID) -> None:
        if not self.repository.account_exists(account_id):
            raise NotFoundError(f"Account {account_id} not found")

    def list_by_account(self, account_id: uuid.UUID) -> list[Project]:
        self._require_account(account_id)
        return self.repository.list_by_account(account_id)

    def list_all(
        self,
        search: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Project], int]:
        return self.repository.list_all(search=search, offset=offset, limit=limit)

    def create_project(
        self,
        account_id: uuid.UUID,
        data: ProjectCreate,
        *,
        created_by: uuid.UUID,
    ) -> Project:
        # Marketing User access plan D2: not a project owner.
        refuse_marketing_user(self.repository.get_user_role_name(data.owner_id), "the owner of a project")
        project = Project(
            account_id=account_id,
            name=data.name,
            owner_id=data.owner_id,
            status_id=data.status_id,
            bid_submission_date=data.bid_submission_date,
            created_by=created_by,
            updated_by=created_by,
        )
        return self.repository.create(project)

    def update_project(
        self,
        project_id: uuid.UUID,
        data: ProjectUpdate,
        *,
        updated_by: uuid.UUID,
    ) -> Project:
        project = self.repository.get_for_update(project_id)
        if not project:
            raise NotFoundError(f"Project {project_id} not found")

        updates = data.model_dump(exclude_unset=True)
        # Only a change of owner is refused (a stored owner is resent on save).
        new_owner = updates.get("owner_id")
        if new_owner is not None and new_owner != project.owner_id:
            refuse_marketing_user(self.repository.get_user_role_name(new_owner), "the owner of a project")
        for field, value in updates.items():
            setattr(project, field, value)

        project.updated_by = updated_by
        return self.repository.update(project)
