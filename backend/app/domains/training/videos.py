"""The training videos: the one list of titles, who sees each, and where it is stored.

docs/Training-Videos-Page-Implementation-Plan.md, section 6. Read by the list
endpoint and by scripts/upload_training_videos.py. The page lists them in this
order. The same folder and role pairs are enforced by Supabase (migration 0075).
"""

from dataclasses import dataclass
from enum import StrEnum


class Audience(StrEnum):
    EVERYONE = "everyone"
    MANAGERS = "managers"
    # GENERAL_MANAGER (General Manager, Admin) comes with videos 14 and 15c.


AUDIENCE_ROLES: dict[Audience, frozenset[str]] = {
    Audience.EVERYONE: frozenset(
        {"Sales Staff", "Area Manager", "SBU Manager", "General Manager", "Admin"}
    ),
    Audience.MANAGERS: frozenset({"Area Manager", "SBU Manager", "General Manager", "Admin"}),
}


@dataclass(frozen=True)
class TrainingVideo:
    key: str
    title: str
    heading: str
    audience: Audience

    @property
    def path(self) -> str:
        """Where the file sits in the `training-videos` bucket."""
        return f"{self.audience.value}/{self.key}.mp4"


VIDEOS: tuple[TrainingVideo, ...] = (
    TrainingVideo("your-quarter-target", "Your target for the quarter",
                  "Targets and planning", Audience.EVERYONE),
    TrainingVideo("plan-your-quarter", "Plan your quarter for Sales Staff",
                  "Targets and planning", Audience.EVERYONE),
    TrainingVideo("managers-own-plan", "Plan your quarter for Managers",
                  "Targets and planning", Audience.MANAGERS),
    TrainingVideo("my-work-sales-staff", "My Work for Sales Staff",
                  "My Work", Audience.EVERYONE),
    TrainingVideo("my-work-manager", "My Work for Managers",
                  "My Work", Audience.MANAGERS),
    TrainingVideo("review-your-quarter", "Review your quarter for Sales Staff",
                  "Quarter review", Audience.EVERYONE),
    TrainingVideo("review-team-quarter", "Review your quarter for Managers",
                  "Quarter review", Audience.MANAGERS),
)
