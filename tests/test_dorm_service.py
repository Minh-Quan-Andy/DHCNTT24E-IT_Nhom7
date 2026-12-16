from datetime import datetime, timedelta
from database.db_manager import DatabaseManager
from services.dorm_service import DormService


def _make_service(tmp_path, name="test_dorm.db"):
    db = DatabaseManager(str(tmp_path / name))
    return DormService(db)


def test_auth_login_and_role_check(tmp_path):
    svc = _make_service(tmp_path, "auth.db")

    ok, msg, user = svc.login("admin", "123456")
    assert ok is True
    assert user["role"] == "Admin"
    assert svc.can_manage_admin_actions(user["role"]) is True

    ok_staff, _, staff_user = svc.login("staff", "123456")
    assert ok_staff is True
    assert staff_user["role"] == "Staff"
    assert svc.can_manage_admin_actions(staff_user["role"]) is False

    bad_ok, bad_msg, _ = svc.login("admin", "wrong_pass")
    assert bad_ok is False
    assert "Sai mật khẩu" in bad_msg


def test_room_capacity_and_single_active_contract(tmp_path):
    svc = _make_service(tmp_path, "contract.db")

    assert svc.add_room("P101", 1, 500000)[0] is True
    assert svc.add_student("SV001", "Nguyen Van A", "0901111111")[0] is True
    assert svc.add_student("SV002", "Tran Thi B", "0902222222")[0] is True

    room_id = svc.get_all_rooms()[0].room_id
    students = {s.student_code: s.student_id for s in svc.get_all_students()}

    ok1, msg1 = svc.create_contract(students["SV001"], room_id, "2026-09-01", "2027-06-30")
    assert ok1 is True
    assert "Mã QR:" in msg1

    # Phòng đã đủ 1/1 chỗ -> sinh viên thứ 2 bị từ chối
    ok2, msg2 = svc.create_contract(students["SV002"], room_id, "2026-09-01", "2027-06-30")
    assert ok2 is False
    assert "đủ chỗ" in msg2

    # Sinh viên SV001 đang có hợp đồng hiệu lực -> không thể lập thêm hợp đồng khác
    assert svc.add_room("P102", 4, 500000)[0] is True
    room_102 = next(r.room_id for r in svc.get_all_rooms() if r.room_code == "P102")
    ok3, msg3 = svc.create_contract(students["SV001"], room_102, "2026-09-01", "2027-06-30")
    assert ok3 is False
    assert "hiệu lực" in msg3


def test_qr_gate_validation_and_duplicate_bill_rule(tmp_path):
    svc = _make_service(tmp_path, "qr_bill.db")

    assert svc.add_room("P202", 2, 600000)[0] is True
    assert svc.add_student("SV003", "Le Van C", "0903333333")[0] is True

    room_id = svc.get_all_rooms()[0].room_id
    student_id = svc.get_all_students()[0].student_id

    ok, msg = svc.create_contract(student_id, room_id, "2026-09-01", "2026-10-01")
    assert ok is True
    qr_token = msg.split("Mã QR:")[-1].strip()

    # Kiểm tra QR trong hạn: hợp lệ
    valid_now, _ = svc.check_qr_gate(qr_token, "2026-09-15")
    assert valid_now is True

    # Kiểm tra QR sau ngày hết hạn: không hợp lệ
    expired_date = (datetime(2026, 10, 1) + timedelta(days=1)).strftime("%Y-%m-%d")
    valid_exp, msg_exp = svc.check_qr_gate(qr_token, expired_date)
    assert valid_exp is False
    assert "hết hạn" in msg_exp

    # Hóa đơn cùng phòng - cùng tháng không được tạo trùng
    b1_ok, b1_msg = svc.create_bill(room_id, "2026-11", 10, 25, 5, 10, 3500, 10000)
    assert b1_ok is True
    assert "102,500" in b1_msg

    b2_ok, b2_msg = svc.create_bill(room_id, "2026-11", 25, 30, 10, 12, 3500, 10000)
    assert b2_ok is False
    assert "đã có hóa đơn" in b2_msg

def test_room_capacity_and_single_active_contract_rules(tmp_path):
        svc = _make_service(tmp_path, "rules.db")

        assert svc.add_room("P301", 1, 700000)[0] is True
        assert svc.add_room("P302", 2, 700000)[0] is True
        assert svc.add_student("SV101", "Nguyen Van A", "0901111111")[0] is True
        assert svc.add_student("SV102", "Tran Thi B", "0902222222")[0] is True

        rooms = {r.room_code: r.room_id for r in svc.get_all_rooms()}
        students = {s.student_code: s.student_id for s in svc.get_all_students()}

        # Hợp đồng đầu tiên vào P301 (sức chứa 1) -> thành công
        ok1, _ = svc.create_contract(students["SV101"], rooms["P301"], "2026-09-01", "2026-12-31")
        assert ok1 is True

        # Sinh viên SV101 đã có hợp đồng hiệu lực -> không được tạo thêm hợp đồng khác
        ok_dup_sv, msg_dup_sv = svc.create_contract(students["SV101"], rooms["P302"], "2026-09-10", "2026-12-31")
        assert ok_dup_sv is False
        assert "hợp đồng" in msg_dup_sv.lower()

        # Phòng P301 đã đủ sức chứa (1/1) -> SV102 không thể vào P301
        # Phòng P301 đã đủ sức chứa (1/1) -> SV102 không thể vào P301
        ok_full, msg_full = svc.create_contract(students["SV102"], rooms["P301"], "2026-09-10", "2026-12-31")
        assert ok_full is False
        assert "đủ chỗ" in msg_full.lower()