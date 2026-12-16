import os
from datetime import datetime
import flet as ft
from database.db_manager import DatabaseManager
from services.dorm_service import DormService

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
CAMPUS_IMG = os.path.join(ASSETS_DIR, "dorm_campus.png")
ROOM_QR_IMG = os.path.join(ASSETS_DIR, "dorm_room_qr.png")


def main(page: ft.Page):
    page.title = "DormHub - Quản lý Ký túc xá (OOP + Salt Security)"
    page.window.width = 1320
    page.window.height = 820
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F4F7FB"
    page.padding = 18

    db = DatabaseManager()
    service = DormService(db)
    current_user = {"username": None, "role": None}

    def get_center_alignment():
        if hasattr(ft, "Alignment") and hasattr(ft.Alignment, "CENTER"):
            return ft.Alignment.CENTER
        if hasattr(ft, "alignment") and hasattr(ft.alignment, "center"):
            return ft.alignment.center
        return None

    def make_border(color, width: float = 1):
        border_cls = getattr(ft, "Border", None)
        if border_cls is not None and hasattr(border_cls, "all"):
            return border_cls.all(width, color)
        border_mod = getattr(ft, "border", None)
        if border_mod is not None and hasattr(border_mod, "all"):
            return border_mod.all(width, color)
        return None

    def make_padding_symmetric(horizontal: float = 0, vertical: float = 0):
        pad_cls = getattr(ft, "Padding", None)
        if pad_cls is not None and hasattr(pad_cls, "symmetric"):
            return pad_cls.symmetric(horizontal=horizontal, vertical=vertical)
        pad_mod = getattr(ft, "padding", None)
        if pad_mod is not None and hasattr(pad_mod, "symmetric"):
            return pad_mod.symmetric(horizontal=horizontal, vertical=vertical)
        return vertical

    def make_image_fit_contain():
        if hasattr(ft, "BoxFit") and hasattr(ft.BoxFit, "CONTAIN"):
            return ft.BoxFit.CONTAIN
        if hasattr(ft, "ImageFit") and hasattr(ft.ImageFit, "CONTAIN"):
            return ft.ImageFit.CONTAIN
        return None

    def make_image_fit_cover():
        if hasattr(ft, "BoxFit") and hasattr(ft.BoxFit, "COVER"):
            return ft.BoxFit.COVER
        if hasattr(ft, "ImageFit") and hasattr(ft.ImageFit, "COVER"):
            return ft.ImageFit.COVER
        return None

    def make_illustration_card(img_path: str, width: int, height: int, fallback_icon, accent_color):
        if os.path.exists(img_path):
            img_kwargs = {"src": img_path, "width": width, "height": height}
            fit_val = make_image_fit_cover()
            if fit_val is not None:
                img_kwargs["fit"] = fit_val
            clip_val = getattr(ft.ClipBehavior, "HARD_EDGE", None)
            container_kwargs = {
                "width": width,
                "height": height,
                "border_radius": 14,
                "border": make_border(ft.Colors.BLUE_GREY_100, 1),
                "content": ft.Image(**img_kwargs),
            }
            if clip_val is not None:
                container_kwargs["clip_behavior"] = clip_val
            return ft.Container(**container_kwargs)

        fb_kwargs = {
            "width": width,
            "height": height,
            "border_radius": 14,
            "bgcolor": ft.Colors.BLUE_50,
            "border": make_border(ft.Colors.BLUE_100, 1),
            "content": ft.Icon(fallback_icon, size=min(width, height) // 2, color=accent_color),
        }
        center_align = get_center_alignment()
        if center_align is not None:
            fb_kwargs["alignment"] = center_align
        return ft.Container(**fb_kwargs)

    def make_button(
        text: str,
        on_click=None,
        icon=None,
        primary: bool = False,
        danger: bool = False,
        disabled: bool = False,
    ):
        btn_cls = (
            getattr(ft, "FilledButton", None)
            or getattr(ft, "Button", None)
            or getattr(ft, "OutlinedButton", None)
        )
        kwargs = {
            "content": ft.Text(text, weight=ft.FontWeight.W_500),
            "on_click": on_click,
            "disabled": disabled,
        }
        if icon is not None:
            kwargs["icon"] = icon
        if danger:
            kwargs["bgcolor"] = ft.Colors.RED_600
            kwargs["color"] = ft.Colors.WHITE
        elif primary:
            kwargs["bgcolor"] = ft.Colors.BLUE_700
            kwargs["color"] = ft.Colors.WHITE
        else:
            kwargs["bgcolor"] = ft.Colors.WHITE
            kwargs["color"] = ft.Colors.BLUE_GREY_900
        return btn_cls(**kwargs)

    def make_icon_button(icon, tooltip: str = "", on_click=None):
        icon_btn_cls = getattr(ft, "IconButton", None)
        if icon_btn_cls is not None:
            return icon_btn_cls(icon=icon, tooltip=tooltip, on_click=on_click)
        return make_button("QR", on_click=on_click)

    def make_section_card(content_control, padding: int = 16):
        return ft.Container(
            bgcolor=ft.Colors.WHITE,
            border_radius=14,
            padding=padding,
            border=make_border(ft.Colors.BLUE_GREY_100, 1),
            content=content_control,
        )

    def make_kpi_card(title: str, value_text: ft.Text, icon, accent_color):
        icon_box_kwargs = {
            "width": 42,
            "height": 42,
            "border_radius": 11,
            "bgcolor": ft.Colors.BLUE_50,
            "content": ft.Icon(icon, color=accent_color, size=22),
        }
        center_align = get_center_alignment()
        if center_align is not None:
            icon_box_kwargs["alignment"] = center_align

        return ft.Container(
            expand=True,
            bgcolor=ft.Colors.WHITE,
            border_radius=14,
            padding=15,
            border=make_border(ft.Colors.BLUE_GREY_100, 1),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        spacing=2,
                        tight=True,
                        controls=[
                            ft.Text(title, size=12, color=ft.Colors.BLUE_GREY_600),
                            value_text,
                        ],
                    ),
                    ft.Container(**icon_box_kwargs),
                ],
            ),
        )

    def show_snack(message: str, is_error: bool = False):
        snack = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.RED_700 if is_error else ft.Colors.GREEN_700,
        )
        if hasattr(page, "show_dialog"):
            page.show_dialog(snack)
        else:
            page.snack_bar = snack
            snack.open = True
            page.update()

    def close_dialog(dlg):
        dlg.open = False
        if hasattr(page, "pop_dialog"):
            page.pop_dialog()
        page.update()

    def open_qr_image_dialog(qr_token: str):
        qr_path = service.generate_qr_image(qr_token)
        img_kwargs = {"src": qr_path, "width": 220, "height": 220}
        fit_val = make_image_fit_contain()
        if fit_val is not None:
            img_kwargs["fit"] = fit_val

        dlg = ft.AlertDialog(
            title=ft.Text(f"Mã QR Cổng: {qr_token}"),
            content=ft.Column(
                tight=True,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
                controls=[
                    ft.Image(**img_kwargs),
                    ft.Text(f"File ảnh: {qr_path}", size=11, selectable=True),
                ],
            ),
            actions=[make_button("Đóng", primary=True, on_click=lambda e: close_dialog(dlg))],
        )
        if hasattr(page, "show_dialog"):
            page.show_dialog(dlg)
        else:
            page.dialog = dlg
            dlg.open = True
            page.update()

    # ==========================================
    # MÀN HÌNH 1: ĐĂNG NHẬP & ĐĂNG KÝ (MẬT KHẨU SALT)
    # ==========================================
    def build_auth_view():
        txt_user = ft.TextField(label="Tên đăng nhập", width=350, value="admin", bgcolor=ft.Colors.WHITE)
        txt_pass = ft.TextField(
            label="Mật khẩu",
            password=True,
            can_reveal_password=True,
            width=350,
            value="123456",
            bgcolor=ft.Colors.WHITE,
        )
        dd_role = ft.Dropdown(
            label="Vai trò khi tạo mới",
            width=350,
            value="Admin",
            bgcolor=ft.Colors.WHITE,
            options=[
                ft.dropdown.Option("Admin", "Quản lý KTX (Admin)"),
                ft.dropdown.Option("Staff", "Nhân viên vận hành (Staff)"),
            ],
        )
        txt_salt_preview = ft.Text(
            value="Tài khoản mặc định: admin / 123456\nNhập tên mới + mật khẩu rồi bấm 'Tạo tài khoản (Salt)' để xem Salt + Hash.",
            size=12,
            color=ft.Colors.BLUE_GREY_700,
            selectable=True,
        )

        def on_login(e):
            ok, msg, user_data = service.login(txt_user.value, txt_pass.value)
            if ok and user_data:
                current_user["username"] = user_data["username"]
                current_user["role"] = user_data["role"]
                show_snack(msg)
                page.controls.clear()
                page.add(build_dashboard_view())
                page.update()
            else:
                show_snack(msg, is_error=True)

        def on_register(e):
            ok, msg = service.register_user(txt_user.value, txt_pass.value, dd_role.value or "Admin")
            txt_salt_preview.value = msg
            show_snack("Tạo tài khoản thành công!" if ok else msg, is_error=not ok)
            page.update()

        card_content = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            tight=True,
            spacing=12,
            controls=[
                ft.Container(
                    width=56,
                    height=56,
                    border_radius=14,
                    bgcolor=ft.Colors.BLUE_50,
                    content=ft.Icon(ft.Icons.LOCK_PERSON, size=30, color=ft.Colors.BLUE_700),
                ),
                ft.Text("Đăng nhập hệ thống", size=21, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900),
                ft.Text(
                    "Quản lý Ký túc xá • OOP & Salt Password Hashing",
                    size=13,
                    color=ft.Colors.BLUE_GREY_600,
                ),
                ft.Divider(height=6),
                txt_user,
                txt_pass,
                dd_role,
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=10,
                    controls=[
                        make_button("Đăng nhập", on_click=on_login, icon=ft.Icons.LOGIN, primary=True),
                        make_button("Tạo tài khoản (Salt)", on_click=on_register, icon=ft.Icons.PERSON_ADD),
                    ],
                ),
                ft.Container(
                    width=350,
                    padding=12,
                    bgcolor=ft.Colors.BLUE_GREY_50,
                    border_radius=10,
                    border=make_border(ft.Colors.BLUE_GREY_100, 1),
                    content=txt_salt_preview,
                ),
            ],
        )

        auth_card = ft.Card(
            elevation=3,
            content=ft.Container(width=430, padding=26, bgcolor=ft.Colors.WHITE, content=card_content),
        )

        showcase_panel = ft.Container(
            width=450,
            padding=24,
            border_radius=18,
            bgcolor="#EAF2FF",
            border=make_border(ft.Colors.BLUE_100, 1),
            content=ft.Column(
                spacing=14,
                controls=[
                    ft.Row(
                        spacing=10,
                        controls=[
                            ft.Icon(ft.Icons.APARTMENT, size=28, color=ft.Colors.BLUE_700),
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("DORMHUB SYSTEM", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_900),
                                    ft.Text("Cổng quản lý nội trú, hợp đồng, QR & điện nước", size=12, color=ft.Colors.BLUE_GREY_700),
                                ],
                            ),
                        ],
                    ),
                    make_illustration_card(CAMPUS_IMG, 400, 230, ft.Icons.LOCATION_CITY, ft.Colors.BLUE_700),
                    ft.Text(
                        "Tự động kiểm tra sức chứa phòng, ràng buộc hợp đồng, xác thực mã QR cổng và cảnh báo quá hạn.",
                        size=13,
                        color=ft.Colors.BLUE_GREY_800,
                    ),
                ],
            ),
        )

        layout_row = ft.Row(
            wrap=True,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=22,
            run_spacing=22,
            controls=[showcase_panel, auth_card],
        )

        center_align = get_center_alignment()
        if center_align is not None:
            return ft.Container(
                expand=True,
                alignment=center_align,
                content=layout_row,
            )

        return layout_row

    # ==========================================
    # MÀN HÌNH 2: DASHBOARD CHÍNH
    # ==========================================
    def build_dashboard_view():
        kpi_rooms_val = ft.Text("0", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_800)
        kpi_students_val = ft.Text("0", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.INDIGO_700)
        kpi_contracts_val = ft.Text("0", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.TEAL_700)
        kpi_alerts_val = ft.Text("0", size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_700)

        alert_banner_text = ft.Text("", weight=ft.FontWeight.W_600, color=ft.Colors.RED_900)
        alert_banner = ft.Container(
            visible=False,
            padding=12,
            border_radius=12,
            bgcolor=ft.Colors.AMBER_50,
            border=make_border(ft.Colors.AMBER_300, 1),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=ft.Colors.RED_700),
                            alert_banner_text,
                        ],
                    ),
                    make_button("Xem cảnh báo", primary=True, on_click=lambda e: switch_tab_by_index(5)),
                ],
            ),
        )

        # Tab 1: Phòng & Sinh viên
        txt_room_code = ft.TextField(label="Mã phòng (VD: P201)", width=165, bgcolor=ft.Colors.WHITE)
        txt_capacity = ft.TextField(label="Sức chứa", width=120, value="4", bgcolor=ft.Colors.WHITE)
        txt_rent = ft.TextField(label="Giá thuê/tháng", width=170, value="600000", bgcolor=ft.Colors.WHITE)
        tbl_rooms = ft.DataTable(
            heading_row_color=ft.Colors.BLUE_GREY_50,
            columns=[
                ft.DataColumn(ft.Text("Mã phòng", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Đang ở / Sức chứa", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Giá thuê", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Trạng thái", weight=ft.FontWeight.BOLD)),
            ],
            rows=[],
        )

        txt_sv_code = ft.TextField(label="MSSV", width=165, bgcolor=ft.Colors.WHITE)
        txt_sv_name = ft.TextField(label="Họ tên sinh viên", width=230, bgcolor=ft.Colors.WHITE)
        txt_sv_phone = ft.TextField(label="SĐT", width=150, bgcolor=ft.Colors.WHITE)
        tbl_students = ft.DataTable(
            heading_row_color=ft.Colors.BLUE_GREY_50,
            columns=[
                ft.DataColumn(ft.Text("MSSV", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Họ tên", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Số điện thoại", weight=ft.FontWeight.BOLD)),
            ],
            rows=[],
        )

        # Tab 2: Hợp đồng
        dd_student = ft.Dropdown(label="Chọn sinh viên", width=250, bgcolor=ft.Colors.WHITE)
        dd_room = ft.Dropdown(label="Chọn phòng", width=210, bgcolor=ft.Colors.WHITE)
        txt_start = ft.TextField(label="Ngày bắt đầu", width=145, value=datetime.now().strftime("%Y-%m-%d"), bgcolor=ft.Colors.WHITE)
        txt_end = ft.TextField(label="Ngày hết hạn", width=145, value="2027-06-30", bgcolor=ft.Colors.WHITE)
        txt_extend_date = ft.TextField(label="Ngày gia hạn mới", width=160, value="2027-12-31", bgcolor=ft.Colors.WHITE)
        tbl_contracts = ft.DataTable(
            heading_row_color=ft.Colors.BLUE_GREY_50,
            columns=[
                ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Sinh viên", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Phòng", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Thời hạn", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Mã QR Cổng", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Trạng thái", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Thao tác", weight=ft.FontWeight.BOLD)),
            ],
            rows=[],
        )

        # Tab 3: Quét QR
        txt_qr_input = ft.TextField(label="Nhập / Dán mã QR (VD: DORM-XXXXXXXXXX)", width=360, bgcolor=ft.Colors.WHITE)
        txt_qr_date = ft.TextField(
            label="Ngày kiểm tra giả lập (YYYY-MM-DD)",
            width=240,
            value=datetime.now().strftime("%Y-%m-%d"),
            bgcolor=ft.Colors.WHITE,
        )
        qr_result_box = ft.Container(
            padding=16,
            border_radius=12,
            bgcolor=ft.Colors.BLUE_GREY_50,
            border=make_border(ft.Colors.BLUE_GREY_200, 1),
            content=ft.Text("Kết quả kiểm tra cổng sẽ hiển thị tại đây.", size=15),
        )

        # Tab 4: Điện nước
        dd_bill_room = ft.Dropdown(label="Chọn phòng", width=170, bgcolor=ft.Colors.WHITE)
        txt_month = ft.TextField(label="Tháng (YYYY-MM)", width=140, value=datetime.now().strftime("%Y-%m"), bgcolor=ft.Colors.WHITE)
        txt_old_e = ft.TextField(label="Điện cũ", width=105, value="100", bgcolor=ft.Colors.WHITE)
        txt_new_e = ft.TextField(label="Điện mới", width=105, value="150", bgcolor=ft.Colors.WHITE)
        txt_old_w = ft.TextField(label="Nước cũ", width=105, value="20", bgcolor=ft.Colors.WHITE)
        txt_new_w = ft.TextField(label="Nước mới", width=105, value="28", bgcolor=ft.Colors.WHITE)
        txt_e_price = ft.TextField(label="Giá điện", width=115, value="3500", bgcolor=ft.Colors.WHITE)
        txt_w_price = ft.TextField(label="Giá nước", width=115, value="12000", bgcolor=ft.Colors.WHITE)
        tbl_bills = ft.DataTable(
            heading_row_color=ft.Colors.BLUE_GREY_50,
            columns=[
                ft.DataColumn(ft.Text("Phòng", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Tháng", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Điện (kWh)", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Nước (m3)", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Tổng tiền", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Thanh toán", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Thao tác", weight=ft.FontWeight.BOLD)),
            ],
            rows=[],
        )

        # Tab 5: Salt Security
        tbl_users = ft.DataTable(
            heading_row_color=ft.Colors.BLUE_GREY_50,
            columns=[
                ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Username", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Role", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Salt (Ngẫu nhiên)", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Password Hash (SHA-256)", weight=ft.FontWeight.BOLD)),
            ],
            rows=[],
        )

        # Tab 6: Cảnh báo & Nhắc hạn
        txt_alert_date = ft.TextField(
            label="Ngày kiểm tra giả lập (YYYY-MM-DD)",
            width=220,
            value=datetime.now().strftime("%Y-%m-%d"),
            bgcolor=ft.Colors.WHITE,
        )
        txt_warn_days = ft.TextField(label="Báo trước hết hạn HĐ (ngày)", width=190, value="7", bgcolor=ft.Colors.WHITE)
        txt_grace_days = ft.TextField(label="Hạn nộp điện nước (ngày/tháng sau)", width=230, value="10", bgcolor=ft.Colors.WHITE)
        txt_alert_extend = ft.TextField(label="Gia hạn nhanh đến ngày", width=180, value="2027-12-31", bgcolor=ft.Colors.WHITE)
        tbl_contract_alerts = ft.DataTable(
            heading_row_color=ft.Colors.BLUE_GREY_50,
            columns=[
                ft.DataColumn(ft.Text("Mã HĐ", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Sinh viên", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Phòng", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Tình trạng", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Chi tiết", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Xử lý nhanh", weight=ft.FontWeight.BOLD)),
            ],
            rows=[],
        )
        tbl_bill_alerts = ft.DataTable(
            heading_row_color=ft.Colors.BLUE_GREY_50,
            columns=[
                ft.DataColumn(ft.Text("Phòng", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Tháng hóa đơn", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Số tiền nợ", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Tình trạng quá hạn", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("Xử lý nhanh", weight=ft.FontWeight.BOLD)),
            ],
            rows=[],
        )

        def refresh_alerts():
            try:
                check_dt_str = txt_alert_date.value.strip() or datetime.now().strftime("%Y-%m-%d")
                datetime.strptime(check_dt_str, "%Y-%m-%d")
                w_days = int(txt_warn_days.value)
                g_days = int(txt_grace_days.value)
            except ValueError:
                show_snack("Ngày kiểm tra (YYYY-MM-DD) hoặc số ngày cảnh báo không hợp lệ.", is_error=True)
                return

            c_alerts = service.get_contract_alerts(check_dt_str, w_days)
            b_alerts = service.get_overdue_bill_alerts(check_dt_str, g_days)
            kpi_alerts_val.value = str(len(c_alerts) + len(b_alerts))

            if c_alerts or b_alerts:
                alert_banner.visible = True
                alert_banner_text.value = (
                    f"CẢNH BÁO ({check_dt_str}): Có {len(c_alerts)} hợp đồng sắp/đã hết hạn "
                    f"và {len(b_alerts)} hóa đơn điện nước quá hạn thanh toán!"
                )
            else:
                alert_banner.visible = False

            tbl_contract_alerts.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(a["contract_id"]))),
                        ft.DataCell(ft.Text(a["student"])),
                        ft.DataCell(ft.Text(a["room_code"], weight=ft.FontWeight.BOLD)),
                        ft.DataCell(
                            ft.Text(
                                a["level"],
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.RED_700 if a["days_left"] < 0 else ft.Colors.ORANGE_800,
                            )
                        ),
                        ft.DataCell(ft.Text(a["detail"])),
                        ft.DataCell(
                            make_button(
                                "Gia hạn nhanh",
                                primary=True,
                                on_click=lambda e, cid=a["contract_id"]: handle_quick_extend(cid),
                            )
                        ),
                    ]
                )
                for a in c_alerts
            ]

            tbl_bill_alerts.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(b["room_code"], weight=ft.FontWeight.BOLD)),
                        ft.DataCell(ft.Text(b["billing_month"])),
                        ft.DataCell(ft.Text(f"{b['total_amount']:,.0f} đ", weight=ft.FontWeight.BOLD)),
                        ft.DataCell(ft.Text(b["detail"], color=ft.Colors.RED_700)),
                        ft.DataCell(
                            make_button(
                                "Thu tiền ngay",
                                primary=True,
                                on_click=lambda e, bid=b["bill_id"]: handle_pay_bill(bid),
                            )
                        ),
                    ]
                )
                for b in b_alerts
            ]

        def refresh_all_data():
            rooms = service.get_all_rooms()
            students = service.get_all_students()
            contracts = service.get_all_contracts()
            bills = service.get_all_bills()
            users = service.get_all_users()

            kpi_rooms_val.value = str(len(rooms))
            kpi_students_val.value = str(len(students))
            kpi_contracts_val.value = str(sum(1 for c in contracts if c.is_active == 1))

            tbl_rooms.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(r.room_code, weight=ft.FontWeight.BOLD)),
                        ft.DataCell(ft.Text(f"{r.current_occupancy} / {r.capacity}")),
                        ft.DataCell(ft.Text(f"{r.monthly_rent:,.0f} đ")),
                        ft.DataCell(
                            ft.Text(
                                r.status_text,
                                weight=ft.FontWeight.W_600,
                                color=ft.Colors.GREEN_700 if r.can_accommodate() else ft.Colors.RED_700,
                            )
                        ),
                    ]
                )
                for r in rooms
            ]

            tbl_students.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(s.student_code, weight=ft.FontWeight.W_600)),
                        ft.DataCell(ft.Text(s.full_name)),
                        ft.DataCell(ft.Text(s.phone or "-")),
                    ]
                )
                for s in students
            ]

            dd_student.options = [
                ft.dropdown.Option(str(s.student_id), f"{s.student_code} - {s.full_name}") for s in students
            ]
            dd_room.options = [
                ft.dropdown.Option(str(r.room_id), f"{r.room_code} ({r.current_occupancy}/{r.capacity} chỗ)")
                for r in rooms
            ]
            dd_bill_room.options = [ft.dropdown.Option(str(r.room_id), r.room_code) for r in rooms]

            tbl_contracts.rows = []
            for c in contracts:
                valid, _ = c.is_qr_valid()
                status_lbl = "Hiệu lực" if valid else ("Đã thanh lý" if c.is_active == 0 else "Hết hạn")
                tbl_contracts.rows.append(
                    ft.DataRow(
                        cells=[
                            ft.DataCell(ft.Text(str(c.contract_id))),
                            ft.DataCell(ft.Text(f"{c.student_code} - {c.student_name}")),
                            ft.DataCell(ft.Text(c.room_code, weight=ft.FontWeight.BOLD)),
                            ft.DataCell(ft.Text(f"{c.start_date} -> {c.end_date}")),
                            ft.DataCell(ft.Text(c.qr_token, selectable=True, weight=ft.FontWeight.BOLD)),
                            ft.DataCell(
                                ft.Text(
                                    status_lbl,
                                    weight=ft.FontWeight.W_600,
                                    color=ft.Colors.GREEN_700 if valid else ft.Colors.RED_700,
                                )
                            ),
                            ft.DataCell(
                                ft.Row(
                                    spacing=6,
                                    controls=[
                                        make_icon_button(
                                            icon=ft.Icons.QR_CODE_2,
                                            tooltip="Xem ảnh QR",
                                            on_click=lambda e, tok=c.qr_token: open_qr_image_dialog(tok),
                                        ),
                                        make_button(
                                            "Gia hạn",
                                            disabled=c.is_active == 0,
                                            on_click=lambda e, cid=c.contract_id: handle_extend(cid),
                                        ),
                                        make_button(
                                            "Thanh lý",
                                            danger=c.is_active == 1,
                                            disabled=c.is_active == 0,
                                            on_click=lambda e, cid=c.contract_id: handle_terminate(cid),
                                        ),
                                    ],
                                )
                            ),
                        ]
                    )
                )

            tbl_bills.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(b.room_code, weight=ft.FontWeight.BOLD)),
                        ft.DataCell(ft.Text(b.billing_month)),
                        ft.DataCell(ft.Text(f"{b.new_electric - b.old_electric} ({b.old_electric}->{b.new_electric})")),
                        ft.DataCell(ft.Text(f"{b.new_water - b.old_water} ({b.old_water}->{b.new_water})")),
                        ft.DataCell(ft.Text(f"{b.total_amount:,.0f} đ", weight=ft.FontWeight.BOLD)),
                        ft.DataCell(
                            ft.Text(
                                "Đã thu" if b.is_paid else "Chưa thu",
                                weight=ft.FontWeight.W_600,
                                color=ft.Colors.GREEN_700 if b.is_paid else ft.Colors.ORANGE_800,
                            )
                        ),
                        ft.DataCell(
                            make_button(
                                "Xác nhận thu",
                                primary=b.is_paid == 0,
                                disabled=b.is_paid == 1,
                                on_click=lambda e, bid=b.bill_id: handle_pay_bill(bid),
                            )
                        ),
                    ]
                )
                for b in bills
            ]

            tbl_users.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(u["user_id"]))),
                        ft.DataCell(ft.Text(u["username"], weight=ft.FontWeight.BOLD)),
                        ft.DataCell(ft.Text(u["role"])),
                        ft.DataCell(ft.Text(u["password_salt"], selectable=True)),
                        ft.DataCell(ft.Text(u["password_hash"], selectable=True)),
                    ]
                )
                for u in users
            ]
            refresh_alerts()
            page.update()

        def handle_add_room(e):
            try:
                ok, msg = service.add_room(txt_room_code.value, int(txt_capacity.value), float(txt_rent.value))
                show_snack(msg, is_error=not ok)
                if ok:
                    txt_room_code.value = ""
                    refresh_all_data()
            except ValueError:
                show_snack("Sức chứa và giá thuê phải là số hợp lệ.", is_error=True)

        def handle_add_student(e):
            ok, msg = service.add_student(txt_sv_code.value, txt_sv_name.value, txt_sv_phone.value)
            show_snack(msg, is_error=not ok)
            if ok:
                txt_sv_code.value = ""
                txt_sv_name.value = ""
                txt_sv_phone.value = ""
                refresh_all_data()

        def handle_create_contract(e):
            if not dd_student.value or not dd_room.value:
                show_snack("Vui lòng chọn sinh viên và phòng.", is_error=True)
                return
            ok, msg = service.create_contract(
                int(dd_student.value), int(dd_room.value), txt_start.value, txt_end.value
            )
            show_snack(msg, is_error=not ok)
            if ok:
                refresh_all_data()

        def handle_extend(contract_id: int):
            ok, msg = service.extend_contract(contract_id, txt_extend_date.value)
            show_snack(msg, is_error=not ok)
            if ok:
                refresh_all_data()

        def handle_quick_extend(contract_id: int):
            ok, msg = service.extend_contract(contract_id, txt_alert_extend.value)
            show_snack(msg, is_error=not ok)
            if ok:
                refresh_all_data()

        def handle_terminate(contract_id: int):
            ok, msg = service.terminate_contract(contract_id)
            show_snack(msg, is_error=not ok)
            refresh_all_data()

        def handle_check_qr(e):
            valid, info = service.check_qr_gate(txt_qr_input.value, txt_qr_date.value)
            qr_result_box.bgcolor = ft.Colors.GREEN_50 if valid else ft.Colors.RED_50
            qr_result_box.border = make_border(
                ft.Colors.GREEN_300 if valid else ft.Colors.RED_300, 1
            )
            qr_result_box.content = ft.Text(
                f"{'CHO PHÉP QUA CỔNG' if valid else 'TỪ CHỐI QUA CỔNG'}\n{info}",
                size=15,
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.GREEN_900 if valid else ft.Colors.RED_900,
            )
            page.update()

        def handle_create_bill(e):
            if not dd_bill_room.value:
                show_snack("Vui lòng chọn phòng cần tính điện nước.", is_error=True)
                return
            try:
                ok, msg = service.create_bill(
                    int(dd_bill_room.value),
                    txt_month.value,
                    int(txt_old_e.value),
                    int(txt_new_e.value),
                    int(txt_old_w.value),
                    int(txt_new_w.value),
                    float(txt_e_price.value),
                    float(txt_w_price.value),
                )
                show_snack(msg, is_error=not ok)
                if ok:
                    refresh_all_data()
            except ValueError:
                show_snack("Chỉ số điện/nước và đơn giá phải là số hợp lệ.", is_error=True)

        def handle_pay_bill(bill_id: int):
            service.mark_bill_paid(bill_id)
            show_snack("Đã cập nhật đã thu tiền hóa đơn.")
            refresh_all_data()

        def handle_refresh_alerts_btn(e):
            refresh_alerts()
            page.update()

        def handle_logout(e):
            current_user["username"] = None
            current_user["role"] = None
            page.controls.clear()
            page.add(build_auth_view())
            page.update()

        refresh_all_data()

        tab_specs = [
            (
                "1. Phòng & Sinh viên",
                ft.Icons.MEETING_ROOM,
                ft.Column(
                    scroll=ft.ScrollMode.AUTO,
                    spacing=14,
                    controls=[
                        make_section_card(
                            ft.Column(
                                spacing=12,
                                controls=[
                                    ft.Text("Quản lý Phòng ở", size=16, weight=ft.FontWeight.BOLD),
                                    ft.Row(
                                        wrap=True,
                                        spacing=10,
                                        controls=[
                                            txt_room_code,
                                            txt_capacity,
                                            txt_rent,
                                            make_button("Thêm phòng", on_click=handle_add_room, primary=True),
                                        ],
                                    ),
                                    tbl_rooms,
                                ],
                            )
                        ),
                        make_section_card(
                            ft.Column(
                                spacing=12,
                                controls=[
                                    ft.Text("Danh sách Sinh viên", size=16, weight=ft.FontWeight.BOLD),
                                    ft.Row(
                                        wrap=True,
                                        spacing=10,
                                        controls=[
                                            txt_sv_code,
                                            txt_sv_name,
                                            txt_sv_phone,
                                            make_button("Thêm sinh viên", on_click=handle_add_student, primary=True),
                                        ],
                                    ),
                                    tbl_students,
                                ],
                            )
                        ),
                    ],
                ),
            ),
            (
                "2. Xếp phòng & Hợp đồng",
                ft.Icons.ASSIGNMENT,
                ft.Column(
                    scroll=ft.ScrollMode.AUTO,
                    spacing=14,
                    controls=[
                        make_section_card(
                            ft.Column(
                                spacing=12,
                                controls=[
                                    ft.Text("Lập hợp đồng nội trú", size=16, weight=ft.FontWeight.BOLD),
                                    ft.Row(
                                        wrap=True,
                                        spacing=10,
                                        controls=[
                                            dd_student,
                                            dd_room,
                                            txt_start,
                                            txt_end,
                                            make_button("Lập hợp đồng", on_click=handle_create_contract, primary=True),
                                        ],
                                    ),
                                    ft.Row(
                                        wrap=True,
                                        spacing=10,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            txt_extend_date,
                                            ft.Text(
                                                "Chọn ngày gia hạn mới rồi bấm 'Gia hạn' ở hợp đồng cần gia hạn",
                                                size=12,
                                                color=ft.Colors.BLUE_GREY_600,
                                            ),
                                        ],
                                    ),
                                ],
                            )
                        ),
                        make_section_card(tbl_contracts),
                    ],
                ),
            ),
            (
                "3. Quét mã QR Cổng",
                ft.Icons.QR_CODE_SCANNER,
                ft.Column(
                    spacing=14,
                    controls=[
                        make_section_card(
                            ft.Column(
                                spacing=12,
                                controls=[
                                    ft.Text(
                                        "Kiểm tra quyền ra vào cổng ký túc xá bằng mã QR",
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Row(
                                        wrap=True,
                                        spacing=10,
                                        controls=[
                                            txt_qr_input,
                                            txt_qr_date,
                                            make_button("Kiểm tra QR", on_click=handle_check_qr, primary=True),
                                        ],
                                    ),
                                    qr_result_box,
                                ],
                            )
                        ),
                    ],
                ),
            ),
            (
                "4. Thu tiền Điện nước",
                ft.Icons.RECEIPT_LONG,
                ft.Column(
                    scroll=ft.ScrollMode.AUTO,
                    spacing=14,
                    controls=[
                        make_section_card(
                            ft.Column(
                                spacing=12,
                                controls=[
                                    ft.Text(
                                        "Ghi chỉ số & Tính tiền điện nước theo phòng",
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Row(
                                        wrap=True,
                                        spacing=10,
                                        controls=[dd_bill_room, txt_month, txt_old_e, txt_new_e, txt_old_w, txt_new_w],
                                    ),
                                    ft.Row(
                                        wrap=True,
                                        spacing=10,
                                        controls=[
                                            txt_e_price,
                                            txt_w_price,
                                            make_button("Lập hóa đơn", on_click=handle_create_bill, primary=True),
                                        ],
                                    ),
                                ],
                            )
                        ),
                        make_section_card(tbl_bills),
                    ],
                ),
            ),
            (
                "5. Bảo mật Salt & Hash",
                ft.Icons.SECURITY,
                ft.Column(
                    scroll=ft.ScrollMode.AUTO,
                    spacing=14,
                    controls=[
                        make_section_card(
                            ft.Column(
                                spacing=12,
                                controls=[
                                    ft.Text(
                                        "Bảng tài khoản lưu Salt riêng & Password Hash",
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    tbl_users,
                                ],
                            )
                        ),
                    ],
                ),
            ),
            (
                "6. Cảnh báo & Nhắc hạn",
                ft.Icons.NOTIFICATIONS_ACTIVE,
                ft.Column(
                    scroll=ft.ScrollMode.AUTO,
                    spacing=14,
                    controls=[
                        make_section_card(
                            ft.Column(
                                spacing=12,
                                controls=[
                                    ft.Text("Cấu hình mốc ngày kiểm tra cảnh báo", size=16, weight=ft.FontWeight.BOLD),
                                    ft.Row(
                                        wrap=True,
                                        spacing=10,
                                        controls=[
                                            txt_alert_date,
                                            txt_warn_days,
                                            txt_grace_days,
                                            txt_alert_extend,
                                            make_button("Lọc cảnh báo", on_click=handle_refresh_alerts_btn, primary=True),
                                        ],
                                    ),
                                ],
                            )
                        ),
                        make_section_card(
                            ft.Column(
                                spacing=10,
                                controls=[
                                    ft.Text(
                                        "Danh sách Hợp đồng sắp hết hạn / đã quá hạn",
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.Colors.ORANGE_900,
                                    ),
                                    tbl_contract_alerts,
                                ],
                            )
                        ),
                        make_section_card(
                            ft.Column(
                                spacing=10,
                                controls=[
                                    ft.Text(
                                        "Danh sách Hóa đơn điện nước quá hạn nộp",
                                        size=15,
                                        weight=ft.FontWeight.BOLD,
                                        color=ft.Colors.RED_900,
                                    ),
                                    tbl_bill_alerts,
                                ],
                            )
                        ),
                    ],
                ),
            ),
        ]

        tab_contents = [item[2] for item in tab_specs]
        active_tab_idx = {"value": 0}
        active_tab_body = ft.Container(content=tab_contents[0], expand=True)
        nav_row = ft.Row(wrap=True, spacing=8)

        def rebuild_nav_buttons():
            btns = []
            for idx, (title, ic, _) in enumerate(tab_specs):
                is_selected = idx == active_tab_idx["value"]
                btns.append(
                    make_button(
                        title,
                        icon=ic,
                        primary=is_selected,
                        on_click=lambda e, i=idx: switch_tab_by_index(i),
                    )
                )
            nav_row.controls = btns

        def switch_tab_by_index(idx: int):
            if 0 <= idx < len(tab_contents):
                active_tab_idx["value"] = idx
                active_tab_body.content = tab_contents[idx]
                rebuild_nav_buttons()
                page.update()

        rebuild_nav_buttons()

        header_bar = ft.Container(
            bgcolor=ft.Colors.WHITE,
            border_radius=14,
            padding=14,
            border=make_border(ft.Colors.BLUE_GREY_100, 1),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        spacing=10,
                        controls=[
                            ft.Icon(ft.Icons.APARTMENT, color=ft.Colors.BLUE_700, size=26),
                            ft.Text("DORMHUB SYSTEM", size=19, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900),
                        ],
                    ),
                    ft.Row(
                        spacing=10,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Container(
                                padding=make_padding_symmetric(horizontal=10, vertical=5),
                                border_radius=20,
                                bgcolor=ft.Colors.BLUE_50,
                                content=ft.Text(
                                    f"{current_user['username']} • {current_user['role']}",
                                    size=12,
                                    weight=ft.FontWeight.W_600,
                                    color=ft.Colors.BLUE_800,
                                ),
                            ),
                            make_button("Đăng xuất", icon=ft.Icons.LOGOUT, on_click=handle_logout),
                        ],
                    ),
                ],
            ),
        )

        welcome_card = ft.Container(
            bgcolor="#EAF2FF",
            border_radius=14,
            padding=14,
            border=make_border(ft.Colors.BLUE_100, 1),
            content=ft.Row(
                spacing=14,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    make_illustration_card(ROOM_QR_IMG, 110, 74, ft.Icons.QR_CODE_2, ft.Colors.BLUE_700),
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text(
                                f"Xin chào, {current_user['username']}!",
                                size=16,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.BLUE_900,
                            ),
                            ft.Text(
                                "Theo dõi phòng ở, hợp đồng nội trú, mã QR cổng, hóa đơn điện nước và cảnh báo quá hạn.",
                                size=12,
                                color=ft.Colors.BLUE_GREY_700,
                            ),
                        ],
                    ),
                ],
            ),
        )

        kpi_row = ft.Row(
            spacing=12,
            controls=[
                make_kpi_card("Tổng số phòng", kpi_rooms_val, ft.Icons.MEETING_ROOM, ft.Colors.BLUE_700),
                make_kpi_card("Sinh viên", kpi_students_val, ft.Icons.GROUPS, ft.Colors.INDIGO_700),
                make_kpi_card("HĐ hiệu lực", kpi_contracts_val, ft.Icons.VERIFIED_USER, ft.Colors.TEAL_700),
                make_kpi_card("Cảnh báo hạn", kpi_alerts_val, ft.Icons.NOTIFICATIONS_ACTIVE, ft.Colors.RED_700),
            ],
        )

        return ft.Column(
            expand=True,
            spacing=12,
            controls=[
                header_bar,
                welcome_card,
                kpi_row,
                alert_banner,
                nav_row,
                active_tab_body,
            ],
        )

    page.add(build_auth_view())


if __name__ == "__main__":
    ft.run(main)