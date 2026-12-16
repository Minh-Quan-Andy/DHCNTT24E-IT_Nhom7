from database.db_manager import DatabaseManager
from models.entities import Room, Student, Contract, Bill


class DormRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    # --- Users ---
    def get_user_by_username(self, username: str) -> dict | None:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
            return dict(row) if row else None

    def create_user(self, username: str, salt: str, pwd_hash: str, role: str) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                "INSERT INTO users (username, password_salt, password_hash, role) VALUES (?, ?, ?, ?)",
                (username, salt, pwd_hash, role),
            )
            conn.commit()

    def list_users(self) -> list[dict]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT user_id, username, role, password_salt, password_hash FROM users ORDER BY user_id"
            ).fetchall()
            return [dict(r) for r in rows]

    # --- Rooms ---
    def create_room(self, room_code: str, capacity: int, monthly_rent: float) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                "INSERT INTO rooms (room_code, capacity, current_occupancy, monthly_rent) VALUES (?, ?, 0, ?)",
                (room_code, capacity, monthly_rent),
            )
            conn.commit()

    def get_room_by_code(self, room_code: str) -> Room | None:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM rooms WHERE room_code = ?", (room_code,)
            ).fetchone()
            return Room(**dict(row)) if row else None

    def get_room_by_id(self, room_id: int) -> Room | None:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM rooms WHERE room_id = ?", (room_id,)
            ).fetchone()
            return Room(**dict(row)) if row else None

    def list_rooms(self) -> list[Room]:
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM rooms ORDER BY room_code").fetchall()
            return [Room(**dict(r)) for r in rows]

    def update_room_occupancy(self, room_id: int, delta: int) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE rooms SET current_occupancy = current_occupancy + ? WHERE room_id = ?",
                (delta, room_id),
            )
            conn.commit()

    # --- Students ---
    def create_student(self, student_code: str, full_name: str, phone: str) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                "INSERT INTO students (student_code, full_name, phone) VALUES (?, ?, ?)",
                (student_code, full_name, phone),
            )
            conn.commit()

    def get_student_by_code(self, student_code: str) -> Student | None:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM students WHERE student_code = ?", (student_code,)
            ).fetchone()
            return Student(**dict(row)) if row else None

    def list_students(self) -> list[Student]:
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM students ORDER BY student_code").fetchall()
            return [Student(**dict(r)) for r in rows]

    # --- Contracts ---
    def has_active_contract(self, student_id: int) -> bool:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT 1 FROM contracts WHERE student_id = ? AND is_active = 1",
                (student_id,),
            ).fetchone()
            return row is not None

    def create_contract(
        self, student_id: int, room_id: int, start_date: str, end_date: str, qr_token: str
    ) -> int:
        with self.db.get_connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO contracts (student_id, room_id, start_date, end_date, qr_token, is_active)
                VALUES (?, ?, ?, ?, ?, 1)
                """,
                (student_id, room_id, start_date, end_date, qr_token),
            )
            conn.commit()
            return cur.lastrowid

    def get_contract_by_id(self, contract_id: int) -> Contract | None:
        with self.db.get_connection() as conn:
            row = conn.execute(
                """
                SELECT c.*, s.student_code, s.full_name AS student_name, r.room_code
                FROM contracts c
                JOIN students s ON c.student_id = s.student_id
                JOIN rooms r ON c.room_id = r.room_id
                WHERE c.contract_id = ?
                """,
                (contract_id,),
            ).fetchone()
            return Contract(**dict(row)) if row else None

    def get_contract_by_qr(self, qr_token: str) -> Contract | None:
        with self.db.get_connection() as conn:
            row = conn.execute(
                """
                SELECT c.*, s.student_code, s.full_name AS student_name, r.room_code
                FROM contracts c
                JOIN students s ON c.student_id = s.student_id
                JOIN rooms r ON c.room_id = r.room_id
                WHERE c.qr_token = ?
                """,
                (qr_token,),
            ).fetchone()
            return Contract(**dict(row)) if row else None

    def extend_contract_end_date(self, contract_id: int, new_end_date: str) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE contracts SET end_date = ? WHERE contract_id = ?",
                (new_end_date, contract_id),
            )
            conn.commit()

    def terminate_contract(self, contract_id: int) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE contracts SET is_active = 0 WHERE contract_id = ?",
                (contract_id,),
            )
            conn.commit()

    def list_contracts(self) -> list[Contract]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT c.*, s.student_code, s.full_name AS student_name, r.room_code
                FROM contracts c
                JOIN students s ON c.student_id = s.student_id
                JOIN rooms r ON c.room_id = r.room_id
                ORDER BY c.contract_id DESC
                """
            ).fetchall()
            return [Contract(**dict(r)) for r in rows]

    # --- Bills ---
    def bill_exists_for_room_month(self, room_id: int, billing_month: str) -> bool:
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT 1 FROM bills WHERE room_id = ? AND billing_month = ?",
                (room_id, billing_month),
            ).fetchone()
            return row is not None

    def create_bill(
        self,
        room_id: int,
        billing_month: str,
        old_electric: int,
        new_electric: int,
        old_water: int,
        new_water: int,
        electric_price: float,
        water_price: float,
        total_amount: float,
    ) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO bills
                (room_id, billing_month, old_electric, new_electric, old_water, new_water,
                 electric_price, water_price, total_amount, is_paid)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                """,
                (
                    room_id,
                    billing_month,
                    old_electric,
                    new_electric,
                    old_water,
                    new_water,
                    electric_price,
                    water_price,
                    total_amount,
                ),
            )
            conn.commit()

    def mark_bill_paid(self, bill_id: int) -> None:
        with self.db.get_connection() as conn:
            conn.execute(
                "UPDATE bills SET is_paid = 1 WHERE bill_id = ?",
                (bill_id,),
            )
            conn.commit()

    def list_bills(self) -> list[Bill]:
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT b.*, r.room_code
                FROM bills b
                JOIN rooms r ON b.room_id = r.room_id
                ORDER BY b.bill_id DESC
                """
            ).fetchall()
            return [Bill(**dict(r)) for r in rows]