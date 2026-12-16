from datetime import datetime
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from database.db_manager import DatabaseManager
from services.dorm_service import DormService

app = FastAPI(
    title="DormHub API - Quản lý Ký túc xá (ĐT02)",
    description="REST API cho hệ thống quản lý ký túc xá DormHub (IN4211 - OOP)",
    version="1.0.0",
)

db = DatabaseManager()
service = DormService(db)


class LoginRequest(BaseModel):
    username: str = Field(..., examples=["admin"])
    password: str = Field(..., examples=["123456"])


class RegisterRequest(BaseModel):
    username: str = Field(..., examples=["staff01"])
    password: str = Field(..., examples=["123456"])
    role: str = Field(default="Staff", examples=["Admin", "Staff"])


class RoomCreateRequest(BaseModel):
    room_code: str = Field(..., examples=["P201"])
    capacity: int = Field(..., gt=0, examples=[4])
    monthly_rent: float = Field(..., ge=0, examples=[600000])


class StudentCreateRequest(BaseModel):
    student_code: str = Field(..., examples=["0024101099"])
    full_name: str = Field(..., examples=["Nguyen Van A"])
    phone: str = Field(default="", examples=["0901234567"])


class ContractCreateRequest(BaseModel):
    student_id: int = Field(..., gt=0, examples=[1])
    room_id: int = Field(..., gt=0, examples=[1])
    start_date: str = Field(..., examples=["2026-09-01"])
    end_date: str = Field(..., examples=["2027-06-30"])


class ContractExtendRequest(BaseModel):
    new_end_date: str = Field(..., examples=["2027-12-31"])


class BillCreateRequest(BaseModel):
    room_id: int = Field(..., gt=0, examples=[1])
    billing_month: str = Field(..., examples=["2026-12"])
    old_electric: int = Field(..., ge=0, examples=[100])
    new_electric: int = Field(..., ge=0, examples=[150])
    old_water: int = Field(..., ge=0, examples=[20])
    new_water: int = Field(..., ge=0, examples=[28])
    electric_price: float = Field(..., ge=0, examples=[3500])
    water_price: float = Field(..., ge=0, examples=[12000])


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "project": "DormHub (DT02)", "swagger": "/docs"}


@app.post("/auth/login", tags=["Auth"])
def login(payload: LoginRequest):
    ok, msg, user = service.login(payload.username, payload.password)
    if not ok:
        raise HTTPException(status_code=401, detail=msg)
    return {"message": msg, "user": user}


@app.post("/auth/register", tags=["Auth"])
def register(payload: RegisterRequest):
    ok, msg = service.register_user(payload.username, payload.password, payload.role)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"message": msg}


@app.get("/rooms", tags=["Rooms"])
def list_rooms():
    rooms = service.get_all_rooms()
    return [
        {
            "room_id": r.room_id,
            "room_code": r.room_code,
            "capacity": r.capacity,
            "current_occupancy": r.current_occupancy,
            "monthly_rent": r.monthly_rent,
            "status": r.status_text,
        }
        for r in rooms
    ]


@app.post("/rooms", status_code=201, tags=["Rooms"])
def create_room(payload: RoomCreateRequest):
    ok, msg = service.add_room(payload.room_code, payload.capacity, payload.monthly_rent)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"message": msg}


@app.get("/students", tags=["Students"])
def list_students():
    students = service.get_all_students()
    return [
        {
            "student_id": s.student_id,
            "student_code": s.student_code,
            "full_name": s.full_name,
            "phone": s.phone,
        }
        for s in students
    ]


@app.post("/students", status_code=201, tags=["Students"])
def create_student(payload: StudentCreateRequest):
    ok, msg = service.add_student(payload.student_code, payload.full_name, payload.phone)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"message": msg}


@app.get("/contracts", tags=["Contracts & QR"])
def list_contracts():
    contracts = service.get_all_contracts()
    return [
        {
            "contract_id": c.contract_id,
            "student_id": c.student_id,
            "student_code": c.student_code,
            "student_name": c.student_name,
            "room_id": c.room_id,
            "room_code": c.room_code,
            "start_date": c.start_date,
            "end_date": c.end_date,
            "qr_token": c.qr_token,
            "is_active": c.is_active,
        }
        for c in contracts
    ]


@app.post("/contracts", status_code=201, tags=["Contracts & QR"])
def create_contract(payload: ContractCreateRequest):
    ok, msg = service.create_contract(
        payload.student_id, payload.room_id, payload.start_date, payload.end_date
    )
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    qr_token = msg.split("Mã QR:")[-1].strip() if "Mã QR:" in msg else ""
    return {"message": msg, "qr_token": qr_token}


@app.patch("/contracts/{contract_id}/extend", tags=["Contracts & QR"])
def extend_contract(contract_id: int, payload: ContractExtendRequest):
    ok, msg = service.extend_contract(contract_id, payload.new_end_date)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"message": msg}


@app.post("/contracts/{contract_id}/terminate", tags=["Contracts & QR"])
def terminate_contract(contract_id: int):
    ok, msg = service.terminate_contract(contract_id)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"message": msg}


@app.post("/gate/check-qr", tags=["Contracts & QR"])
def check_qr_gate(
    qr_token: str = Query(..., examples=["DORM-1A2B3C4D5E"]),
    check_date: str = Query(default_factory=lambda: datetime.now().strftime("%Y-%m-%d")),
):
    valid, info = service.check_qr_gate(qr_token, check_date)
    if not valid:
        raise HTTPException(status_code=400, detail=info)
    return {"allowed": True, "detail": info}


@app.get("/bills", tags=["Utility Bills"])
def list_bills():
    bills = service.get_all_bills()
    return [
        {
            "bill_id": b.bill_id,
            "room_id": b.room_id,
            "room_code": b.room_code,
            "billing_month": b.billing_month,
            "old_electric": b.old_electric,
            "new_electric": b.new_electric,
            "old_water": b.old_water,
            "new_water": b.new_water,
            "electric_price": b.electric_price,
            "water_price": b.water_price,
            "total_amount": b.total_amount,
            "is_paid": b.is_paid,
        }
        for b in bills
    ]


@app.post("/bills", status_code=201, tags=["Utility Bills"])
def create_bill(payload: BillCreateRequest):
    ok, msg = service.create_bill(
        payload.room_id,
        payload.billing_month,
        payload.old_electric,
        payload.new_electric,
        payload.old_water,
        payload.new_water,
        payload.electric_price,
        payload.water_price,
    )
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"message": msg}


@app.post("/bills/{bill_id}/pay", tags=["Utility Bills"])
def pay_bill(bill_id: int):
    service.mark_bill_paid(bill_id)
    return {"message": f"Đã cập nhật thanh toán cho hóa đơn #{bill_id}."}