"""
Smart CLI To-Do Manager
=======================
Author      : AI Student Portfolio Project
Day         : 1 of 60
Description : A production-ready command-line To-Do manager
              with priorities, categories, and persistent JSON storage.
"""

import sys
from src.todo_manager import TodoManager
from src.cli import CLI
from src.logger import setup_logger

logger = setup_logger(__name__)


def main():
    """Main entry point for the Smart CLI To-Do Manager."""
    try:
        manager = TodoManager()
        cli = CLI(manager)
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye! Your tasks are saved.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"\n❌ Something went wrong: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()