"""
test_todo.py
============
Unit tests for Smart CLI To-Do Manager.

Run with:
    python -m pytest tests/ -v

Tests cover:
  - Adding tasks (normal + edge cases)
  - Completing and reopening tasks
  - Editing tasks
  - Deleting tasks
  - Searching and filtering
  - Statistics calculation
  - Storage persistence
"""

import os
import json
import tempfile
import pytest
from src.todo_model import Todo, STATUS_PENDING, STATUS_COMPLETED
from src.storage import Storage
from src.todo_manager import TodoManager


# ─────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────

@pytest.fixture
def tmp_storage(tmp_path):
    """Create a Storage instance backed by a temporary file."""
    filepath = tmp_path / "test_tasks.json"
    return Storage(filepath=str(filepath))


@pytest.fixture
def manager(tmp_storage):
    """Create a TodoManager backed by temporary storage."""
    return TodoManager(storage=tmp_storage)


# ─────────────────────────────────────────────
# 1. Todo Model Tests
# ─────────────────────────────────────────────

class TestTodoModel:

    def test_todo_creation(self):
        """A new Todo should have correct defaults."""
        todo = Todo(id=1, title="Test Task")
        assert todo.id        == 1
        assert todo.title     == "Test Task"
        assert todo.priority  == "medium"
        assert todo.category  == "General"
        assert todo.status    == STATUS_PENDING
        assert todo.completed_at is None

    def test_todo_to_dict(self):
        """to_dict() should return all fields as a plain dict."""
        todo = Todo(id=1, title="My Task", priority="high")
        d = todo.to_dict()
        assert d["id"]       == 1
        assert d["title"]    == "My Task"
        assert d["priority"] == "high"

    def test_todo_from_dict(self):
        """from_dict() should reconstruct a Todo from a dict."""
        data = {
            "id": 5, "title": "Roundtrip Task",
            "priority": "low", "category": "Study",
            "status": "pending", "created_at": "2026-01-01T10:00:00",
            "completed_at": None, "due_date": "2026-06-30",
        }
        todo = Todo.from_dict(data)
        assert todo.id       == 5
        assert todo.title    == "Roundtrip Task"
        assert todo.due_date == "2026-06-30"

    def test_is_completed_false_by_default(self):
        """A new task should not be completed."""
        todo = Todo(id=1, title="Not done")
        assert todo.is_completed() is False

    def test_priority_value(self):
        """Priority values should be ordered: low < medium < high."""
        low    = Todo(id=1, title="A", priority="low")
        medium = Todo(id=2, title="B", priority="medium")
        high   = Todo(id=3, title="C", priority="high")
        assert low.priority_value() < medium.priority_value() < high.priority_value()


# ─────────────────────────────────────────────
# 2. Storage Tests
# ─────────────────────────────────────────────

class TestStorage:

    def test_save_and_load(self, tmp_storage):
        """Tasks saved to storage should be loadable."""
        todos = [
            Todo(id=1, title="Task A"),
            Todo(id=2, title="Task B", priority="high"),
        ]
        tmp_storage.save(todos)
        loaded = tmp_storage.load()
        assert len(loaded) == 2
        assert loaded[0].title == "Task A"
        assert loaded[1].priority == "high"

    def test_empty_storage_returns_empty_list(self, tmp_storage):
        """Loading from an empty file should return an empty list."""
        result = tmp_storage.load()
        assert result == []

    def test_clear_removes_all(self, tmp_storage):
        """clear() should result in empty storage."""
        tmp_storage.save([Todo(id=1, title="Will be cleared")])
        tmp_storage.clear()
        assert tmp_storage.load() == []

    def test_persistence_across_instances(self, tmp_path):
        """Data saved by one Storage instance should load in another."""
        filepath = str(tmp_path / "shared.json")
        s1 = Storage(filepath=filepath)
        s1.save([Todo(id=1, title="Persistent Task")])

        s2 = Storage(filepath=filepath)
        loaded = s2.load()
        assert len(loaded) == 1
        assert loaded[0].title == "Persistent Task"


