# To-Do List CLI

A clean, modular Python command-line to-do list with persistent JSON storage.

## Requirements

- Python 3.7+

## Setup

```bash
cd "todo_list"
pip install -r requirements.txt   # optional: for colored output (Rich)
```

## Run

```bash
python todo_app.py
```

Works without installing anything; install `rich` for colored tables and panels.

## Features

- **View** all tasks (numbered, sorted: Pending first, then Completed)
- **Add** a new task
- **Edit** a task's title
- **Mark** a task Complete or Pending (toggle)
- **Delete** a task
- **Search** by title
- Tasks stored in `tasks.json` (created automatically in the script folder)
- Input validation and graceful empty-list handling

## Menu

1. View Tasks  
2. Add Task  
3. Edit Task  
4. Mark Task Complete / Pending  
5. Delete Task  
6. Search Tasks  
7. Exit  
