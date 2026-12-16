import os
from datetime import datetime, timedelta
from security.password_hasher import PasswordHasher


class DormService:
    def __init__(self, db_manager):
        self.db = db_manager
        self.hasher = PasswordHasher()

    def _get_conn(self):
        if hasattr(self.db, "get_connection"):
            return self.db.get_connection()
        return getattr(self.db, "conn")

    def _generate_salt(self) -> str:
        if hasattr(self.hasher, "generate_salt"):
            return self.hasher.generate_salt()
        return os.urandom(16).hex()

    def _compute_hash(self, password: str, salt: str) -> str:
        hashed = self.hasher.hash_password(password, salt)
        if isinstance(hashed, tuple):
            return hashed[1]
        return hashed

    def can_manage_admin_actions(self, role: str | None) -> bool:
        return (role or "").strip().lower() == "admin"

    # ==========================================
    # XÁC THỰC & TÀI KHOẢN (SALT + HASH)
    # ==========================================
    def register_user(self, username: str, password: str, role: str = "Admin"):
        username = (username or "").strip()
        password = password or ""
        if not username or not password:
            return False, "Tên đăng nhập và mật khẩu không được để trống."

        conn = self._get_conn()
        cur = conn.cursor()
        row = cur.execute("SELECT user_id FROM users WHERE username = ?", (username,)).fetchone()
        if row:
            return False, f"Tên đăng nhập '{username}' đã tồn tại."

        salt = self._generate_salt()
        pwd_hash = self._compute_hash(password, salt)

        cur.execute(
            """
            INSERT INTO users (username, role, password_salt, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (username, role, salt, pwd_hash),
        )
        conn.commit()
        return True, f"User: {username} | Role: {role}\nSalt: {salt}\nHash: {pwd_hash}"

    def login(self, username: str, password: str):
        username = (username or "").strip()
        password = password or ""
        if not username or not password:
            return False, "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.", None

        conn = self._get_conn()
        cur = conn.cursor()
        row = cur.execute(
            """
            SELECT user_id, username, role, password_salt, password_hash
            FROM users WHERE username = ?
            """,
            (username,),
        ).fetchone()

        if not row:
            return False, "Tài khoản không tồn tại.", None

        user_id, uname, role, salt, stored_hash = row
        check_hash = self._compute_hash(password, salt)
        if check_hash != stored_hash:
            return False, "Sai mật khẩu.", None

        return True, f"Đăng nhập thành công ({uname} - {role})", {
            "user_id": user_id,
            "username": uname,
            "role": role,
        }

    def get_all_users(self):
        conn = self._get_conn()
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT user_id, username, role, password_salt, password_hash
            FROM users ORDER BY user_id ASC
            """
        ).fetchall()
        return [
            {
                "user_id": r[0],
                "username": r[1],
                "role": r[2],
                "password_salt": r[3],
                "password_hash": r[4],
            }
            for r in rows
        ]

    # ==========================================
    # PHÒNG Ở & SINH VIÊN
    # ==========================================
    def add_room(self, room_code: str, capacity: int, monthly_rent: float):
        code = (room_code or "").strip().upper()
        if not code:
            return False, "Mã phòng không được để trống."
        if capacity <= 0 or monthly_rent < 0:
            return False, "Sức chứa phải lớn hơn 0 và giá thuê không âm."

        conn = self._get_conn()
        cur = conn.cursor()
        exists = cur.execute("SELECT room_id FROM rooms WHERE room_code = ?", (code,)).fetchone()
        if exists:
            return False, f"Mã phòng '{code}' đã tồn tại."

        cur.execute(
            """
            INSERT INTO rooms (room_code, capacity, current_occupancy, monthly_rent)
            VALUES (?, ?, 0, ?)
            """,
            (code, capacity, monthly_rent),
        )
        conn.commit()
        return True, f"Đã thêm phòng {code}."

    def get_all_rooms(self):
        from models.entities import Room

        conn = self._get_conn()
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT room_id, room_code, capacity, current_occupancy, monthly_rent
            FROM rooms ORDER BY room_code ASC
            """
        ).fetchall()
        return [Room(*r) for r in rows]

    def add_student(self, student_code: str, full_name: str, phone: str):
        code = (student_code or "").strip()
        name = (full_name or "").strip()
        phone_clean = (phone or "").strip()
        if not code or not name:
            return False, "MSSV và họ tên sinh viên không được để trống."

        conn = self._get_conn()
        cur = conn.cursor()
        exists = cur.execute("SELECT student_id FROM students WHERE student_code = ?", (code,)).fetchone()
        if exists:
            return False, f"MSSV '{code}' đã tồn tại."

        cur.execute(
            """
            INSERT INTO students (student_code, full_name, phone)
            VALUES (?, ?, ?)
            """,
            (code, name, phone_clean),
        )
        conn.commit()
        return True, f"Đã thêm sinh viên {code} - {name}."

    def get_all_students(self):
        from models.entities import Student

        conn = self._get_conn()
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT student_id, student_code, full_name, phone
            FROM students ORDER BY student_id DESC
            """
        ).fetchall()
        return [Student(*r) for r in rows]

    # ==========================================
    # HỢP ĐỒNG & MÃ QR CỔNG
    # ==========================================
    def create_contract(self, student_id: int, room_id: int, start_date: str, end_date: str):
        try:
            d_start = datetime.strptime(start_date.strip(), "%Y-%m-%d").date()
            d_end = datetime.strptime(end_date.strip(), "%Y-%m-%d").date()
        except Exception:
            return False, "Định dạng ngày phải là YYYY-MM-DD."

        if d_end <= d_start:
            return False, "Ngày hết hạn phải sau ngày bắt đầu."

        conn = self._get_conn()
        cur = conn.cursor()

        room = cur.execute(
            "SELECT room_code, capacity, current_occupancy FROM rooms WHERE room_id = ?",
            (room_id,),
        ).fetchone()
        if not room:
            return False, "Không tìm thấy phòng."

        room_code, capacity, occupancy = room
        if occupancy >= capacity:
            return False, f"Phòng {room_code} đã đủ chỗ ({occupancy}/{capacity})."

        active_sv = cur.execute(
            "SELECT contract_id FROM contracts WHERE student_id = ? AND is_active = 1",
            (student_id,),
        ).fetchone()
        if active_sv:
            return False, "Sinh viên này đang có hợp đồng hiệu lực."

        qr_token = f"DORM-{os.urandom(5).hex().upper()}"
        cur.execute(
            """
            INSERT INTO contracts (student_id, room_id, start_date, end_date, qr_token, is_active)
            VALUES (?, ?, ?, ?, ?, 1)
            """,
            (student_id, room_id, d_start.strftime("%Y-%m-%d"), d_end.strftime("%Y-%m-%d"), qr_token),
        )
        cur.execute(
            "UPDATE rooms SET current_occupancy = current_occupancy + 1 WHERE room_id = ?",
            (room_id,),
        )
        conn.commit()
        return True, f"Lập hợp đồng thành công! Mã QR: {qr_token}"

    def extend_contract(self, contract_id: int, new_end_date: str):
        try:
            d_new = datetime.strptime(new_end_date.strip(), "%Y-%m-%d").date()
        except Exception:
            return False, "Ngày gia hạn mới phải đúng định dạng YYYY-MM-DD."

        conn = self._get_conn()
        cur = conn.cursor()
        row = cur.execute(
            "SELECT end_date, is_active FROM contracts WHERE contract_id = ?",
            (contract_id,),
        ).fetchone()
        if not row:
            return False, "Không tìm thấy hợp đồng."

        cur_end, is_active = row
        if is_active == 0:
            return False, "Hợp đồng đã thanh lý, không thể gia hạn."

        if d_new <= datetime.strptime(cur_end, "%Y-%m-%d").date():
            return False, "Ngày gia hạn mới phải lớn hơn ngày hết hạn hiện tại."

        cur.execute(
            "UPDATE contracts SET end_date = ? WHERE contract_id = ?",
            (d_new.strftime("%Y-%m-%d"), contract_id),
        )
        conn.commit()
        return True, f"Đã gia hạn hợp đồng #{contract_id} đến {d_new.strftime('%Y-%m-%d')}."

    def terminate_contract(self, contract_id: int):
        conn = self._get_conn()
        cur = conn.cursor()
        row = cur.execute(
            "SELECT room_id, is_active FROM contracts WHERE contract_id = ?",
            (contract_id,),
        ).fetchone()
        if not row:
            return False, "Không tìm thấy hợp đồng."

        room_id, is_active = row
        if is_active == 0:
            return False, "Hợp đồng này đã được thanh lý trước đó."

        cur.execute("UPDATE contracts SET is_active = 0 WHERE contract_id = ?", (contract_id,))
        cur.execute(
            """
            UPDATE rooms
            SET current_occupancy = CASE WHEN current_occupancy > 0 THEN current_occupancy - 1 ELSE 0 END
            WHERE room_id = ?
            """,
            (room_id,),
        )
        conn.commit()
        return True, f"Đã thanh lý hợp đồng #{contract_id} và cập nhật sĩ số phòng."

    def get_all_contracts(self):
        from models.entities import Contract

        conn = self._get_conn()
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT c.contract_id, c.student_id, c.room_id, c.start_date, c.end_date,
                   c.qr_token, c.is_active, s.student_code, s.full_name, r.room_code
            FROM contracts c
            JOIN students s ON c.student_id = s.student_id
            JOIN rooms r ON c.room_id = r.room_id
            ORDER BY c.contract_id DESC
            """
        ).fetchall()
        return [Contract(*r) for r in rows]

    def generate_qr_image(self, qr_token: str) -> str:
        out_dir = os.path.join(os.getcwd(), "qr_codes")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f"{qr_token}.png")
        try:
            import qrcode

            img = qrcode.make(qr_token)
            img.save(out_path)
        except Exception:
            from PIL import Image, ImageDraw

            img = Image.new("RGB", (220, 220), "white")
            draw = ImageDraw.Draw(img)
            draw.rectangle([15, 15, 205, 205], outline="black", width=3)
            draw.text((28, 100), qr_token, fill="black")
            img.save(out_path)
        return out_path

    def check_qr_gate(self, qr_token: str, check_date_str: str):
        token = (qr_token or "").strip()
        if not token:
            return False, "Vui lòng nhập mã QR."

        try:
            check_date = datetime.strptime(check_date_str.strip(), "%Y-%m-%d").date()
        except Exception:
            return False, "Ngày kiểm tra không hợp lệ (YYYY-MM-DD)."

        conn = self._get_conn()
        cur = conn.cursor()
        row = cur.execute(
            """
            SELECT c.contract_id, c.start_date, c.end_date, c.is_active,
                   s.student_code, s.full_name, r.room_code
            FROM contracts c
            JOIN students s ON c.student_id = s.student_id
            JOIN rooms r ON c.room_id = r.room_id
            WHERE c.qr_token = ?
            """,
            (token,),
        ).fetchone()

        if not row:
            return False, f"Không tìm thấy hợp đồng ứng với mã '{token}'."

        cid, start_s, end_s, is_active, sv_code, sv_name, room_code = row
        d_start = datetime.strptime(start_s, "%Y-%m-%d").date()
        d_end = datetime.strptime(end_s, "%Y-%m-%d").date()

        if is_active == 0:
            return False, f"Hợp đồng #{cid} của {sv_code} - {sv_name} (Phòng {room_code}) đã thanh lý."
        if check_date < d_start:
            return False, f"Chưa tới ngày hiệu lực hợp đồng ({start_s})."
        if check_date > d_end:
            return False, f"Hợp đồng đã hết hạn vào ngày {end_s} ({sv_code} - {sv_name}, Phòng {room_code})."

        return True, f"Sinh viên: {sv_code} - {sv_name} | Phòng: {room_code} | Hạn đến: {end_s}"

    # ==========================================
    # HÓA ĐƠN ĐIỆN NƯỚC
    # ==========================================
    def create_bill(
        self,
        room_id: int,
        billing_month: str,
        old_e: int,
        new_e: int,
        old_w: int,
        new_w: int,
        e_price: float,
        w_price: float,
    ):
        month_str = (billing_month or "").strip()
        try:
            datetime.strptime(month_str, "%Y-%m")
        except Exception:
            return False, "Tháng hóa đơn phải có định dạng YYYY-MM."

        if new_e < old_e or new_w < old_w:
            return False, "Chỉ số mới không được nhỏ hơn chỉ số cũ."
        if e_price < 0 or w_price < 0:
            return False, "Đơn giá điện nước không được âm."

        conn = self._get_conn()
        cur = conn.cursor()

        dup = cur.execute(
            "SELECT bill_id FROM bills WHERE room_id = ? AND billing_month = ?",
            (room_id, month_str),
        ).fetchone()
        if dup:
            return False, f"Phòng này đã có hóa đơn cho tháng {month_str}."

        total_amount = (new_e - old_e) * e_price + (new_w - old_w) * w_price

        cur.execute(
            """
            INSERT INTO bills (
                room_id, billing_month, old_electric, new_electric,
                old_water, new_water, electric_price, water_price, total_amount, is_paid
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
            """,
            (room_id, month_str, old_e, new_e, old_w, new_w, e_price, w_price, total_amount),
        )
        conn.commit()
        return True, f"Đã lập hóa đơn tháng {month_str} (Tổng: {total_amount:,.0f} đ)."

    def mark_bill_paid(self, bill_id: int):
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute("UPDATE bills SET is_paid = 1 WHERE bill_id = ?", (bill_id,))
        conn.commit()

    def get_all_bills(self):
        from models.entities import Bill

        conn = self._get_conn()
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT b.bill_id, b.room_id, b.billing_month, b.old_electric, b.new_electric,
                   b.old_water, b.new_water, b.electric_price, b.water_price,
                   b.total_amount, b.is_paid, r.room_code
            FROM bills b
            JOIN rooms r ON b.room_id = r.room_id
            ORDER BY b.bill_id DESC
            """
        ).fetchall()
        return [Bill(*r) for r in rows]

    # ==========================================
    # CẢNH BÁO HỢP ĐỒNG & HÓA ĐƠN QUÁ HẠN
    # ==========================================
    def get_contract_alerts(self, check_date_str: str, warn_days: int = 7):
        check_date = datetime.strptime(check_date_str, "%Y-%m-%d").date()
        conn = self._get_conn()
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT c.contract_id, c.end_date, s.student_code, s.full_name, r.room_code
            FROM contracts c
            JOIN students s ON c.student_id = s.student_id
            JOIN rooms r ON c.room_id = r.room_id
            WHERE c.is_active = 1
            ORDER BY c.end_date ASC
            """
        ).fetchall()

        alerts = []
        for cid, end_s, sv_code, sv_name, room_code in rows:
            d_end = datetime.strptime(end_s, "%Y-%m-%d").date()
            days_left = (d_end - check_date).days
            if days_left <= warn_days:
                if days_left < 0:
                    level = "Đã hết hạn"
                    detail = f"Quá hạn {abs(days_left)} ngày (Hết hạn: {end_s})"
                elif days_left == 0:
                    level = "Hết hạn hôm nay"
                    detail = f"Hết hạn hôm nay ({end_s})"
                else:
                    level = "Sắp hết hạn"
                    detail = f"Còn {days_left} ngày (Hết hạn: {end_s})"

                alerts.append(
                    {
                        "contract_id": cid,
                        "student": f"{sv_code} - {sv_name}",
                        "room_code": room_code,
                        "level": level,
                        "days_left": days_left,
                        "detail": detail,
                    }
                )
        return alerts

    def get_overdue_bill_alerts(self, check_date_str: str, grace_days: int = 10):
        check_date = datetime.strptime(check_date_str, "%Y-%m-%d").date()
        conn = self._get_conn()
        cur = conn.cursor()
        rows = cur.execute(
            """
            SELECT b.bill_id, b.billing_month, b.total_amount, r.room_code
            FROM bills b
            JOIN rooms r ON b.room_id = r.room_id
            WHERE b.is_paid = 0
            ORDER BY b.billing_month ASC
            """
        ).fetchall()

        alerts = []
        for bid, month_s, total_amt, room_code in rows:
            try:
                year, month = map(int, month_s.split("-"))
                if month == 12:
                    next_first = datetime(year + 1, 1, 1).date()
                else:
                    next_first = datetime(year, month + 1, 1).date()
                due_date = next_first + timedelta(days=max(grace_days - 1, 0))
            except Exception:
                continue

            if check_date > due_date:
                overdue_days = (check_date - due_date).days
                alerts.append(
                    {
                        "bill_id": bid,
                        "room_code": room_code,
                        "billing_month": month_s,
                        "total_amount": total_amt,
                        "detail": f"Quá hạn {overdue_days} ngày (Hạn nộp: {due_date.strftime('%Y-%m-%d')})",
                    }
                )
        return alerts