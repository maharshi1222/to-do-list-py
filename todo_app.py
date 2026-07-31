
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.prompt import Prompt, IntPrompt
    from rich import print as rprint
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_DATA_FILE = "tasks.json"
DATETIME_FMT = "%Y-%m-%d %H:%M"
STATUS_PENDING = "Pending"
STATUS_COMPLETED = "Completed"


# ---------------------------------------------------------------------------
# TaskManager Class
# ---------------------------------------------------------------------------

class TaskManager:
    """
    Manages tasks with persistent JSON storage.
    Handles CRUD operations, search, and sorting.
    """

    def __init__(self, filepath: str = DEFAULT_DATA_FILE) -> None:
        """
        Initialize the task manager with a JSON file path.
        Creates the file (and parent dirs) if it does not exist.
        """
        self.filepath = Path(filepath)
        self._ensure_data_file()

    def _ensure_data_file(self) -> None:
        """Create the JSON data file with an empty list if it does not exist."""
        if not self.filepath.exists():
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
            self._write_json([])

    def _read_json(self) -> list:
        """Load and return the list of tasks from the JSON file."""
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def _write_json(self, tasks: list) -> None:
        """Write the task list to the JSON file."""
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)

    def _next_id(self, tasks: list) -> int:
        """Return the next unique task ID."""
        if not tasks:
            return 1
        return max(t.get("id", 0) for t in tasks) + 1

    def _timestamp(self) -> str:
        """Return current timestamp string for created_at."""
        return datetime.now().strftime(DATETIME_FMT)

    def load_tasks(self) -> list:
        """Load all tasks from storage (sorted by status: Pending first)."""
        tasks = self._read_json()
        return self.sort_tasks_by_status(tasks)

    def save_tasks(self, tasks: list) -> None:
        """Persist the given task list to the JSON file."""
        self._write_json(tasks)

    def sort_tasks_by_status(self, tasks: list) -> list:
        """Sort tasks: Pending first, then Completed. Preserve relative order within status."""
        pending = [t for t in tasks if t.get("status") == STATUS_PENDING]
        completed = [t for t in tasks if t.get("status") == STATUS_COMPLETED]
        return pending + completed

    # -----------------------------------------------------------------------
    # CRUD Operations
    # -----------------------------------------------------------------------

    def add_task(self, title: str) -> dict:
        """
        Add a new task with the given title.
        Saves immediately and returns the created task.
        """
        tasks = self._read_json()
        task = {
            "id": self._next_id(tasks),
            "title": title.strip(),
            "status": STATUS_PENDING,
            "created_at": self._timestamp(),
        }
        tasks.append(task)
        self.save_tasks(tasks)
        return task

    def get_all_tasks(self) -> list:
        """Return all tasks sorted by status."""
        return self.load_tasks()

    def get_task_by_id(self, task_id: int) -> Optional[dict]:
        """Return the task with the given id, or None if not found."""
        tasks = self._read_json()
        for t in tasks:
            if t.get("id") == task_id:
                return t
        return None

    def update_task(self, task_id: int, title: Optional[str] = None, status: Optional[str] = None) -> bool:
        """
        Update a task's title and/or status.
        Returns True if the task was found and updated, False otherwise.
        """
        tasks = self._read_json()
        for task in tasks:
            if task.get("id") == task_id:
                if title is not None:
                    task["title"] = title.strip()
                if status is not None:
                    task["status"] = status
                self.save_tasks(tasks)
                return True
        return False

    def delete_task(self, task_id: int) -> bool:
        """Remove the task with the given id. Returns True if removed, False if not found."""
        tasks = self._read_json()
        new_tasks = [t for t in tasks if t.get("id") != task_id]
        if len(new_tasks) == len(tasks):
            return False
        self.save_tasks(new_tasks)
        return True

    def mark_complete(self, task_id: int) -> bool:
        """Mark a task as Completed. Returns True if updated."""
        return self.update_task(task_id, status=STATUS_COMPLETED)

    def mark_pending(self, task_id: int) -> bool:
        """Mark a task as Pending. Returns True if updated."""
        return self.update_task(task_id, status=STATUS_PENDING)

    def toggle_status(self, task_id: int) -> bool:
        """Toggle between Pending and Completed. Returns True if updated."""
        task = self.get_task_by_id(task_id)
        if not task:
            return False
        new_status = STATUS_COMPLETED if task.get("status") == STATUS_PENDING else STATUS_PENDING
        return self.update_task(task_id, status=new_status)

    def search_tasks(self, query: str) -> list:
        """Return tasks whose title contains the query (case-insensitive), sorted by status."""
        tasks = self.load_tasks()
        q = query.strip().lower()
        if not q:
            return tasks
        matched = [t for t in tasks if q in (t.get("title") or "").lower()]
        return self.sort_tasks_by_status(matched)


# ---------------------------------------------------------------------------
# Display Helpers (Rich or fallback)
# ---------------------------------------------------------------------------

