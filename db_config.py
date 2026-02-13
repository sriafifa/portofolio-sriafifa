# db_config.py - MySQL primary with SQLite fallback

DB_CONFIG = {
    'use_mysql': False,  # default to False so app uses local SQLite by default
    'host': 'localhost',
    'user': 'root',
    'password': '',   # ganti kalau MySQL kamu pakai password
    'database': 'keuangan_cv'
}

"""Database helper with MySQL primary and SQLite fallback.

Usage: from db_config import Database; db = Database(); rows = db.query(sql, params)
"""

import os
import sqlite3
from typing import List, Dict, Any

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except Exception:
    mysql = None
    MySQLError = Exception

from tkinter import messagebox


class Database:
    def __init__(self, use_mysql: bool = None):
        """Initialize DB connection.

        If use_mysql is None, respect DB_CONFIG['use_mysql'] and attempt MySQL first.
        On failure, fall back to SQLite file 'keuangan_cv.sqlite' in the project folder.
        """
        if use_mysql is None:
            use_mysql = DB_CONFIG.get('use_mysql', True)

        self._using = None
        self._conn = None

        if use_mysql and mysql is not None:
            try:
                self._conn = mysql.connector.connect(
                    host=DB_CONFIG.get('host', 'localhost'),
                    user=DB_CONFIG.get('user', 'root'),
                    password=DB_CONFIG.get('password', ''),
                    database=DB_CONFIG.get('database', 'keuangan_cv')
                )
                self._using = 'mysql'
            except MySQLError as e:
                # show error once, then fallback to sqlite
                try:
                    messagebox.showwarning("DB Warning", f"MySQL tidak tersedia, fallback ke SQLite.\\n{e}")
                except Exception:
                    print("DB Warning: MySQL tidak tersedia, fallback ke SQLite.", e)
                self._conn = None

        if self._conn is None:
            # fallback to sqlite
            self._using = 'sqlite'
            db_file = os.path.join(os.path.dirname(__file__), 'keuangan_cv.sqlite')
            self._conn = sqlite3.connect(db_file, check_same_thread=False)
            # use row factory to return dict-like rows
            self._conn.row_factory = sqlite3.Row
            # ensure schema exists
            self._ensure_sqlite_schema()

    def _ensure_sqlite_schema(self):
        cur = self._conn.cursor()
        try:
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama TEXT,
                    username TEXT UNIQUE,
                    password TEXT,
                    level TEXT
                )
                '''
            )
            self._conn.commit()
        finally:
            cur.close()

    def query(self, sql: str, params: Any = None) -> List[Dict[str, Any]]:
        """Execute SELECT-like queries and return list of dicts."""
        if self._using == 'mysql':
            cur = self._conn.cursor(dictionary=True)
            try:
                cur.execute(sql, params or ())
                rows = cur.fetchall()
                return rows
            finally:
                cur.close()
        else:
            cur = self._conn.cursor()
            try:
                cur.execute(sql.replace('%s', '?'), params or ())
                rows = [dict(r) for r in cur.fetchall()]
                return rows
            finally:
                cur.close()

    def execute(self, sql: str, params: Any = None) -> None:
        """Execute INSERT/UPDATE/DELETE statements and commit."""
        if self._using == 'mysql':
            cur = self._conn.cursor()
            try:
                cur.execute(sql, params or ())
                self._conn.commit()
            finally:
                cur.close()
        else:
            cur = self._conn.cursor()
            try:
                cur.execute(sql.replace('%s', '?'), params or ())
                self._conn.commit()
            finally:
                cur.close()

    def close(self) -> None:
        try:
            if self._conn:
                self._conn.close()
        except Exception:
            pass

    def using(self) -> str:
        return self._using
