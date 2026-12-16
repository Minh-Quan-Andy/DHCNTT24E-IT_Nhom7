# 🏢 DormHub System – Hệ thống Quản lý Ký túc xá

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flet](https://img.shields.io/badge/UI-Flet%201.x-02569B.svg)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57.svg)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)

**DormHub System** là ứng dụng quản lý ký túc xá sinh viên được xây dựng theo kiến trúc hướng đối tượng (**OOP**) kết hợp phân lớp rõ ràng (**Domain – Database – Service – Presentation/API**). Hệ thống hỗ trợ quản lý phòng ở, sinh viên, hợp đồng nội trú, kiểm soát ra/vào cổng bằng mã **QR động**, tính tiền điện nước hàng tháng, cảnh báo quá hạn và bảo mật mật khẩu bằng kỹ thuật **Salt + SHA-256 Hashing**.

---

## 📋 Mục lục
- [1. Tính năng nổi bật](#-1-tính-năng-nổi-bật)
- [2. Kiến trúc thư mục dự án](#-2-kiến-trúc-thư-mục-dự-án)
- [3. Hướng dẫn cài đặt & Chạy ứng dụng](#-3-hướng-dẫn-cài-đặt--chạy-ứng-dụng)
  - [Cách 1: Chạy bằng Docker Compose (Khuyên dùng cho API & Swagger)](#cách-1-chạy-bằng-docker-compose-khuyên-dùng-cho-api--swagger)
  - [Cách 2: Chạy trực tiếp trên máy cục bộ (Giao diện Desktop Flet & API)](#cách-2-chạy-trực-tiếp-trên-máy-cục-bộ-giao-diện-desktop-flet--api)
- [4. Tài khoản mặc định & Quy tắc nghiệp vụ](#-4-tài-khoản-mặc-định--quy-tắc-nghiệp-vụ)
- [5. Kiểm thử tự động & Độ bao phủ (Pytest)](#-5-kiểm-thử-tự-động--độ-bao-phủ-pytest)
- [6. Minh chứng & Tài liệu báo cáo](#-6-minh-chứng--tài-liệu-báo-cáo)

---

## ✨ 1. Tính năng nổi bật

1. **Bảo mật xác thực với Salt & Hash (`Admin` / `Staff`)**:
   - Mỗi tài khoản được sinh chuỗi `password_salt` ngẫu nhiên riêng biệt trước khi băm bằng `SHA-256`, chống tấn công Rainbow Table.
2. **Quản lý Phòng ở & Sinh viên**:
   - Thêm/theo dõi danh sách phòng, sức chứa tối đa, số người đang ở thực tế và trạng thái (`Còn chỗ` / `Đã đầy`).
   - Quản lý hồ sơ sinh viên theo mã số sinh viên (MSSV) duy nhất.
3. **Xếp phòng & Quản lý Hợp đồng nội trú**:
   - Tự động kiểm tra ràng buộc sức chứa phòng và kiểm tra sinh viên không được đồng thời đứng tên 2 hợp đồng còn hiệu lực.
   - Hỗ trợ gia hạn hợp đồng, thanh lý hợp đồng và sinh mã QR định danh riêng (`DORM-XXXXXXXXXX`) kèm ảnh QR.
4. **Kiểm soát ra/vào cổng bằng QR (Chức năng đặc thù)**:
   - Xác thực quyền qua cổng theo mã QR và mốc ngày kiểm tra thực tế hoặc giả lập; tự động từ chối nếu hợp đồng hết hạn hoặc đã thanh lý.
5. **Ghi chỉ số & Thu tiền Điện nước**:
   - Kiểm tra chỉ số mới không nhỏ hơn chỉ số cũ, tự động tính tiền điện/nước theo đơn giá, chống lập trùng hóa đơn cùng phòng trong cùng tháng và cập nhật trạng thái thanh toán.
6. **Hệ thống Cảnh báo & Nhắc hạn**:
   - Tự động lọc danh sách hợp đồng sắp hết hạn / đã quá hạn và hóa đơn điện nước quá hạn nộp theo số ngày cấu hình, hỗ trợ thao tác gia hạn nhanh hoặc xác nhận thu tiền ngay.

---

## 📁 2. Kiến trúc thư mục dự án

```text
BTL_QuanLy_KyTucXa/
├── assets/                     # Tài nguyên hình ảnh minh họa giao diện (dorm_campus.png, dorm_room_qr.png)
├── database/
│   └── db_manager.py           # Kết nối SQLite, khởi tạo bảng và dữ liệu mẫu
├── models/                     # Tầng Domain (Room, Student, Contract, UtilityBill, User...)
├── services/
│   └── dorm_service.py         # Tầng nghiệp vụ, kiểm tra ràng buộc, QR, Salt/Hash, cảnh báo
├── tests/                      # Bộ kiểm thử tự động bằng Pytest
├── MinhChung/                  # Ảnh chụp minh chứng (.png) và file link-video.txt
├── .github/workflows/          # Cấu hình CI chạy kiểm thử tự động trên GitHub Actions
├── api.py                      # RESTful API & Swagger UI (FastAPI)
├── main.py                     # Giao diện Desktop UI hiện đại (Flet 1.x)
├── Dockerfile                  # Đóng gói container ứng dụng
├── docker-compose.yml          # Khởi chạy dịch vụ qua Docker Compose
├── requirements.txt            # Danh sách thư viện Python phụ thuộc
└── README.md                   # Tài liệu hướng dẫn dự án
```

---

## 🚀 3. Hướng dẫn cài đặt & Chạy ứng dụng

### Cách 1: Chạy bằng Docker Compose (Khuyên dùng cho API & Swagger)

1. Đảm bảo máy đã cài đặt **Docker Desktop**.
2. Tại thư mục gốc của dự án, mở Terminal và chạy lệnh:
   ```bash
   docker compose up --build
   ```
3. Truy cập tài liệu API tương tác (**Swagger UI**) tại trình duyệt:
   - URL: `http://localhost:8000/docs`
4. Để dừng hệ thống:
   ```bash
   docker compose down
   ```

---

### Cách 2: Chạy trực tiếp trên máy cục bộ (Giao diện Desktop Flet & API)

1. **Tạo và kích hoạt môi trường ảo (khuyên dùng Python 3.11+)**:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS / Linux:
   source .venv/bin/activate
   ```

2. **Cài đặt các thư viện cần thiết**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Khởi chạy giao diện Desktop (Flet UI)**:
   ```bash
   python main.py
   ```

4. **Khởi chạy máy chủ API (FastAPI + Swagger UI)**:
   ```bash
   uvicorn api:app --reload --port 8000
   ```
   Sau đó mở trình duyệt tại `http://127.0.0.1:8000/docs`.

---

## 🔐 4. Tài khoản mặc định & Quy tắc nghiệp vụ

| Vai trò | Tên đăng nhập | Mật khẩu | Quyền hạn chính |
| :--- | :--- | :--- | :--- |
| **Quản lý KTX (Admin)** | `admin` | `123456` | Toàn quyền quản lý phòng, sinh viên, hợp đồng, QR cổng, điện nước, bảo mật Salt & cảnh báo |
| **Nhân viên (Staff)** | `staff` | `123456` | Vận hành xếp phòng, quét QR cổng, ghi chỉ số điện nước và theo dõi nhắc hạn |

> **Lưu ý kiểm thử nghiệp vụ:** Hệ thống sẽ tự động chặn và trả về thông báo lỗi rõ ràng nếu vi phạm các quy tắc như: xếp sinh viên vào phòng đã đủ sức chứa, tạo hợp đồng mới khi sinh viên đang có hợp đồng hiệu lực, nhập chỉ số điện/nước mới nhỏ hơn chỉ số cũ, hoặc dùng mã QR của hợp đồng đã hết hạn/thanh lý.

---

## 🧪 5. Kiểm thử tự động & Độ bao phủ (Pytest)

Chạy toàn bộ bộ kiểm thử đơn vị và kiểm thử tích hợp nghiệp vụ bằng lệnh:

```bash
pytest -v
```

Chạy kiểm thử kèm báo cáo độ bao phủ mã nguồn (**Code Coverage**):

```bash
pytest --cov=models --cov=services --cov=database --cov-report=term-missing
```

---

## 📂 6. Minh chứng & Tài liệu báo cáo

Thư mục `MinhChung/` lưu trữ đầy đủ bằng chứng vận hành và quy trình phát triển nhóm:
- `MinhChung/link-video.txt`: Đường dẫn video demo quay bằng ScreenPal (5–10 phút, chế độ xem công khai).
- `MinhChung/01-swagger.png`: Giao diện tài liệu API Swagger.
- `MinhChung/02-dang-nhap-admin.png`: Giao diện đăng nhập & vận hành hệ thống DormHub.
- `MinhChung/03-ket-qua-kiem-thu-coverage.png`: Kết quả chạy `pytest` và độ bao phủ mã nguồn.
- `MinhChung/04-github-actions.png`: Trạng thái CI/CD chạy thành công trên GitHub Actions.
- `MinhChung/05-pull-requests.png`: Danh sách Pull Request làm việc nhóm trên GitHub.
- `MinhChung/06-contributors.png`: Biểu đồ đóng góp thành viên (*Insights → Contributors*).