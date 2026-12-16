from dataclasses import dataclass
from datetime import datetime


@dataclass
class Room:
    room_id: int
    room_code: str
    capacity: int
    current_occupancy: int
    monthly_rent: float

    def can_accommodate(self) -> bool:
        return self.current_occupancy < self.capacity

    @property
    def status_text(self) -> str:
        return "Còn chỗ" if self.can_accommodate() else "Đã đầy"


@dataclass
class Student:
    student_id: int
    student_code: str
    full_name: str
    phone: str = ""


@dataclass
class Contract:
    contract_id: int
    student_id: int
    room_id: int
    start_date: str
    end_date: str
    qr_token: str
    is_active: int = 1
    student_code: str = ""
    student_name: str = ""
    room_code: str = ""

    def is_qr_valid(self, check_date_str: str | None = None):
        if self.is_active == 0:
            return False, "Hợp đồng đã thanh lý"
        try:
            check_dt = (
                datetime.strptime(check_date_str.strip(), "%Y-%m-%d").date()
                if check_date_str
                else datetime.now().date()
            )
            d_start = datetime.strptime(self.start_date, "%Y-%m-%d").date()
            d_end = datetime.strptime(self.end_date, "%Y-%m-%d").date()
        except Exception:
            return False, "Ngày hợp đồng không hợp lệ"

        if check_dt < d_start:
            return False, "Chưa tới ngày hiệu lực"
        if check_dt > d_end:
            return False, "Hợp đồng đã hết hạn"
        return True, "Hợp lệ"


@dataclass
class Bill:
    bill_id: int
    room_id: int
    billing_month: str
    old_electric: int
    new_electric: int
    old_water: int
    new_water: int
    electric_price: float
    water_price: float
    total_amount: float
    is_paid: int
    room_code: str = ""