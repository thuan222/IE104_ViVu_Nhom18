# ViVu – Đặt vé xe liên tỉnh

ViVu là website mô phỏng đặt vé xe khách liên tỉnh của **Nhóm 18, môn IE104**. Người dùng có thể tìm chuyến, chọn ghế, nhận mã vé và quản lý lịch trình. Tuyến, chuyến và giá vé là dữ liệu minh họa. Các bước thanh toán và hoàn tiền đều được mô phỏng.

[**Dùng thử ViVu trên Vercel**](https://vivu-ie104-nhom18.vercel.app/)

## Đặt vé thử

1. Mở **Đăng nhập → Đăng ký ngay** để tạo tài khoản.
2. Chọn tuyến, ngày đi và số hành khách rồi bấm **Tìm chuyến xe**. Bạn có thể thử tuyến **TP. Hồ Chí Minh → Đà Lạt**.
3. Bấm **Chọn chuyến**, chọn ghế và điểm đón, rồi mở **Thông tin hành khách**. Với vé khứ hồi, chọn chuyến và ghế cho cả hai chiều.
4. Kiểm tra thông tin, chọn **Thanh toán tại nhà xe**, tích ô đồng ý điều khoản và bấm **Xác nhận đặt vé**. Mã vé hiển thị trên màn hình **Đặt vé thành công!**.

## Chức năng chính

- **Tìm chuyến và đặt vé** — Chọn một chiều hoặc khứ hồi cho 1–6 hành khách, lọc theo nhà xe và giờ khởi hành, sau đó chọn ghế trên sơ đồ xe.
- **Quản lý vé** — Xem lại vé trong **Vé & lịch trình**, tra cứu theo mã, in từng vé và hủy vé trước giờ khởi hành ít nhất 2 giờ.
- **Quản trị** — Thêm hoặc ẩn chuyến, chỉnh giá, ghi nhận thanh toán và hoàn tiền mô phỏng, xuất danh sách đơn đặt vé ra CSV.

## Chạy trên máy

Cần **Python 3.10 trở lên**. Clone repo hoặc tải ZIP từ GitHub và giải nén toàn bộ. Trên Windows, mở [CHAY-WEB.bat](CHAY-WEB.bat). Bạn cũng có thể chạy lệnh sau từ thư mục gốc của repo.

```bash
python -X utf8 server.py --open-browser
```

Mở [http://localhost:8000](http://localhost:8000) và giữ cửa sổ máy chủ chạy. Nếu cổng 8000 đang được dùng, thêm `--port 8001` rồi mở `http://localhost:8001`. Trên máy dùng lệnh `python3`, thay `python` bằng `python3`.

Bản cục bộ dùng thư viện chuẩn của Python và tự tạo cơ sở dữ liệu SQLite tại `data/vivu.db`. Giữ thư mục `data/` khi cập nhật mã nguồn để giữ lại tài khoản và vé đã lưu.

| Vai trò | Email mẫu khi chạy cục bộ | Mật khẩu mẫu |
| --- | --- | --- |
| Khách hàng | `khach@vivu.vn` | `Khach@123` |
| Quản trị viên | `admin@vivu.vn` | `Admin@123` |

## Cấu trúc thư mục

| Thư mục | Nội dung |
| --- | --- |
| [`public/`](public/) | Giao diện HTML, CSS, JavaScript và ảnh địa danh |
| [`backend/`](backend/) | API đặt vé, lưu trữ dữ liệu và máy chủ Railway |
| [`tests/`](tests/) | Kiểm thử API và JavaScript |
| [`docs/`](docs/) | [Hướng dẫn gửi bản ZIP](docs/HUONG-DAN-GUI-BAN.txt), kết quả kiểm thử và [nguồn ảnh](docs/NGUON-ANH.txt) |

[`server.py`](server.py) khởi động bản cục bộ. [`app.py`](app.py) là điểm khởi động của Flask trên Vercel.

## Kiểm thử

Chạy bộ kiểm thử API từ thư mục gốc. Bộ kiểm thử tự khởi động máy chủ và dùng cơ sở dữ liệu tạm.

```bash
python -X utf8 tests/test_api.py
```

Cài thêm Node.js để chạy các kiểm thử JavaScript.

```bash
node tests/test_filters.cjs
node tests/test_preferences.cjs
node tests/test_navigation.cjs
node tests/test_booking_tools.cjs
node tests/test_print.cjs
node tests/test_loading.cjs
```

## Triển khai

- **Vercel** dùng cấu hình Flask trong [`vercel.json`](vercel.json). Kết nối PostgreSQL (ví dụ Neon) qua biến môi trường `DATABASE_URL` hoặc `POSTGRES_URL`.
- **Railway** dùng [`Dockerfile`](Dockerfile) và [`railway.toml`](railway.toml). Gắn volume tại `/data` để lưu SQLite qua các lần triển khai.

Sau khi triển khai, mở `/api/meta` để kiểm tra API. Trên bản triển khai, khách tự đăng ký tài khoản. Để khởi tạo quản trị viên, đặt hai biến môi trường `VIVU_ADMIN_EMAIL` và `VIVU_ADMIN_PASSWORD` trước khi khởi động. Mật khẩu phải dài ít nhất 16 ký tự.
