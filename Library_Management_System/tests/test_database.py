import tempfile
import unittest
from pathlib import Path
from database import LibraryDatabase

class LibraryDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = LibraryDatabase(Path(self.temp.name) / "test.db")
    def tearDown(self):
        self.temp.cleanup()
    def test_add_list_search_and_update(self):
        self.db.add_book("B01", "Python Basics", "A. Khan")
        self.assertEqual(len(self.db.list_books()), 1)
        self.assertEqual(len(self.db.list_books("Python")), 1)
        self.db.update_book("B01", "Python Advanced", "A. Khan")
        self.assertEqual(self.db.list_books()[0]["book_name"], "Python Advanced")
    def test_duplicate_id_rejected(self):
        self.db.add_book("B01", "Book One", "Author")
        with self.assertRaises(Exception):
            self.db.add_book("B01", "Book Two", "Author")
    def test_issue_and_return(self):
        self.db.add_book("B02", "Database Design", "S. Ali")
        self.db.set_issued("B02", "CARD-7")
        row = self.db.list_books()[0]
        self.assertEqual((row["status"], row["card_id"]), ("Issued", "CARD-7"))
        self.db.set_available("B02")
        row = self.db.list_books()[0]
        self.assertEqual((row["status"], row["card_id"]), ("Available", "N/A"))
    def test_delete_and_delete_all(self):
        self.db.add_book("B01", "One", "A")
        self.db.add_book("B02", "Two", "B")
        self.db.delete_book("B01")
        self.assertEqual(len(self.db.list_books()), 1)
        self.db.delete_all()
        self.assertEqual(len(self.db.list_books()), 0)

if __name__ == "__main__":
    unittest.main()
