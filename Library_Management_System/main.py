"""Desktop Library Management System built with Tkinter and SQLite."""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from database import LibraryDatabase

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("1080x650")
        self.root.minsize(900, 560)
        self.db = LibraryDatabase()
        self.selected_id = None
        self._build_ui()
        self.refresh_table()

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground="#17324d")
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="LIBRARY MANAGEMENT SYSTEM", style="Title.TLabel").pack(anchor="w", pady=(0, 14))

        form = ttk.LabelFrame(outer, text="Book details", padding=14)
        form.pack(fill="x", pady=(0, 12))
        self.book_id = tk.StringVar()
        self.book_name = tk.StringVar()
        self.author_name = tk.StringVar()
        for col, label, var in [(0, "Book ID", self.book_id), (1, "Book name", self.book_name), (2, "Author", self.author_name)]:
            ttk.Label(form, text=label).grid(row=0, column=col, sticky="w", padx=6, pady=(0, 5))
            ttk.Entry(form, textvariable=var, width=32).grid(row=1, column=col, sticky="ew", padx=6)
            form.columnconfigure(col, weight=1)
        actions = ttk.Frame(form)
        actions.grid(row=1, column=3, padx=8, sticky="e")
        ttk.Button(actions, text="Add book", command=self.add_book).pack(side="left", padx=3)
        ttk.Button(actions, text="Update", command=self.update_book).pack(side="left", padx=3)
        ttk.Button(actions, text="Clear", command=self.clear_form).pack(side="left", padx=3)

        toolbar = ttk.Frame(outer)
        toolbar.pack(fill="x", pady=(0, 8))
        ttk.Label(toolbar, text="Search inventory:").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=34)
        search_entry.pack(side="left", padx=8)
        search_entry.bind("<KeyRelease>", lambda _event: self.refresh_table())
        ttk.Button(toolbar, text="Issue / return", command=self.toggle_status).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Delete selected", command=self.delete_book).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Delete all", command=self.delete_all).pack(side="left", padx=4)
        ttk.Button(toolbar, text="Refresh", command=self.refresh_table).pack(side="right")

        table_frame = ttk.Frame(outer)
        table_frame.pack(fill="both", expand=True)
        columns = ("book_id", "book_name", "author_name", "status", "card_id")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        headings = [("book_id", "Book ID", 110), ("book_name", "Book name", 280),
                    ("author_name", "Author", 220), ("status", "Status", 120), ("card_id", "Issuer card ID", 150)]
        for key, title, width in headings:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor="w")
        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.status_label = ttk.Label(outer, text="Ready", foreground="#526477")
        self.status_label.pack(anchor="w", pady=(8, 0))

    def _validated_details(self):
        book_id = self.book_id.get().strip()
        name = self.book_name.get().strip()
        author = self.author_name.get().strip()
        if not all((book_id, name, author)):
            messagebox.showwarning("Missing information", "Enter the book ID, book name and author.")
            return None
        return book_id, name, author

    def add_book(self):
        details = self._validated_details()
        if not details:
            return
        try:
            self.db.add_book(*details)
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate book ID", "A book with this ID already exists.")
            return
        self.refresh_table(); self.clear_form()
        self.status_label.config(text=f"Added: {details[1]}")
        messagebox.showinfo("Book added", "The book was added to the inventory.")

    def update_book(self):
        if not self.selected_id:
            messagebox.showwarning("Select a book", "Select a book from the inventory first.")
            return
        details = self._validated_details()
        if not details:
            return
        if details[0] != self.selected_id:
            messagebox.showwarning("Book ID locked", "The book ID cannot be changed. Select the original record and edit its details.")
            return
        try:
            self.db.update_book(*details)
        except (sqlite3.Error, ValueError) as exc:
            messagebox.showerror("Update failed", str(exc)); return
        self.refresh_table(); self.clear_form()
        self.status_label.config(text=f"Updated: {details[1]}")

    def delete_book(self):
        book_id = self._selected_id()
        if not book_id: return
        if messagebox.askyesno("Confirm deletion", "Delete the selected book record?"):
            try: self.db.delete_book(book_id)
            except (sqlite3.Error, ValueError) as exc: messagebox.showerror("Delete failed", str(exc)); return
            self.refresh_table(); self.clear_form()

    def delete_all(self):
        if messagebox.askyesno("Confirm inventory deletion", "Delete every book record? This cannot be undone."):
            self.db.delete_all(); self.refresh_table(); self.clear_form()

    def toggle_status(self):
        book_id = self._selected_id()
        if not book_id: return
        values = self.tree.item(self.tree.selection()[0], "values")
        status = values[3]
        try:
            if status == "Available":
                card_id = simpledialog.askstring("Issue book", "Enter the borrower's card ID:", parent=self.root)
                if card_id is None: return
                if not card_id.strip():
                    messagebox.showwarning("Invalid card ID", "Card ID cannot be empty."); return
                self.db.set_issued(book_id, card_id)
            else:
                if not messagebox.askyesno("Confirm return", "Has this book been returned?"): return
                self.db.set_available(book_id)
        except (sqlite3.Error, ValueError) as exc:
            messagebox.showerror("Status change failed", str(exc)); return
        self.refresh_table(); self.status_label.config(text="Book status updated.")

    def _selected_id(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Select a book", "Select a book from the inventory first.")
            return None
        return self.tree.item(selection[0], "values")[0]

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection: return
        values = self.tree.item(selection[0], "values")
        self.selected_id = values[0]
        self.book_id.set(values[0]); self.book_name.set(values[1]); self.author_name.set(values[2])

    def clear_form(self):
        self.selected_id = None
        self.book_id.set(""); self.book_name.set(""); self.author_name.set("")
        for item in self.tree.selection(): self.tree.selection_remove(item)

    def refresh_table(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        rows = self.db.list_books(self.search_var.get())
        for row in rows:
            self.tree.insert("", "end", values=(row["book_id"], row["book_name"], row["author_name"], row["status"], row["card_id"]))
        self.status_label.config(text=f"{len(rows)} book record(s) shown")

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
