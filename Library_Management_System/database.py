"""SQLite data layer for the Library Management System."""
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).with_name("library.db")

class LibraryDatabase:
    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self):
        with self.connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS books (
                book_id TEXT PRIMARY KEY,
                book_name TEXT NOT NULL,
                author_name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Available' CHECK(status IN ('Available','Issued')),
                card_id TEXT NOT NULL DEFAULT 'N/A',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")

    def add_book(self, book_id, book_name, author_name):
        with self.connect() as con:
            con.execute("INSERT INTO books(book_id, book_name, author_name) VALUES (?, ?, ?)",
                        (book_id.strip(), book_name.strip(), author_name.strip()))

    def update_book(self, book_id, book_name, author_name):
        with self.connect() as con:
            cur = con.execute("UPDATE books SET book_name=?, author_name=? WHERE book_id=?",
                              (book_name.strip(), author_name.strip(), book_id.strip()))
            if cur.rowcount == 0:
                raise ValueError("Book record was not found.")

    def delete_book(self, book_id):
        with self.connect() as con:
            cur = con.execute("DELETE FROM books WHERE book_id=?", (book_id,))
            if cur.rowcount == 0:
                raise ValueError("Book record was not found.")

    def delete_all(self):
        with self.connect() as con:
            con.execute("DELETE FROM books")

    def set_issued(self, book_id, card_id):
        with self.connect() as con:
            cur = con.execute("UPDATE books SET status='Issued', card_id=? WHERE book_id=? AND status='Available'",
                              (card_id.strip(), book_id))
            if cur.rowcount == 0:
                raise ValueError("Book is not available or the record no longer exists.")

    def set_available(self, book_id):
        with self.connect() as con:
            cur = con.execute("UPDATE books SET status='Available', card_id='N/A' WHERE book_id=? AND status='Issued'",
                              (book_id,))
            if cur.rowcount == 0:
                raise ValueError("Book is not issued or the record no longer exists.")

    def list_books(self, search=""):
        term = f"%{search.strip()}%"
        with self.connect() as con:
            rows = con.execute("""SELECT book_id, book_name, author_name, status, card_id
                FROM books WHERE book_id LIKE ? OR book_name LIKE ? OR author_name LIKE ?
                ORDER BY book_name COLLATE NOCASE""", (term, term, term)).fetchall()
            return [dict(row) for row in rows]
