"""
Database Connection Manager for SQLite.
Ensures durable offline transactions, WAL (Write-Ahead Logging) journal mode,
busy timeouts, foreign key enforcement, and safe thread/process handling.
"""

import sqlite3
import os
from pathlib import Path
from contextlib import contextmanager
from typing import Generator, Any
from ..core.config import DEFAULT_DB_PATH, DATABASE_DIR


class DatabaseManager:
    _instance = None
    _db_path = DEFAULT_DB_PATH

    @classmethod
    def get_db_path(cls) -> Path:
        return cls._db_path

    @classmethod
    def set_db_path(cls, path: Path):
        cls._db_path = Path(path)
        cls._db_path.parent.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_connection(cls) -> sqlite3.Connection:
        """Create and configure an SQLite connection with WAL mode and foreign keys enabled."""
        cls._db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(
            str(cls._db_path),
            timeout=30.0,
            check_same_thread=False
        )
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.execute("PRAGMA synchronous=NORMAL;")
        cursor.execute("PRAGMA busy_timeout=30000;")
        cursor.close()
        return conn

    @classmethod
    @contextmanager
    def transaction(cls) -> Generator[sqlite3.Cursor, None, None]:
        """Atomic transaction context manager that auto-commits or rolls back on error."""
        conn = cls.get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    @classmethod
    def execute_query(cls, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        """Execute a SELECT query and return list of dictionaries."""
        with cls.transaction() as cur:
            cur.execute(sql, params)
            rows = cur.fetchall()
            return [dict(row) for row in rows]

    @classmethod
    def execute_insert(cls, sql: str, params: tuple = ()) -> int:
        """Execute an INSERT query and return the last row ID."""
        with cls.transaction() as cur:
            cur.execute(sql, params)
            return cur.lastrowid or 0

    @classmethod
    def execute_non_query(cls, sql: str, params: tuple = ()) -> int:
        """Execute an UPDATE/DELETE/DDL query and return affected row count."""
        with cls.transaction() as cur:
            cur.execute(sql, params)
            return cur.rowcount

    @classmethod
    def execute_update(cls, sql: str, params: tuple = ()) -> int:
        """Alias for execute_non_query."""
        return cls.execute_non_query(sql, params)

