"""
display.py
==========
Handles ALL terminal output — colors, tables, banners.

This is the PRESENTATION LAYER.
No print() calls should exist outside this file.

Uses ANSI escape codes (works on Linux/macOS/Windows 10+).
Falls back gracefully if colors are not supported.
"""

import os
import sys
from typing import List
from src.todo_model import Todo


# ─────────────────────────────────────────────
# ANSI Color Codes
# ─────────────────────────────────────────────
class Color:
    """ANSI terminal color constants."""
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"

    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    GRAY    = "\033[90m"

    BG_GREEN  = "\033[42m"
    BG_RED    = "\033[41m"
    BG_BLUE   = "\033[44m"
    BG_YELLOW = "\033[43m"


def _supports_color() -> bool:
    """Check if the terminal supports ANSI colors."""
    if os.environ.get("NO_COLOR"):
        return False
    if sys.platform == "win32":
        # Windows 10+ supports ANSI in cmd/PowerShell
        return os.environ.get("TERM_PROGRAM") is not None or True
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


USE_COLOR = _supports_color()


def colorize(text: str, *codes: str) -> str:
    """Wrap text in ANSI codes if color is supported."""
    if not USE_COLOR or not codes:
        return text
    return "".join(codes) + text + Color.RESET


# ─────────────────────────────────────────────
# Display Functions
# ─────────────────────────────────────────────

def print_banner():
    """Print the app's welcome banner."""
    banner = """
╔══════════════════════════════════════════════╗
║      ✅  Smart CLI To-Do Manager  ✅          ║
║      Day 1 of 60 · Python Portfolio           ║
╚══════════════════════════════════════════════╝
"""
    print(colorize(banner, Color.CYAN, Color.BOLD))


def print_success(message: str):
    """Print a green success message."""
    print(colorize(f"\n  ✅  {message}", Color.GREEN, Color.BOLD))


def print_error(message: str):
    """Print a red error message."""
    print(colorize(f"\n  ❌  {message}", Color.RED, Color.BOLD))


def print_warning(message: str):
    """Print a yellow warning message."""
    print(colorize(f"\n  ⚠️   {message}", Color.YELLOW))


def print_info(message: str):
    """Print a blue informational message."""
    print(colorize(f"\n  ℹ️   {message}", Color.BLUE))


def print_divider(char: str = "─", width: int = 52):
    """Print a horizontal divider line."""
    print(colorize(char * width, Color.GRAY))


def print_tasks(todos: List[Todo], title: str = "Tasks"):
    """
    Print a formatted table of tasks.

    Args:
        todos : List of Todo objects to display.
        title : Header text above the table.
    """
    print()
    print(colorize(f"  📋  {title}", Color.CYAN, Color.BOLD))
    print_divider()

    if not todos:
        print(colorize("  No tasks found.\n", Color.GRAY))
        return

    # Column header
    header = f"  {'ID':<4}  {'Title':<30}  {'Priority':<12}  {'Category':<12}  {'Status':<10}  {'Due':<12}"
    print(colorize(header, Color.BOLD))
    print_divider()

    for todo in todos:
        # Choose row color based on status and priority
        if todo.is_completed():
            row_color = Color.GRAY
            status_str = colorize("✅ Done", Color.GREEN)
        else:
            row_color = Color.WHITE
            status_str = colorize("⏳ Pending", Color.YELLOW)

        # Priority color
        priority_colors = {
            "high"  : Color.RED,
            "medium": Color.YELLOW,
            "low"   : Color.GREEN,
        }
        p_color = priority_colors.get(todo.priority, Color.WHITE)
        priority_str = colorize(todo.priority_label(), p_color)

        # Due date
        due_str = todo.due_date if todo.due_date else colorize("—", Color.GRAY)

        # Title (truncate if too long)
        title_str = todo.title[:28] + ".." if len(todo.title) > 30 else todo.title

        # Build row
        id_str = colorize(f"#{todo.id:<3}", Color.CYAN)
        cat_str = colorize(todo.category[:12], Color.MAGENTA)

        row = f"  {id_str}  {title_str:<30}  {priority_str:<20}  {cat_str:<20}  {status_str:<18}  {due_str}"
        print(colorize(row, row_color) if todo.is_completed() else row)

    print_divider()
    print(colorize(f"  Total: {len(todos)} task(s)\n", Color.GRAY))


