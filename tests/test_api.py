from fastapi.testclient import TestClient
import api as api_module
from database.db_manager import DatabaseManager
from services.dorm_service import DormService


def test_swagger_and_business_rule_violation(tmp_path, monkeypatch):
    test_db = DatabaseManager(str(tmp_path / "api_test.db"))
    test_service = DormService(test_db)
    monkeypatch.setattr(api_module, "db", test_db)
    monkeypatch.setattr(api_module, "service", test_service)

    client = TestClient(api_module.app)

    docs_res = client.get("/docs")
    assert docs_res.status_code == 200

    login_res = client.post("/auth/login", json={"username": "admin", "password": "123456"})
    assert login_res.status_code == 200

    r_res = client.post("/rooms", json={"room_code": "P301", "capacity": 1, "monthly_rent": 550000})
    assert r_res.status_code == 201
    room_id = client.get("/rooms").json()[0]["room_id"]

    s1_res = client.post(
        "/students", json={"student_code": "SV101", "full_name": "Test Student 1", "phone": "0911111111"}
    )
    s2_res = client.post(
        "/students", json={"student_code": "SV102", "full_name": "Test Student 2", "phone": "0922222222"}
    )
    assert s1_res.status_code == 201
    assert s2_res.status_code == 201

    students = client.get("/students").json()
    id1 = next(s["student_id"] for s in students if s["student_code"] == "SV101")
    id2 = next(s["student_id"] for s in students if s["student_code"] == "SV102")

    c1 = client.post(
        "/contracts",
        json={"student_id": id1, "room_id": room_id, "start_date": "2026-09-01", "end_date": "2027-06-30"},
    )
    assert c1.status_code == 201

    # Vi phạm sức chứa phòng -> API trả về mã 400
    c2 = client.post(
        "/contracts",
        json={"student_id": id2, "room_id": room_id, "start_date": "2026-09-01", "end_date": "2027-06-30"},
    )
    assert c2.status_code == 400