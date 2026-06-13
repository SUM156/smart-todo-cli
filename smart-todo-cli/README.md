# ✅ Smart CLI To-Do Manager

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Day](https://img.shields.io/badge/Portfolio-Day%201%20of%2060-orange?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-30%2B%20Passing-brightgreen?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Complete-success?style=for-the-badge)

> A production-ready command-line To-Do manager built in Python.
> Manage tasks with priorities, categories, search, and persistent JSON storage.

---

## 🎯 Problem It Solves

Most people track tasks in messy notes apps or forget them entirely.
This CLI tool gives developers and students a **fast, keyboard-driven**
task manager that lives right in the terminal — no GUI, no distractions.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| ➕ **Add Tasks** | Create tasks with title, priority, category, and due date |
| 📋 **List & Sort** | View all tasks sorted by ID, priority, category, or status |
| ✅ **Complete Tasks** | Mark tasks done with timestamp tracking |
| 🔍 **Search** | Find tasks by keyword in title or category |
| ✏️ **Edit Tasks** | Update any field of an existing task |
| 🗑️ **Delete Tasks** | Remove individual tasks or batch-delete completed ones |
| 📊 **Statistics** | Visual progress bar with completion rate |
| 🏷️ **Filter** | Filter tasks by priority level or category |
| 🔄 **Reopen Tasks** | Change completed tasks back to pending |
| 💾 **Auto-Save** | Every action saves instantly to JSON — no data loss |

---

## 🏗️ Architecture

```
User Input (Terminal)
        ↓
   CLI Layer (cli.py)          ← Reads input, shows menus
        ↓
Business Logic (todo_manager.py) ← Validates and processes tasks
        ↓
   Data Model (todo_model.py)  ← Todo object structure
        ↓
  Storage Layer (storage.py)   ← Reads/writes tasks.json
        ↓
   data/tasks.json             ← Persistent JSON storage
```

---

## 📁 Project Structure

```
smart-todo-cli/
│
├── 📁 src/
│   ├── __init__.py        # Package marker
│   ├── todo_model.py      # Todo dataclass definition
│   ├── storage.py         # JSON file read/write operations
│   ├── todo_manager.py    # Core business logic (CRUD + search)
│   ├── display.py         # Terminal colors and formatting
│   ├── cli.py             # Menu system and user interaction
│   └── logger.py          # Application logging setup
│
├── 📁 tests/
│   ├── __init__.py
│   └── test_todo.py       # 30+ unit tests (pytest)
│
├── 📁 data/
│   └── tasks.json         # Persistent task storage
│
├── main.py                # Application entry point
├── requirements.txt       # Python dependencies
├── setup.py               # Package configuration
├── pytest.ini             # Test configuration
├── .gitignore             # Git ignore rules
├── GUIDE.txt              # Complete beginner setup guide
└── README.md              # This file
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.9 or higher
- Git (for cloning)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/smart-todo-cli.git
cd smart-todo-cli

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the app!
python main.py
```

---

## 🎮 Usage

```bash
# Run the application
python main.py
```

You will see the interactive menu:

```
╔══════════════════════════════════════════════╗
║      ✅  Smart CLI To-Do Manager  ✅          ║
║      Day 1 of 60 · Python Portfolio           ║
╚══════════════════════════════════════════════╝

  📌 MAIN MENU
  ────────────────────────────────────────────────────
  [ 1]  📝  Add New Task
  [ 2]  📋  List All Tasks
  [ 3]  ✅  Complete a Task
  [ 4]  🔍  Search Tasks
  [ 5]  ✏️   Edit a Task
  [ 6]  🗑️   Delete a Task
  [ 7]  📊  View Statistics
  [ 8]  🔽  Filter by Priority
  [ 9]  🏷️   Filter by Category
  [10]  🔄  Reopen a Task
  [11]  🧹  Delete All Completed
  [ 0]  👋  Exit
```

### Example Workflow

```bash
# Add a task
👉 Enter choice: 1
Task title: Study Python decorators
Priority [medium]: high
Category [General]: Study
Due date: 2026-06-15

✅ Task #1 added: 'Study Python decorators'

# View all tasks
👉 Enter choice: 2
#1   Study Python decorators   🔴 High   Study   ⏳ Pending   2026-06-15

# Mark complete
👉 Enter choice: 3
Enter task ID to complete: 1
✅ Task #1 marked as completed! 🎉
```

---

## 🧪 Running Tests

```bash
# Run all tests with verbose output
python -m pytest tests/ -v

# Run with coverage report
python -m pytest tests/ -v --cov=src

# Expected output:
# test_todo.py::TestTodoModel::test_todo_creation PASSED
# test_todo.py::TestStorage::test_save_and_load PASSED
# ...
# ====== 30 passed in 0.5s ======
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.9+** | Core language |
| **dataclasses** | Clean data model definition |
| **json** | Persistent task storage |
| **argparse / input()** | User interaction |
| **colorama** | Cross-platform terminal colors |
| **logging** | Application activity tracking |
| **pytest** | Unit testing framework |
| **pathlib / os** | File system operations |

---

## 🔮 Future Improvements

- [ ] Web UI with Flask or FastAPI
- [ ] Due date reminders via desktop notifications
- [ ] Task sharing via export to CSV/PDF
- [ ] Recurring tasks (daily/weekly)
- [ ] Tags and sub-tasks support
- [ ] Cloud sync via Google Drive API
- [ ] CLI arguments (non-interactive mode)
- [ ] Undo/redo functionality

---

## 📊 Project Scores

| Metric | Score |
|--------|-------|
| Portfolio Value | ⭐⭐⭐⭐⭐⭐⭐ 7/10 |
| Recruiter Interest | ⭐⭐⭐⭐⭐⭐ 6/10 |
| Learning Value | ⭐⭐⭐⭐⭐⭐⭐⭐⭐ 9/10 |
| Code Quality | ⭐⭐⭐⭐⭐⭐⭐⭐ 8/10 |

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m "Add amazing feature"`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.
Feel free to use it in your own portfolio!

---

## 👨‍💻 Author

**Your Name**
- GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/your-profile)

---

## 🚀 Part of 60-Day Python AI Portfolio Challenge

This is **Day 1 of 60** in my journey to build a world-class
Python and AI portfolio. Follow along on GitHub!

> *"The best way to learn is to build. Every day. No excuses."*