from pathlib import Path
from app_model.records import load_csv
"""
manager.py - Object-oriented wrapper around SQLite database operations.
"""

from app_model.db import DB_PATH, connect_database
from app_model.records import (
    add_record,
    count_records,
    delete_record,
    get_all_records,
    search_records,
    update_record,
)
from app_model.schema import create_user_table


class DatabaseManager:
    """Manages a SQLite connection and CRUD operations for the records table."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.conn = connect_database(db_path)
        create_user_table(self.conn)
        cur = self.conn.cursor()
        cur.execute('PRAGMA table_info(records)')
        if Path(self.db_path).resolve() == Path(DB_PATH).resolve() and not cur.fetchall():
            csv_p = Path(__file__).resolve().parent.parent / 'DATA' / 'raw.csv'
            if csv_p.exists():
                load_csv(self.conn, csv_p)

    def count(self):
        """Return total number of rows in the records table."""
        return count_records(self.conn)

    def get_records(self):
        """Return all rows from the records table as a DataFrame."""
        return get_all_records(self.conn)

    def search(self, column, text):
        """Return rows where a column matches the search text."""
        return search_records(self.conn, column, text)

    def add(self, values):
        """Insert a new record dictionary into the database."""
        add_record(self.conn, values)

    def update(self, row_id, column, value):
        """Update a single column value for the given row_id."""
        return update_record(self.conn, row_id, column, value)

    def delete(self, row_id):
        """Delete the row with the given row_id."""
        return delete_record(self.conn, row_id)

    def close(self):
        """Close the SQLite database connection."""
        self.conn.close()
