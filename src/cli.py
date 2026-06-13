"""
cli.py
======
The INTERFACE LAYER — handles all user input, menu navigation,
and calls the appropriate TodoManager methods.

This file only deals with:
  - Reading user input
  - Validating that input is in expected format
  - Calling the manager (business logic)
  - Passing results to display functions
"""

from src.todo_manager import TodoManager
from src.display import (
    print_banner, print_menu, print_tasks, print_task_detail,
    print_stats, print_success, print_error, print_warning,
    print_info, print_divider, colorize, Color
)
from src.logger import setup_logger

logger = setup_logger(__name__)


class CLI:
    """
    Interactive command-line interface for the To-Do Manager.

    Runs a menu loop — reads user choice and dispatches
    to the correct handler method.
    """

    def __init__(self, manager: TodoManager):
        """
        Args:
            manager: TodoManager instance (business logic layer).
        """
        self._manager = manager

    # ------------------------------------------------------------------ #
    # Main Loop
    # ------------------------------------------------------------------ #

    def run(self):
        """Start the interactive CLI loop."""
        print_banner()
        print_info(f"Loaded {len(self._manager.get_all())} task(s) from storage.")

        while True:
            print_menu()
            choice = self._get_input("  👉 Enter your choice: ").strip()

            handlers = {
                "1" : self._handle_add,
                "2" : self._handle_list,
                "3" : self._handle_complete,
                "4" : self._handle_search,
                "5" : self._handle_edit,
                "6" : self._handle_delete,
                "7" : self._handle_stats,
                "8" : self._handle_filter_priority,
                "9" : self._handle_filter_category,
                "10": self._handle_reopen,
                "11": self._handle_delete_completed,
                "0" : self._handle_exit,
            }

            handler = handlers.get(choice)
            if handler:
                try:
                    handler()
                except KeyboardInterrupt:
                    print()  # newline after ^C
                    print_warning("Action cancelled.")
            else:
                print_error("Invalid choice. Please enter a number from the menu.")

    # ------------------------------------------------------------------ #
    # Handlers — one method per menu option
    # ------------------------------------------------------------------ #

    def _handle_add(self):
        """Menu option 1: Add a new task."""
        print()
        print(colorize("  ➕  Add New Task", Color.CYAN, Color.BOLD))
        print_divider()

        # Title (required)
        title = self._get_input("  Task title: ").strip()
        if not title:
            print_error("Title is required.")
            return

        # Priority (optional, default medium)
        print(colorize("  Priority options: low / medium / high", Color.GRAY))
        priority = self._get_input("  Priority [medium]: ").strip().lower() or "medium"

        # Category (optional)
        category = self._get_input("  Category [General]: ").strip() or "General"

        # Due date (optional)
        due_date = self._get_input("  Due date (YYYY-MM-DD) or leave blank: ").strip() or None

        try:
            todo = self._manager.add_task(title, priority, category, due_date)
            print_success(f"Task #{todo.id} added: '{todo.title}'")
            print_task_detail(todo)
        except ValueError as e:
            print_error(str(e))

    def _handle_list(self):
        """Menu option 2: List all tasks."""
        print()
        print(colorize("  Sort by: id / priority / category / status", Color.GRAY))
        sort_by = self._get_input("  Sort by [id]: ").strip().lower() or "id"

        todos = self._manager.get_all(sort_by=sort_by)
        print_tasks(todos, title=f"All Tasks (sorted by {sort_by})")

    def _handle_complete(self):
        """Menu option 3: Mark a task as completed."""
        self._print_pending_summary()
        task_id = self._get_task_id("  Enter task ID to complete: ")
        if task_id is None:
            return
        try:
            todo = self._manager.complete_task(task_id)
            print_success(f"Task #{todo.id} marked as completed! 🎉")
        except ValueError as e:
            print_error(str(e))

    def _handle_search(self):
        """Menu option 4: Search tasks by keyword."""
        keyword = self._get_input("  🔍 Search keyword: ").strip()
        if not keyword:
            print_error("Please enter a search keyword.")
            return
        results = self._manager.search(keyword)
        if results:
            print_tasks(results, title=f"Search results for '{keyword}'")
        else:
            print_info(f"No tasks found matching '{keyword}'.")

    def _handle_edit(self):
        """Menu option 5: Edit an existing task."""
        self._print_all_summary()
        task_id = self._get_task_id("  Enter task ID to edit: ")
        if task_id is None:
            return

        todo = self._manager.get_by_id(task_id)
        if not todo:
            print_error(f"Task #{task_id} not found.")
            return

        print_task_detail(todo)
        print(colorize("  Leave field blank to keep current value.", Color.GRAY))

        new_title    = self._get_input(f"  New title [{todo.title[:30]}]: ").strip() or None
        new_priority = self._get_input(f"  New priority [{todo.priority}]: ").strip().lower() or None
        new_category = self._get_input(f"  New category [{todo.category}]: ").strip() or None
        new_due      = self._get_input(f"  New due date [{todo.due_date or 'none'}]: ").strip() or None

        try:
            updated = self._manager.edit_task(
                task_id,
                title    = new_title,
                priority = new_priority,
                category = new_category,
                due_date = new_due,
            )
            print_success(f"Task #{updated.id} updated successfully.")
            print_task_detail(updated)
        except ValueError as e:
            print_error(str(e))

    def _handle_delete(self):
        """Menu option 6: Delete a task permanently."""
        self._print_all_summary()
        task_id = self._get_task_id("  Enter task ID to delete: ")
        if task_id is None:
            return

        todo = self._manager.get_by_id(task_id)
        if not todo:
            print_error(f"Task #{task_id} not found.")
            return

        print_warning(f"You are about to delete: '{todo.title}'")
        confirm = self._get_input("  Type 'yes' to confirm: ").strip().lower()
        if confirm != "yes":
            print_info("Delete cancelled.")
            return

        try:
            deleted = self._manager.delete_task(task_id)
            print_success(f"Task #{deleted.id} deleted.")
        except ValueError as e:
            print_error(str(e))

    def _handle_stats(self):
        """Menu option 7: Show statistics."""
        stats = self._manager.get_stats()
        print_stats(stats)

    def _handle_filter_priority(self):
        """Menu option 8: Filter tasks by priority."""
        print(colorize("  Priorities: low / medium / high", Color.GRAY))
        priority = self._get_input("  Enter priority: ").strip().lower()
        todos = self._manager.get_by_priority(priority)
        print_tasks(todos, title=f"Tasks with priority: {priority}")

    def _handle_filter_category(self):
        """Menu option 9: Filter tasks by category."""
        categories = self._manager.get_categories()
        if categories:
            print(colorize(f"  Available categories: {', '.join(categories)}", Color.GRAY))
        category = self._get_input("  Enter category: ").strip()
        todos = self._manager.get_by_category(category)
        print_tasks(todos, title=f"Tasks in category: '{category}'")

    def _handle_reopen(self):
        """Menu option 10: Reopen a completed task."""
        completed = self._manager.get_completed()
        if not completed:
            print_info("No completed tasks to reopen.")
            return
        print_tasks(completed, title="Completed Tasks")
        task_id = self._get_task_id("  Enter task ID to reopen: ")
        if task_id is None:
            return
        try:
            todo = self._manager.reopen_task(task_id)
            print_success(f"Task #{todo.id} reopened.")
        except ValueError as e:
            print_error(str(e))

    def _handle_delete_completed(self):
        """Menu option 11: Delete all completed tasks."""
        completed_count = len(self._manager.get_completed())
        if completed_count == 0:
            print_info("No completed tasks to delete.")
            return
        print_warning(f"This will delete {completed_count} completed task(s).")
        confirm = self._get_input("  Type 'yes' to confirm: ").strip().lower()
        if confirm != "yes":
            print_info("Cancelled.")
            return
        count = self._manager.delete_completed()
        print_success(f"Deleted {count} completed task(s).")

    def _handle_exit(self):
        """Menu option 0: Exit the application."""
        print()
        print(colorize("  👋  Thank you for using Smart To-Do Manager!", Color.CYAN, Color.BOLD))
        print(colorize("  📁  Your tasks are saved. See you tomorrow! 🚀\n", Color.GRAY))
        raise SystemExit(0)

    # ------------------------------------------------------------------ #
    # Input Helpers
    # ------------------------------------------------------------------ #

    def _get_input(self, prompt: str) -> str:
        """
        Safely read a line of user input.
        Returns empty string on EOF instead of crashing.
        """
        try:
            return input(prompt)
        except EOFError:
            return ""

    def _get_task_id(self, prompt: str):
        """
        Prompt for an integer task ID.

        Returns:
            Integer task ID, or None if input was invalid.
        """
        raw = self._get_input(prompt).strip()
        if not raw:
            print_error("No ID entered.")
            return None
        if not raw.isdigit():
            print_error(f"'{raw}' is not a valid ID. Please enter a number.")
            return None
        return int(raw)

    def _print_pending_summary(self):
        """Print a short list of pending tasks as a quick reference."""
        pending = self._manager.get_pending()
        if pending:
            print_tasks(pending, title="Pending Tasks")
        else:
            print_info("No pending tasks.")

    def _print_all_summary(self):
        """Print a short list of all tasks as a quick reference."""
        todos = self._manager.get_all()
        if todos:
            print_tasks(todos, title="All Tasks")
        else:
            print_info("No tasks yet.")