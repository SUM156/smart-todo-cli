"""
storage.py
==========
Handles reading and writing tasks to a persistent JSON file.
This is the DATA LAYER of the application.

All disk I/O lives here — nowhere else in the app touches files.
"""

import json
import os
from typing import List
from src.todo_model import Todo
from src.logger import setup_logger

logger = setup_logger(__name__)

# Default path where tasks are saved
DEFAULT_DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),  # project root
    "data",
    "tasks.json"
)


class Storage:
    """
    Manages persistent storage of tasks in a JSON file.

    Usage:
        storage = Storage()
        tasks   = storage.load()
        storage.save(tasks)
    """

    def __init__(self, filepath: str = DEFAULT_DATA_FILE):
        """
        Args:
            filepath: Path to the JSON file used for storage.
                      Created automatically if it does not exist.
        """
        self.filepath = filepath
        self._ensure_file_exists()

    # ------------------------------------------------------------------ #
    # Public Methods
    # ------------------------------------------------------------------ #

    def load(self) -> List[Todo]:
        """
        Load all tasks from the JSON file.

        Returns:
            List of Todo objects. Empty list if file is empty or missing.
        """
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                raw = json.load(f)
                todos = [Todo.from_dict(item) for item in raw]
                logger.debug(f"Loaded {len(todos)} tasks from {self.filepath}")
                return todos
        except json.JSONDecodeError as e:
            logger.error(f"Corrupted JSON file: {e}. Starting fresh.")
            return []
        except Exception as e:
            logger.error(f"Failed to load tasks: {e}")
            return []

    def save(self, todos: List[Todo]) -> bool:
        """
        Save all tasks to the JSON file.

        Args:
            todos: List of Todo objects to persist.

        Returns:
            True on success, False on failure.
        """
        try:
            data = [todo.to_dict() for todo in todos]
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.debug(f"Saved {len(todos)} tasks to {self.filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to save tasks: {e}")
            return False

    def clear(self) -> bool:
        """
        Delete all tasks (write empty list to file).

        Returns:
            True on success.
        """
        return self.save([])

    # ------------------------------------------------------------------ #
    # Private Helpers
    # ------------------------------------------------------------------ #

    def _ensure_file_exists(self):
        """Create the data directory and file if they do not exist."""
        directory = os.path.dirname(self.filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
            logger.info(f"Created data directory: {directory}")

        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump([], f)
            logger.info(f"Created new task file: {self.filepath}")