def print_task_detail(todo: Todo):
    """Print full details of a single task."""
    print()
    print(colorize("  📌 Task Detail", Color.CYAN, Color.BOLD))
    print_divider()
    print(f"  {colorize('ID       :', Color.GRAY)} {colorize(str(todo.id), Color.CYAN)}")
    print(f"  {colorize('Title    :', Color.GRAY)} {colorize(todo.title, Color.WHITE, Color.BOLD)}")
    print(f"  {colorize('Priority :', Color.GRAY)} {todo.priority_label()}")
    print(f"  {colorize('Category :', Color.GRAY)} {colorize(todo.category, Color.MAGENTA)}")
    print(f"  {colorize('Status   :', Color.GRAY)} {'✅ Completed' if todo.is_completed() else '⏳ Pending'}")
    print(f"  {colorize('Created  :', Color.GRAY)} {todo.created_at[:19].replace('T', ' ')}")
    if todo.completed_at:
        print(f"  {colorize('Completed:', Color.GRAY)} {todo.completed_at[:19].replace('T', ' ')}")
    if todo.due_date:
        print(f"  {colorize('Due Date :', Color.GRAY)} {colorize(todo.due_date, Color.YELLOW)}")
    print_divider()


def print_stats(stats: dict):
    """Print a summary statistics panel."""
    print()
    print(colorize("  📊  Statistics", Color.CYAN, Color.BOLD))
    print_divider()

    total    = stats["total"]
    pending  = stats["pending"]
    done     = stats["completed"]
    rate     = stats["completion_rate"]

    # Progress bar
    bar_len   = 30
    filled    = int(bar_len * rate / 100) if total > 0 else 0
    bar       = "█" * filled + "░" * (bar_len - filled)
    bar_str   = colorize(bar[:filled], Color.GREEN) + colorize(bar[filled:], Color.GRAY)

    print(f"  {colorize('Total    :', Color.GRAY)} {colorize(str(total), Color.WHITE, Color.BOLD)}")
    print(f"  {colorize('Pending  :', Color.GRAY)} {colorize(str(pending), Color.YELLOW)}")
    print(f"  {colorize('Completed:', Color.GRAY)} {colorize(str(done), Color.GREEN)}")
    print(f"  {colorize('Progress :', Color.GRAY)} [{bar_str}] {colorize(f'{rate}%', Color.CYAN)}")
    print()

    # By priority
    print(f"  {colorize('By Priority:', Color.GRAY)}")
    for p, count in stats["by_priority"].items():
        print(f"    {colorize(f'{p.capitalize():<8}', Color.WHITE)} : {count}")

    # By category
    print(f"\n  {colorize('By Category:', Color.GRAY)}")
    for cat, count in stats["by_category"].items():
        print(f"    {colorize(f'{cat[:15]:<15}', Color.MAGENTA)} : {count}")

    print_divider()


def print_menu():
    """Print the main menu."""
    print()
    print(colorize("  📌 MAIN MENU", Color.CYAN, Color.BOLD))
    print_divider()
    options = [
        ("1", "📝", "Add New Task"),
        ("2", "📋", "List All Tasks"),
        ("3", "✅", "Complete a Task"),
        ("4", "🔍", "Search Tasks"),
        ("5", "✏️ ", "Edit a Task"),
        ("6", "🗑️ ", "Delete a Task"),
        ("7", "📊", "View Statistics"),
        ("8", "🔽", "Filter by Priority"),
        ("9", "🏷️ ", "Filter by Category"),
        ("10","🔄", "Reopen a Task"),
        ("11","🧹", "Delete All Completed"),
        ("0", "👋", "Exit"),
    ]
    for num, icon, label in options:
        num_str = colorize(f"  [{num:>2}]", Color.CYAN)
        print(f"{num_str}  {icon}  {label}")
    print_divider()