"""
test_app.py - Automated unit tests for authentication, CRUD, and SQL injection checks.
"""

import tempfile
import unittest
from pathlib import Path

from app_model.manager import DatabaseManager
from app_model.users import get_user, login_user, register_user


class TestCourseworkApp(unittest.TestCase):
    """Test suite covering user auth, DatabaseManager CRUD, and input validation."""

    def setUp(self):
        """Create a fresh temporary SQLite database before each test."""
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        temp_file.close()
        self.temp_path = Path(temp_file.name)
        self.db = DatabaseManager(db_path=self.temp_path)
        self.db.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                country TEXT,
                continent TEXT,
                cases INTEGER,
                deaths INTEGER,
                recovered INTEGER,
                active INTEGER,
                population INTEGER
            )
            """
        )
        self.db.conn.commit()

    def tearDown(self):
        """Close the database and remove the temporary file after each test."""
        self.db.close()
        if self.temp_path.exists():
            self.temp_path.unlink()

    def test_01_register_new_user_success(self):
        ok, _ = register_user(self.db.conn, "alice", "StrongPass123")
        self.assertTrue(ok)
        user = get_user(self.db.conn, "alice")
        self.assertIsNotNone(user)
        # Stored password must be a bcrypt hash, never plain text
        self.assertNotEqual(user[2], "StrongPass123")
        self.assertTrue(str(user[2]).startswith("$2"))

    def test_02_register_short_password_fails(self):
        ok, _ = register_user(self.db.conn, "bob", "1234")
        self.assertFalse(ok)

    def test_03_register_duplicate_username_fails(self):
        register_user(self.db.conn, "alice", "StrongPass123")
        ok, _ = register_user(self.db.conn, "alice", "AnotherPass456")
        self.assertFalse(ok)

    def test_04_login_valid_credentials_succeeds(self):
        register_user(self.db.conn, "alice", "StrongPass123")
        ok, _ = login_user(self.db.conn, "alice", "StrongPass123")
        self.assertTrue(ok)

    def test_05_login_wrong_password_fails(self):
        register_user(self.db.conn, "alice", "StrongPass123")
        ok, _ = login_user(self.db.conn, "alice", "WrongPassword")
        self.assertFalse(ok)

    def test_06_login_unknown_user_fails(self):
        ok, _ = login_user(self.db.conn, "nonexistent_user", "StrongPass123")
        self.assertFalse(ok)

    def test_07_database_manager_add_and_count(self):
        self.db.add({
            "country": "Testland",
            "continent": "Europe",
            "cases": 100,
            "deaths": 5,
            "recovered": 90,
            "active": 5,
            "population": 50000,
        })
        self.assertEqual(self.db.count(), 1)
        df = self.db.get_records()
        self.assertEqual(df.iloc[0]["country"], "Testland")

    def test_08_database_manager_update_record(self):
        self.db.add({
            "country": "Testland",
            "continent": "Europe",
            "cases": 100,
            "deaths": 5,
            "recovered": 90,
            "active": 5,
            "population": 50000,
        })
        row_id = int(self.db.get_records().iloc[0]["id"])
        self.db.update(row_id, "cases", 500)
        updated_df = self.db.get_records()
        self.assertEqual(int(updated_df.iloc[0]["cases"]), 500)

    def test_09_database_manager_delete_record(self):
        self.db.add({
            "country": "Testland",
            "continent": "Europe",
            "cases": 100,
            "deaths": 5,
            "recovered": 90,
            "active": 5,
            "population": 50000,
        })
        row_id = int(self.db.get_records().iloc[0]["id"])
        self.db.delete(row_id)
        self.assertEqual(self.db.count(), 0)

    def test_10_invalid_column_rejected(self):
        with self.assertRaises(ValueError):
            self.db.search("cases; DROP TABLE records;--", "100")


if __name__ == "__main__":
    unittest.main()