# ─────────────────────────────────────────────
# 3. TodoManager — Add Task Tests
# ─────────────────────────────────────────────

class TestAddTask:

    def test_add_simple_task(self, manager):
        """Adding a task should return a Todo with an ID."""
        todo = manager.add_task("Buy groceries")
        assert todo.id    == 1
        assert todo.title == "Buy groceries"

    def test_add_task_with_all_fields(self, manager):
        """Adding a task with all fields should store them correctly."""
        todo = manager.add_task("Study Python", priority="high", category="Study", due_date="2026-12-31")
        assert todo.priority  == "high"
        assert todo.category  == "Study"
        assert todo.due_date  == "2026-12-31"

    def test_ids_are_sequential(self, manager):
        """Each added task should get a unique incrementing ID."""
        t1 = manager.add_task("Task 1")
        t2 = manager.add_task("Task 2")
        t3 = manager.add_task("Task 3")
        assert t1.id == 1
        assert t2.id == 2
        assert t3.id == 3

    def test_add_empty_title_raises(self, manager):
        """Adding a task with empty title should raise ValueError."""
        with pytest.raises(ValueError, match="empty"):
            manager.add_task("")

    def test_add_invalid_priority_raises(self, manager):
        """Adding a task with invalid priority should raise ValueError."""
        with pytest.raises(ValueError, match="Invalid priority"):
            manager.add_task("Task", priority="urgent")

    def test_add_very_long_title_raises(self, manager):
        """Title over 200 characters should raise ValueError."""
        with pytest.raises(ValueError, match="200"):
            manager.add_task("A" * 201)

    def test_add_whitespace_only_title_raises(self, manager):
        """Whitespace-only title should raise ValueError."""
        with pytest.raises(ValueError):
            manager.add_task("     ")


# ─────────────────────────────────────────────
# 4. TodoManager — Complete / Reopen Tests
# ─────────────────────────────────────────────

class TestCompleteTask:

    def test_complete_task(self, manager):
        """Completing a task should set status to completed."""
        todo = manager.add_task("Finish project")
        done = manager.complete_task(todo.id)
        assert done.is_completed() is True
        assert done.completed_at is not None

    def test_complete_nonexistent_raises(self, manager):
        """Completing a non-existent task ID should raise ValueError."""
        with pytest.raises(ValueError, match="not found"):
            manager.complete_task(999)

    def test_complete_already_completed_raises(self, manager):
        """Completing an already-completed task should raise ValueError."""
        todo = manager.add_task("Already done")
        manager.complete_task(todo.id)
        with pytest.raises(ValueError, match="already completed"):
            manager.complete_task(todo.id)

    def test_reopen_completed_task(self, manager):
        """Reopening a completed task should set it back to pending."""
        todo = manager.add_task("Reopen me")
        manager.complete_task(todo.id)
        reopened = manager.reopen_task(todo.id)
        assert reopened.is_completed() is False
        assert reopened.completed_at is None

    def test_reopen_pending_task_raises(self, manager):
        """Reopening a pending task should raise ValueError."""
        todo = manager.add_task("Still pending")
        with pytest.raises(ValueError):
            manager.reopen_task(todo.id)


# ─────────────────────────────────────────────
# 5. TodoManager — Edit Tests
# ─────────────────────────────────────────────

class TestEditTask:

    def test_edit_title(self, manager):
        """Editing title should update it."""
        todo = manager.add_task("Old title")
        updated = manager.edit_task(todo.id, title="New title")
        assert updated.title == "New title"

    def test_edit_priority(self, manager):
        """Editing priority should update it."""
        todo = manager.add_task("Task", priority="low")
        updated = manager.edit_task(todo.id, priority="high")
        assert updated.priority == "high"

    def test_edit_none_keeps_value(self, manager):
        """Passing None for a field should keep the original value."""
        todo = manager.add_task("Keep me", category="Work")
        updated = manager.edit_task(todo.id, title=None, category=None)
        assert updated.title    == "Keep me"
        assert updated.category == "Work"

    def test_edit_nonexistent_raises(self, manager):
        """Editing a non-existent task should raise ValueError."""
        with pytest.raises(ValueError, match="not found"):
            manager.edit_task(9999, title="Ghost")


