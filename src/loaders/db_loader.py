"""Database loader stub for multi-system-timeline-aligner."""

import sqlite3
from pathlib import Path
from typing import List, Optional

from src.models import HISOrder, NursingRecord, BillingRecord


class DBLoader:
    """Database loader stub (mock implementation with SQLite support)."""

    def __init__(self, db_path: Optional[str] = None):
        """Initialize DBLoader.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None

    def connect(self) -> None:
        """Establish database connection."""
        if self.db_path:
            self.conn = sqlite3.connect(self.db_path)
        else:
            raise ValueError("db_path not specified")

    def close(self) -> None:
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None

    def query(self, sql: str, params: tuple = ()) -> List[dict]:
        """Execute SQL query and return results as list of dicts.

        Args:
            sql: SQL query string
            params: Query parameters

        Returns:
            List of row dictionaries
        """
        if not self.conn:
            self.connect()
        cursor = self.conn.cursor()
        cursor.execute(sql, params)
        columns = [desc[0] for desc in cursor.description]
        results = []
        for row in cursor.fetchall():
            results.append(dict(zip(columns, row)))
        return results

    def load_his_orders(self) -> List[HISOrder]:
        """Load HIS orders from database.

        Returns:
            List of HISOrder instances
        """
        rows = self.query("SELECT * FROM his_orders")
        return [HISOrder.from_dict(row) for row in rows]

    def load_nursing_records(self) -> List[NursingRecord]:
        """Load nursing records from database.

        Returns:
            List of NursingRecord instances
        """
        rows = self.query("SELECT * FROM nursing_records")
        return [NursingRecord.from_dict(row) for row in rows]

    def load_billing_records(self) -> List[BillingRecord]:
        """Load billing records from database.

        Returns:
            List of BillingRecord instances
        """
        rows = self.query("SELECT * FROM billing_records")
        return [BillingRecord.from_dict(row) for row in rows]

    def setup_sample_db(self, db_path: str) -> None:
        """Create sample database with test data.

        Args:
            db_path: Path where to create the sample database
        """
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Create tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS his_orders (
                order_id TEXT, patient_id TEXT, admission_id TEXT,
                order_time TEXT, order_type TEXT, drug_name TEXT,
                dosage REAL, unit TEXT, doctor TEXT, dept TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS nursing_records (
                record_id TEXT, patient_id TEXT, admission_id TEXT,
                record_time TEXT, action_type TEXT, description TEXT,
                nurse TEXT, dept TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS billing_records (
                charge_id TEXT, patient_id TEXT, admission_id TEXT,
                charge_time TEXT, item_code TEXT, item_name TEXT,
                quantity REAL, unit_price REAL, amount REAL,
                operator TEXT, dept TEXT
            )
        """)
        conn.commit()
        conn.close()
        self.db_path = db_path