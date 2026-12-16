import os
import sqlite3
from security.password_hasher import PasswordHasher


class DatabaseManager:
    def __init__(self, db_path: str | None = None):
        if db_path is None:
            db_path = os.path.join(os.getcwd(), "dormhub.db")
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_tables()
        self._seed_default_users()

    def get_connection(self):
        return self.conn

    def _init_tables(self):
        cur = self.conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                role TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS rooms (
                room_id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_code TEXT UNIQUE NOT NULL,
                capacity INTEGER NOT NULL,
                current_occupancy INTEGER DEFAULT 0,
                monthly_rent REAL NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_code TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                phone TEXT
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS contracts (
                contract_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                room_id INTEGER NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                qr_token TEXT UNIQUE NOT NULL,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (student_id) REFERENCES students(student_id),
                FOREIGN KEY (room_id) REFERENCES rooms(room_id)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS bills (
                bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id INTEGER NOT NULL,
                billing_month TEXT NOT NULL,
                old_electric INTEGER NOT NULL,
                new_electric INTEGER NOT NULL,
                old_water INTEGER NOT NULL,
                new_water INTEGER NOT NULL,
                electric_price REAL NOT NULL,
                water_price REAL NOT NULL,
                total_amount REAL NOT NULL,
                is_paid INTEGER DEFAULT 0,
                UNIQUE(room_id, billing_month),
                FOREIGN KEY (room_id) REFERENCES rooms(room_id)
            )
            """
        )

        self.conn.commit()

    def _seed_default_users(self):
        cur = self.conn.cursor()
        default_accounts = [
            ("admin", "123456", "Admin"),
            ("staff", "123456", "Staff"),
        ]
        for username, plain_pw, role in default_accounts:
            exists = cur.execute(
                "SELECT user_id FROM users WHERE username = ?", (username,)
            ).fetchone()
            if not exists:
                salt = PasswordHasher.generate_salt()
                pwd_hash = PasswordHasher.hash_password(plain_pw, salt)
                cur.execute(
                    """
                    INSERT INTO users (username, role, password_salt, password_hash)
                    VALUES (?, ?, ?, ?)
                    """,
                    (username, role, salt, pwd_hash),
                )
        self.conn.commit()