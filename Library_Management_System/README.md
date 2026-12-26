# Library Management System

A desktop-based Library Management System built with **Python**, **Tkinter** and **SQLite**. It provides a graphical interface for maintaining a small book inventory and tracking book issue/return status.

## Features
- Add, view and update book records
- Delete an individual record or clear the inventory
- Search by book ID, book name or author
- Issue books using a borrower card ID and record returns
- Validate required fields and prevent duplicate book IDs
- Store records persistently in a local SQLite database

## Requirements
- Python 3.9 or newer
- Tkinter (included with most standard Python installations)
- SQLite (included with Python)

No third-party Python packages are required.

## Run the application
1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:

   ```bash
   python main.py
   ```

The application creates `library.db` in the project folder automatically on first launch.

## Run the database tests

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
Library_Management_System/
├── main.py              # Tkinter desktop interface and application actions
├── database.py          # SQLite database operations
├── tests/
│   └── test_database.py # Automated tests for database operations
├── README.md
└── .gitignore
```

## Scope and limitations
This is an academic desktop application intended for learning and demonstration. It uses a local SQLite database and does not include user authentication, network/multi-user access, barcode scanning, or cloud synchronisation. The automated tests cover the database layer; the graphical interface should also be manually checked on a desktop with Tkinter available.