# ─────────────────────────────────────────────
# 6. TodoManager — Delete Tests
# ─────────────────────────────────────────────

class TestDeleteTask:

    def test_delete_task(self, manager):
        """Deleting a task should remove it from the list."""
        todo = manager.add_task("To be deleted")
        manager.delete_task(todo.id)
        assert manager.get_by_id(todo.id) is None

    def test_delete_nonexistent_raises(self, manager):
        """Deleting a non-existent task should raise ValueError."""
        with pytest.raises(ValueError, match="not found"):
            manager.delete_task(999)

    def test_delete_completed(self, manager):
        """delete_completed() should remove all completed tasks."""
        t1 = manager.add_task("Active")
        t2 = manager.add_task("Done")
        manager.complete_task(t2.id)
        count = manager.delete_completed()
        assert count == 1
        assert manager.get_by_id(t1.id) is not None
        assert manager.get_by_id(t2.id) is None


# ─────────────────────────────────────────────
# 7. Search and Filter Tests
# ─────────────────────────────────────────────

class TestSearchAndFilter:

    def test_search_by_title_keyword(self, manager):
        """Search should find tasks containing keyword in title."""
        manager.add_task("Buy groceries")
        manager.add_task("Call the doctor")
        results = manager.search("doctor")
        assert len(results) == 1
        assert results[0].title == "Call the doctor"

    def test_search_case_insensitive(self, manager):
        """Search should be case-insensitive."""
        manager.add_task("Study Python")
        results = manager.search("PYTHON")
        assert len(results) == 1

    def test_search_empty_keyword_returns_empty(self, manager):
        """Searching with empty string should return empty list."""
        manager.add_task("Something")
        results = manager.search("")
        assert results == []

    def test_filter_by_priority(self, manager):
        """Filter by priority should return only matching tasks."""
        manager.add_task("High task", priority="high")
        manager.add_task("Low task",  priority="low")
        highs = manager.get_by_priority("high")
        assert len(highs) == 1
        assert highs[0].priority == "high"

    def test_filter_by_category(self, manager):
        """Filter by category should return only matching tasks."""
        manager.add_task("Work task",     category="Work")
        manager.add_task("Personal task", category="Personal")
        work = manager.get_by_category("Work")
        assert len(work) == 1
        assert work[0].category == "Work"


# ─────────────────────────────────────────────
# 8. Statistics Tests
# ─────────────────────────────────────────────

class TestStatistics:

    def test_stats_empty(self, manager):
        """Stats on empty manager should show all zeros."""
        stats = manager.get_stats()
        assert stats["total"]           == 0
        assert stats["pending"]         == 0
        assert stats["completed"]       == 0
        assert stats["completion_rate"] == 0.0

    def test_stats_with_tasks(self, manager):
        """Stats should correctly count pending and completed tasks."""
        manager.add_task("Task A")
        manager.add_task("Task B")
        t3 = manager.add_task("Task C")
        manager.complete_task(t3.id)

        stats = manager.get_stats()
        assert stats["total"]     == 3
        assert stats["pending"]   == 2
        assert stats["completed"] == 1
        assert stats["completion_rate"] == pytest.approx(33.3, 0.1)

    def test_stats_by_priority(self, manager):
        """Stats should correctly count tasks by priority."""
        manager.add_task("H1", priority="high")
        manager.add_task("H2", priority="high")
        manager.add_task("L1", priority="low")

        stats = manager.get_stats()
        assert stats["by_priority"]["high"] == 2
        assert stats["by_priority"]["low"]  == 1