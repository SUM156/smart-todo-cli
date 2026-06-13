"""
todo_manager.py
===============
Core BUSINESS LOGIC layer.

The TodoManager handles all operations on tasks:
  - Add, delete, complete, edit
  - Filter and search
  - Statistics

It uses Storage for persistence and works with Todo model objects.
The CLI layer calls this manager — it never touches storage directly.
"""

from datetime import datetime
from typing import List, Optional
from src.todo_model import Todo, STATUS_PENDING, STATUS_COMPLETED, PRIORITY_LEVELS
from src.storage import Storage
from src.logger import setup_logger

logger = setup_logger(__name__)


class TodoManager:
    """
    Manages all to-do operations with full persistence.

    Every method that changes data calls self._save() automatically,
    so the caller never has to worry about saving manually.
    """

    def __init__(self, storage: Optional[Storage] = None):
        """
        Args:
            storage: Optional custom Storage instance (useful for testing).
        """
        self._storage = storage or Storage()
        self._todos: List[Todo] = self._storage.load()
        logger.info(f"TodoManager initialized with {len(self._todos)} tasks")

    # ------------------------------------------------------------------ #
    # CREATE
    # ------------------------------------------------------------------ #

    def add_task(
        self,
        title   : str,
        priority: str = "medium",
        category: str = "General",
        due_date: Optional[str] = None,
    ) -> Todo:
        """
        Add a new task.

        Args:
            title   : Task description (required, max 200 chars).
            priority: 'low', 'medium', or 'high'.
            category: Tag for the task (e.g. 'Work', 'Study').
            due_date: Optional deadline string 'YYYY-MM-DD'.

        Returns:
            The newly created Todo object.

        Raises:
            ValueError: If title is empty or priority is invalid.
        """
        # --- Validate inputs ---
        title = title.strip()
        if not title:
            raise ValueError("Task title cannot be empty.")
        if len(title) > 200:
            raise ValueError("Task title cannot exceed 200 characters.")
        priority = priority.lower()
        if priority not in PRIORITY_LEVELS:
            raise ValueError(f"Invalid priority '{priority}'. Choose: low, medium, high.")

        # --- Generate next ID ---
        next_id = max((t.id for t in self._todos), default=0) + 1

        # --- Create and store ---
        todo = Todo(
            id       = next_id,
            title    = title,
            priority = priority,
            category = category.strip() or "General",
            due_date = due_date,
        )
        self._todos.append(todo)
        self._save()
        logger.info(f"Added task #{todo.id}: '{todo.title}'")
        return todo

    # ------------------------------------------------------------------ #
    # READ
    # ------------------------------------------------------------------ #

    def get_all(self, sort_by: str = "id") -> List[Todo]:
        """
        Return all tasks, optionally sorted.

        Args:
            sort_by: 'id' | 'priority' | 'category' | 'status'

        Returns:
            Sorted list of all Todo objects.
        """
        todos = list(self._todos)
        if sort_by == "priority":
            todos.sort(key=lambda t: t.priority_value(), reverse=True)
        elif sort_by == "category":
            todos.sort(key=lambda t: t.category.lower())
        elif sort_by == "status":
            todos.sort(key=lambda t: t.status)
        else:
            todos.sort(key=lambda t: t.id)
        return todos

    def get_pending(self) -> List[Todo]:
        """Return only pending (not completed) tasks."""
        return [t for t in self._todos if not t.is_completed()]

    def get_completed(self) -> List[Todo]:
        """Return only completed tasks."""
        return [t for t in self._todos if t.is_completed()]

    def get_by_category(self, category: str) -> List[Todo]:
        """Return tasks matching a specific category (case-insensitive)."""
        return [t for t in self._todos if t.category.lower() == category.lower()]

    def get_by_priority(self, priority: str) -> List[Todo]:
        """Return tasks matching a specific priority."""
        return [t for t in self._todos if t.priority.lower() == priority.lower()]

    def search(self, keyword: str) -> List[Todo]:
        """
        Search tasks by keyword in title or category.

        Args:
            keyword: Search string (case-insensitive).

        Returns:
            List of matching Todo objects.
        """
        kw = keyword.lower().strip()
        if not kw:
            return []
        return [
            t for t in self._todos
            if kw in t.title.lower() or kw in t.category.lower()
        ]

    def get_categories(self) -> List[str]:
        """Return sorted list of all unique categories."""
        return sorted(set(t.category for t in self._todos))

    def get_by_id(self, task_id: int) -> Optional[Todo]:
        """Find a task by its ID. Returns None if not found."""
        for todo in self._todos:
            if todo.id == task_id:
                return todo
        return None

    # ------------------------------------------------------------------ #
    # UPDATE
    # ------------------------------------------------------------------ #

    def complete_task(self, task_id: int) -> Todo:
        """
        Mark a task as completed.

        Args:
            task_id: ID of the task to complete.

        Returns:
            Updated Todo object.

        Raises:
            ValueError: If task not found or already completed.
        """
        todo = self._get_or_raise(task_id)
        if todo.is_completed():
            raise ValueError(f"Task #{task_id} is already completed.")
        todo.status       = STATUS_COMPLETED
        todo.completed_at = datetime.now().isoformat()
        self._save()
        logger.info(f"Completed task #{task_id}")
        return todo

    def reopen_task(self, task_id: int) -> Todo:
        """
        Reopen a completed task (mark it pending again).

        Args:
            task_id: ID of the task to reopen.

        Returns:
            Updated Todo object.
        """
        todo = self._get_or_raise(task_id)
        if not todo.is_completed():
            raise ValueError(f"Task #{task_id} is not completed.")
        todo.status       = STATUS_PENDING
        todo.completed_at = None
        self._save()
        logger.info(f"Reopened task #{task_id}")
        return todo

    def edit_task(
        self,
        task_id : int,
        title   : Optional[str] = None,
        priority: Optional[str] = None,
        category: Optional[str] = None,
        due_date: Optional[str] = None,
    ) -> Todo:
        """
        Edit one or more fields of an existing task.

        Only pass the fields you want to change.
        Fields left as None keep their current value.
        """
        todo = self._get_or_raise(task_id)

        if title is not None:
            title = title.strip()
            if not title:
                raise ValueError("Title cannot be empty.")
            todo.title = title

        if priority is not None:
            priority = priority.lower()
            if priority not in PRIORITY_LEVELS:
                raise ValueError(f"Invalid priority '{priority}'.")
            todo.priority = priority

        if category is not None:
            todo.category = category.strip() or todo.category

        if due_date is not None:
            todo.due_date = due_date

        self._save()
        logger.info(f"Edited task #{task_id}")
        return todo

    # ------------------------------------------------------------------ #
    # DELETE
    # ------------------------------------------------------------------ #

    def delete_task(self, task_id: int) -> Todo:
        """
        Permanently delete a task.

        Args:
            task_id: ID of task to remove.

        Returns:
            The deleted Todo object.
        """
        todo = self._get_or_raise(task_id)
        self._todos.remove(todo)
        self._save()
        logger.info(f"Deleted task #{task_id}")
        return todo

    def delete_completed(self) -> int:
        """
        Delete all completed tasks.

        Returns:
            Number of tasks deleted.
        """
        completed = self.get_completed()
        count = len(completed)
        self._todos = [t for t in self._todos if not t.is_completed()]
        self._save()
        logger.info(f"Deleted {count} completed tasks")
        return count

    def clear_all(self) -> int:
        """
        Delete every task.

        Returns:
            Number of tasks deleted.
        """
        count = len(self._todos)
        self._todos = []
        self._storage.clear()
        logger.warning("All tasks deleted.")
        return count

    # ------------------------------------------------------------------ #
    # STATISTICS
    # ------------------------------------------------------------------ #

    def get_stats(self) -> dict:
        """
        Return a summary dictionary of task statistics.

        Returns:
            Dict with total, pending, completed, by_priority, by_category.
        """
        total     = len(self._todos)
        completed = len(self.get_completed())
        pending   = len(self.get_pending())

        by_priority = {p: 0 for p in PRIORITY_LEVELS}
        for t in self._todos:
            if t.priority in by_priority:
                by_priority[t.priority] += 1

        by_category = {}
        for t in self._todos:
            by_category[t.category] = by_category.get(t.category, 0) + 1

        completion_rate = round((completed / total * 100), 1) if total > 0 else 0.0

        return {
            "total"          : total,
            "pending"        : pending,
            "completed"      : completed,
            "completion_rate": completion_rate,
            "by_priority"    : by_priority,
            "by_category"    : by_category,
        }

    # ------------------------------------------------------------------ #
    # Private Helpers
    # ------------------------------------------------------------------ #

    def _get_or_raise(self, task_id: int) -> Todo:
        """Find task by ID or raise ValueError."""
        todo = self.get_by_id(task_id)
        if todo is None:
            raise ValueError(f"Task #{task_id} not found.")
        return todo

    def _save(self):
        """Persist current task list to storage."""
        success = self._storage.save(self._todos)
        if not success:
            logger.error("Failed to save tasks to disk!")