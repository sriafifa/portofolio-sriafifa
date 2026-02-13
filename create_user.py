"""create_user.py

Create a user (admin/owner/user) in the application's database (MySQL or SQLite).

Usage examples:
  python create_user.py --username alice --level owner
  python create_user.py --username bob --password secret --level admin --use-sqlite
"""
import argparse
import getpass
import sys

from db_config import Database
from auth_utils import hash_password


def create_user(username: str, password: str, nama: str, level: str, use_sqlite: bool = False):
    db = Database(use_mysql=not use_sqlite)
    hashed = hash_password(password)
    try:
        db.execute("INSERT INTO users (nama, username, password, level) VALUES (%s,%s,%s,%s)",
                   (nama, username, hashed, level))
        print(f"User '{username}' with level '{level}' created successfully ({'sqlite' if db.using()=='sqlite' else 'mysql'}).")
    except Exception as e:
        print(f"Failed to create user: {e}")
    finally:
        db.close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--username', '-u', required=True)
    p.add_argument('--password', '-p', help='If omitted, will prompt interactively')
    p.add_argument('--nama', default='Administrator')
    p.add_argument('--level', default='admin', choices=['admin', 'owner', 'user'])
    p.add_argument('--use-sqlite', action='store_true', help='Force using SQLite instead of MySQL')
    args = p.parse_args()

    password = args.password
    if not password:
        password = getpass.getpass('Password for new user: ')

    if not password:
        print('Password is required')
        sys.exit(1)

    create_user(args.username, password, args.nama, args.level, use_sqlite=args.use_sqlite)


if __name__ == '__main__':
    main()