def display_tasks(tasks: list, title: str = "All Tasks") -> None:
    """Print tasks as a numbered list. Uses Rich table if available."""
    if not tasks:
        msg = "No tasks yet. Add one from the menu!"
        if RICH_AVAILABLE:
            rprint(Panel(msg, title="Empty", style="dim"))
        else:
            print(f"\n{title}: {msg}\n")
        return

    if RICH_AVAILABLE:
        table = Table(title=title, show_header=True, header_style="bold cyan")
        table.add_column("#", style="dim", width=4)
        table.add_column("ID", width=4)
        table.add_column("Title", style="bold")
        table.add_column("Status", width=10)
        table.add_column("Created", style="dim", width=16)
        for i, t in enumerate(tasks, 1):
            status = t.get("status", STATUS_PENDING)
            style = "green" if status == STATUS_COMPLETED else "yellow"
            table.add_row(
                str(i),
                str(t.get("id", "")),
                t.get("title", ""),
                f"[{style}]{status}[/]",
                t.get("created_at", ""),
            )
        console = Console()
        console.print(table)
    else:
        print(f"\n==== {title} ====\n")
        for i, t in enumerate(tasks, 1):
            status = t.get("status", STATUS_PENDING)
            print(f"  {i}. [ID {t.get('id')}] {t.get('title', '')} — {status} ({t.get('created_at', '')})")
        print()


def display_message(message: str, success: bool = True) -> None:
    """Print a short message. Green for success, red for error when using Rich."""
    if RICH_AVAILABLE:
        style = "green" if success else "red"
        rprint(f"[{style}]{message}[/]")
    else:
        print(message)


def display_menu() -> None:
    """Print the main menu. Uses Rich panel if available."""
    menu_text = """
1. View Tasks
2. Add Task
3. Edit Task
4. Mark Task Complete / Pending
5. Delete Task
6. Search Tasks
7. Exit
""".strip()
    if RICH_AVAILABLE:
        rprint(Panel(menu_text, title="[bold]TO-DO LIST[/]", border_style="cyan"))
    else:
        print("\n==== TO-DO LIST ====")
        print(menu_text)
        print()


# ---------------------------------------------------------------------------
# Input Helpers
# ---------------------------------------------------------------------------

def get_menu_choice() -> Optional[int]:
    """Read and validate menu choice (1–7). Returns None on invalid input."""
    try:
        if RICH_AVAILABLE:
            choice = IntPrompt.ask("[cyan]Choice[/]", default=1)
        else:
            choice = int(input("Choice (1-7): ").strip() or "1")
        if 1 <= choice <= 7:
            return choice
    except (ValueError, EOFError):
        pass
    display_message("Invalid choice. Please enter a number from 1 to 7.", success=False)
    return None


def get_task_id_from_user(tasks: list, prompt_msg: str = "Task number") -> Optional[int]:
    """
    Ask user for a list index (1-based), convert to task id.
    Returns None if invalid or cancelled.
    """
    if not tasks:
        return None
    try:
        if RICH_AVAILABLE:
            num = IntPrompt.ask(f"[cyan]{prompt_msg}[/] (1–{len(tasks)})")
        else:
            num = int(input(f"{prompt_msg} (1-{len(tasks)}): ").strip())
        if 1 <= num <= len(tasks):
            return tasks[num - 1].get("id")
    except (ValueError, EOFError):
        pass
    display_message("Invalid task number.", success=False)
    return None


def get_text_input(prompt: str, allow_empty: bool = False) -> Optional[str]:
    """Read a non-empty string from the user unless allow_empty is True."""
    if RICH_AVAILABLE:
        text = Prompt.ask(f"[cyan]{prompt}[/]").strip()
    else:
        text = input(f"{prompt}: ").strip()
    if not text and not allow_empty:
        display_message("Input cannot be empty.", success=False)
        return None
    return text if text else ""


# ---------------------------------------------------------------------------
# Main UI Loop
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the to-do list menu loop."""
    manager = TaskManager()
    data_dir = Path(__file__).resolve().parent
    manager.filepath = data_dir / DEFAULT_DATA_FILE

    while True:
        display_menu()
        choice = get_menu_choice()
        if choice is None:
            continue

        if choice == 7:
            display_message("Goodbye!")
            break

        if choice == 1:
            tasks = manager.get_all_tasks()
            display_tasks(tasks, "All Tasks")

        elif choice == 2:
            title = get_text_input("Task title")
            if title is not None and title:
                task = manager.add_task(title)
                display_message(f"Added task #{task['id']}: {task['title']}")

        elif choice == 3:
            tasks = manager.get_all_tasks()
            if not tasks:
                display_tasks([], "Edit Task")
                continue
            display_tasks(tasks, "Select task to edit")
            task_id = get_task_id_from_user(tasks, "Task number to edit")
            if task_id is None:
                continue
            new_title = get_text_input("New title")
            if new_title is not None and new_title:
                if manager.update_task(task_id, title=new_title):
                    display_message("Task updated.")
                else:
                    display_message("Task not found.", success=False)

        elif choice == 4:
            tasks = manager.get_all_tasks()
            if not tasks:
                display_tasks([], "Mark Task")
                continue
            display_tasks(tasks, "Select task to toggle status")
            task_id = get_task_id_from_user(tasks, "Task number")
            if task_id is None:
                continue
            if manager.toggle_status(task_id):
                task = manager.get_task_by_id(task_id)
                display_message(f"Task is now: {task.get('status', '')}")
            else:
                display_message("Task not found.", success=False)

        elif choice == 5:
            tasks = manager.get_all_tasks()
            if not tasks:
                display_tasks([], "Delete Task")
                continue
            display_tasks(tasks, "Select task to delete")
            task_id = get_task_id_from_user(tasks, "Task number to delete")
            if task_id is None:
                continue
            if manager.delete_task(task_id):
                display_message("Task deleted.")
            else:
                display_message("Task not found.", success=False)

        elif choice == 6:
            query = get_text_input("Search (title)", allow_empty=True)
            if query is not None:
                tasks = manager.search_tasks(query)
                display_tasks(tasks, "Search Results" + (f" for '{query}'" if query else ""))


if __name__ == "__main__":
    main()
