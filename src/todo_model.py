"""
todo_model.py
=============
Defines the Todo data model.
Every task in the app is represented as a Todo object.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


# Priority levels - from lowest to highest importance
PRIORITY_LEVELS = {
    "low":    {"label": "🟢 Low",    "value": 1},
    "medium": {"label": "🟡 Medium", "value": 2},
    "high":   {"label": "🔴 High",   "value": 3},
}

# Status options
STATUS_PENDING   = "pending"
STATUS_COMPLETED = "completed"


@dataclass
class Todo:
    """
    Represents a single to-do task.

    Attributes:
        id          : Unique integer ID for the task.
        title       : Short description of the task.
        priority    : 'low', 'medium', or 'high'.
        category    : Tag like 'Work', 'Study', 'Personal'.
        status      : 'pending' or 'completed'.
        created_at  : ISO timestamp when task was created.
        completed_at: ISO timestamp when task was completed (or None).
        due_date    : Optional deadline string (e.g. '2026-06-20').
    """

    id           : int
    title        : str
    priority     : str            = "medium"
    category     : str            = "General"
    status       : str            = STATUS_PENDING
    created_at   : str            = field(default_factory=lambda: datetime.now().isoformat())
    completed_at : Optional[str]  = None
    due_date     : Optional[str]  = None

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #

    def to_dict(self) -> dict:
        """Convert Todo to a plain dictionary (for JSON storage)."""
        return {
            "id"          : self.id,
            "title"       : self.title,
            "priority"    : self.priority,
            "category"    : self.category,
            "status"      : self.status,
            "created_at"  : self.created_at,
            "completed_at": self.completed_at,
            "due_date"    : self.due_date,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Todo":
        """Recreate a Todo object from a dictionary (loaded from JSON)."""
        return cls(
            id           = data["id"],
            title        = data["title"],
            priority     = data.get("priority", "medium"),
            category     = data.get("category", "General"),
            status       = data.get("status", STATUS_PENDING),
            created_at   = data.get("created_at", datetime.now().isoformat()),
            completed_at = data.get("completed_at"),
            due_date     = data.get("due_date"),
        )

    def is_completed(self) -> bool:
        """Return True if the task is completed."""
        return self.status == STATUS_COMPLETED

    def priority_value(self) -> int:
        """Return numeric priority for sorting (higher = more urgent)."""
        return PRIORITY_LEVELS.get(self.priority, {}).get("value", 2)

    def priority_label(self) -> str:
        """Return emoji + label string for display."""
        return PRIORITY_LEVELS.get(self.priority, {}).get("label", "🟡 Medium")