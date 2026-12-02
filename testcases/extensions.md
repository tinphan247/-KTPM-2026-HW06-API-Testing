# Student-added extensions

Mỗi API có **5 extension** do sinh viên tự bổ sung sau khi audit bộ AI-generated.
Cột "Why" giải thích lý do và giá trị kiểm thử; cột "Postman" cho biết case đã có trong
collection hay chỉ chạy bằng probe.

## A. `POST /api/login` (Pool A)

| ID | Extension | Expected | Why | Postman |
|---|---|---|---|---|
| EXT-L01 | Lockout trên tài khoản mới, gửi sai liên tiếp 3 lần | Lần 1–2: 401; lần 3: 403 | AI chỉ nói "lockout" mà không nêu ngưỡng; cần đo đúng FR-02 và tránh dùng tài khoản đã bị ảnh hưởng bởi test khác | Probe (`reports/Bug_Report.md#bug-10`) |
| EXT-L02 | Đo thời lượng khóa bằng `locked_until − now` | ≈ 30s | Kiểm tra giá trị thời gian thực trong DB, không chỉ status code; phát hiện 180s | Probe |
| EXT-L03 | Login trả về object `user` — kiểm tra `password`, `reset_token` | Không có hai field này | AI không nghĩ tới data leakage trong response thành công; đây là SEC-01 | `50_Known_Bugs / K01` |
| EXT-L04 | Email hợp lệ nhưng viết hoa toàn bộ | 401 (theo đặc tả, so khớp chính xác) | Kiểm tra giả định case-sensitivity của email; nếu SUT chấp nhận thì ghi nhận khác biệt đặc tả | Probe |
| EXT-L05 | Đăng nhập thành công sau 1 lần sai | 200, `login_attempts` reset 0 | Bổ sung reset-counter — AI bỏ sót nhánh thành công sau thất bại | `10_Login / L02` + probe DB |

## B. `POST /api/checkout` (Pool B)

| ID | Extension | Expected | Why | Postman |
|---|---|---|---|---|
| EXT-C01 | Client gửi `total_amount = 1` cho giỏ 1.000.000 | Server tính lại 1.000.000 hoặc 400 | AI không kiểm tra server có tin client không; đây là lỗi giá nghiêm trọng | `20_Checkout / C05b` |
| EXT-C02 | Giỏ rỗng | 400 | AI có case "empty cart" nhưng chỉ dừng ở ý tưởng; cần chạy sau khi reset DB | `20_Checkout / C04` |
| EXT-C03 | Giỏ còn hàng sau checkout | `[]` | Kiểm tra tính nhất quán giỏ hàng và rủi ro đơn trùng | `20_Checkout / C06` |
| EXT-C04 | `total_amount` âm | 400 | Boundary dưới; AI xếp P2, sinh viên nâng P1 vì ảnh hưởng tài chính | `20_Checkout / C03` |
| EXT-C05 | Checkout khi chưa đăng nhập | 401 | Xác nhận auth thực sự được enforce, không chỉ ở UI | `20_Checkout / C01` |

## C. `PUT /api/admin/orders/:id/status` (Pool C)

| ID | Extension | Expected | Why | Postman |
|---|---|---|---|---|
| EXT-A01 | User token gọi API admin | 403 | AI liệt kê nhưng chưa chứng minh; đây là SEC-03 | `30_Admin / A01` |
| EXT-A02 | `canceled → delivered` | 400 | Trạng thái cuối; AI có bảng transition nhưng thiếu case thực thi | `30_Admin / A02` |
| EXT-A03 | Chuỗi leo thang: sửa `role` → login lại → gọi admin | Role vẫn `user`; admin API 403 | Kết hợp SEC-06 + SEC-03; AI tách rời hai lỗi | `40_Security / S01b`, `S03` |
| EXT-A04 | Order id không tồn tại | 404 | Kiểm tra error handling, tránh 500 | Probe |
| EXT-A05 | Hai admin đổi trạng thái đồng thời | 200 một lần, lần sau 400 | Kiểm tra race condition/state consistency | `scripts/probe_ext_a05.py` (`evidence/ext-a05-concurrency.md`: 2x 200 TOCTOU race) |

## Tổng hợp

- Tổng extension: **15** (5/API), vượt yêu cầu tối thiểu.
- **9** extension đã có trong Postman collection và được chạy bằng Newman.
- **6** extension chạy bằng probe thủ công vì cần thao tác DB, thời gian, hoặc concurrency.
- Mọi extension đều có lý do gắn với FR/SEC cụ thể, không trùng với case AI.
