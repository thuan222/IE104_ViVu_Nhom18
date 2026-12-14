# IE104_ViVu_Nhom18

## [Mở ViVu trên Vercel để đặt vé thử](https://vivu-ie104-nhom18.vercel.app/)

### Cách đặt vé thử

1. Chọn **Đăng nhập → Đăng ký ngay**, nhập họ tên, số điện thoại, email và mật khẩu, rồi bấm **Tạo tài khoản**.
2. Chọn điểm đi, điểm đến, ngày khởi hành và số khách. Bấm **Tìm chuyến xe**, rồi bấm **Chọn chuyến**.
3. Chọn ghế còn trống và điểm đón, sau đó bấm **Thông tin hành khách**.
4. Kiểm tra thông tin, chọn **Thanh toán tại nhà xe** cho vé thử, tích ô đồng ý điều khoản và bấm **Xác nhận đặt vé**. Mã vé sẽ hiện ở màn hình **Đặt vé thành công!**

ViVu là đồ án mô phỏng đặt vé xe liên tỉnh. Tuyến, chuyến và thanh toán dùng dữ liệu minh họa.

## Khởi động
Clone hoặc tải mã nguồn từ GitHub, sau đó mở CHAY-WEB.bat ở thư mục gốc. Máy cần Python 3.10 trở lên. Truy cập http://localhost:8000 và giữ cửa sổ máy chủ đang chạy.
Có thể chạy: python -X utf8 server.py --open-browser
Nếu cổng 8000 bận: python -X utf8 server.py --port 8001 --open-browser
Website không cần Node.js hoặc thư viện Python bổ sung để chạy.

## Tài khoản khởi tạo khi chạy cục bộ
- Quản trị: admin@vivu.vn / Admin@123
- Khách hàng: khach@vivu.vn / Khach@123
Khách có thể đăng ký tài khoản riêng. Đổi mật khẩu tại Tài khoản hoặc Cài đặt > Bảo mật tài khoản. Thông tin mẫu không được hiển thị trên giao diện đăng nhập.

## Chức năng
- Một chiều/khứ hồi, 1–6 hành khách, tự chọn đủ ghế cho mỗi chiều.
- 26 địa điểm, 40 cặp tuyến hai chiều, 12 chuyến mỗi tuyến mỗi ngày, lịch 91 ngày tính từ ngày khởi động.
- Tìm nhà xe không dấu, 8 khoảng giờ, sắp xếp, đổi ngày, xóa bộ lọc, lưu 5 tuyến tìm gần đây.
- Thanh toán online mô phỏng hoặc tại nhà xe. Mã VIVU10 giảm 10%, tối đa 100.000đ.
- Khách gửi xác nhận mô phỏng và quản trị ghi nhận thanh toán trong hệ thống.
- Tìm vé theo mã/điểm đến/nhà xe; lọc Sắp đi, Đã đi, Đã hủy; tra cứu, in riêng từng vé và hủy trước giờ đi ít nhất 2 giờ.
- Quản trị tìm kiếm, phân trang 25 dòng, thêm/ẩn chuyến, sửa giá, xác nhận thanh toán, hoàn tiền, xuất CSV.
- Giao diện sáng/tối/theo thiết bị, thanh toán ưu tiên, xe khách chạy khi chuyển trang, tùy chọn giảm chuyển động.
- Giữ avatar xe khách cũ; hình lớn ViVu trên trang chủ; 26 ảnh chụp địa danh được lưu trong mã nguồn.
- Điều khoản đặt vé, hủy vé và quyền riêng tư có trang riêng.

## Dữ liệu
SQLite nằm tại data/vivu.db. Gói gửi bạn bè không chứa cơ sở dữ liệu cá nhân; dữ liệu được khởi tạo khi chạy lần đầu. Không ghi đè hoặc xóa data khi cập nhật trên máy đang dùng.

## Kiểm thử
python -X utf8 test_api.py : 52 kiểm thử API
node test_filters.cjs : 16
node test_preferences.cjs : 17
node test_navigation.cjs : 5
node test_booking_tools.cjs : 18
node test_print.cjs : 3
Tổng cộng 127 kiểm thử tự động. Kết quả và kiểm tra trình duyệt ở docs/test-*.txt. Node.js chỉ cần khi chạy các kiểm thử JavaScript.

## Báo cáo
Báo cáo Word gốc nằm trong gói nộp của nhóm. Nguồn ảnh được ghi trong docs/NGUON-ANH.txt.

## Mã nguồn và chia sẻ
GitHub lưu mã nguồn; ứng dụng Python cần máy chủ hỗ trợ Python để chạy qua Internet. Khi gửi bạn bè, gửi cả gói ZIP, giải nén toàn bộ rồi mở CHAY-WEB.bat.

Kiểm tra trạng thái chờ: node test_loading.cjs (16 tình huống, không làm chậm phản hồi dữ liệu).

## Triển khai Railway

Tạo một dịch vụ từ nhánh `main` của repo, gắn một Volume tại `/data`, rồi tạo tên miền HTTPS trong **Settings → Networking**. Railway chạy `hosting.py` theo Dockerfile và dùng `/api/meta` để kiểm tra dịch vụ sẵn sàng. SQLite được tạo trên Volume đã gắn để lưu vé qua các lần triển khai.

Người dùng đăng ký tài khoản trên web. Bản hosting tắt hai tài khoản mẫu. Nếu cần trang quản trị, đặt `VIVU_ADMIN_EMAIL` và `VIVU_ADMIN_PASSWORD` (ít nhất 16 ký tự) trong biến bí mật của dịch vụ trước khi khởi động. Lần khởi động đầu tiên tạo tài khoản với địa chỉ đó. Các lần khởi động sau giữ nguyên mật khẩu đã đặt. Sau khi tài khoản được tạo, có thể gỡ hai biến khỏi hosting.

## Triển khai Vercel

Import repo và chọn **Flask** trong Vercel. Trong **Storage**, kết nối một cơ sở dữ liệu **Neon Postgres** cho môi trường **Production**. Chọn vùng Singapore nếu có. Bản deploy đọc `DATABASE_URL` hoặc `POSTGRES_URL` do tích hợp cung cấp. Nếu kết nối sau lần deploy đầu tiên, hãy triển khai lại để nạp biến môi trường.

Mở `/api/meta` để kiểm tra kết nối và khởi tạo lịch chuyến. Người dùng đăng ký và đặt vé mô phỏng qua tên miền `vercel.app`. Bản Vercel dùng PostgreSQL, tắt các tài khoản mẫu và hỗ trợ tạo quản trị viên bằng hai biến bí mật như trên.
