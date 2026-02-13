"""setup_db.py

Small helper to create the MySQL database and `users` table used by the app,
and insert a default admin user. Intended to be run from the project folder.

Usage:
    python setup_db.py

This script will read DB connection settings from `db_config.DB_CONFIG`.
If `mysql-connector-python` is not installed or MySQL server not reachable, it
prints a helpful error message.
"""
from __future__ import annotations
import sys
from getpass import getpass

try:
    import mysql.connector
    from mysql.connector import errorcode
except Exception:
    print("ERROR: module 'mysql.connector' not found. Install with:\n  pip install mysql-connector-python")
    sys.exit(1)

from db_config import DB_CONFIG
from auth_utils import hash_password


def create_database_and_table(host, user, password, database_name):
    try:
        # connect to MySQL server (no database yet)
        conn = mysql.connector.connect(host=host, user=user, password=password)
        conn.autocommit = True
    except mysql.connector.Error as err:
        print(f"ERROR: Could not connect to MySQL server: {err}")
        return False

    cursor = conn.cursor()
    try:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        print(f"Database '{database_name}' ensured.")
    except mysql.connector.Error as err:
        print(f"Failed creating database: {err}")
        cursor.close()
        conn.close()
        return False

    cursor.close()
    conn.close()

    # connect to the newly created database and create table
    try:
        db = mysql.connector.connect(host=host, user=user, password=password, database=database_name)
    except mysql.connector.Error as err:
        print(f"ERROR: Could not connect to database '{database_name}': {err}")
        return False

    cur = db.cursor()
    try:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nama VARCHAR(255),
                username VARCHAR(150) UNIQUE,
                password VARCHAR(255),
                level VARCHAR(50)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )
        db.commit()
        print("Table 'users' ensured in database.")
    except mysql.connector.Error as err:
        print(f"Failed creating table: {err}")
        cur.close()
        db.close()
        return False

    # insert default admin if not exists
    try:
        cur.execute("SELECT id FROM users WHERE username=%s", ("admin",))
        if cur.fetchone() is None:
            default_pass = "admin"  # default password; you may want to change this
            hashed = hash_password(default_pass)
            cur.execute("INSERT INTO users (nama, username, password, level) VALUES (%s,%s,%s,%s)",
                        ("Administrator", "admin", hashed, "admin"))
            db.commit()
            print("Inserted default admin user -> username: 'admin', password: 'admin'")
        else:
            print("Admin user already exists; skipping insert.")
    except mysql.connector.Error as err:
        print(f"Failed to insert/check admin user: {err}")
        cur.close()
        db.close()
        return False

    cur.close()
    db.close()
    return True


if __name__ == '__main__':
    cfg = DB_CONFIG
    host = cfg.get('host', 'localhost')
    user = cfg.get('user', 'root')
    password = cfg.get('password', '')
    database = cfg.get('database', 'keuangan_cv')

    # Allow user to enter password interactively if blank
    if password == '':
        print("MySQL password in config is empty. If your MySQL user requires a password, enter it now (or press Enter to continue with empty password).")
        password = getpass(prompt='MySQL password (input hidden): ')

    ok = create_database_and_table(host, user, password, database)
    if ok:
        print("Setup completed successfully.")
    else:
        print("Setup failed. See messages above.")
