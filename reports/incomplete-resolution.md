# Resolution of 18 INCOMPLETE AI-Generated Cases

Trong quá trình audit 105 test case do AI sinh ra, **18 case** được gắn nhãn `INCOMPLETE` vì oracle mơ hồ (`200 or 400`, `400 or 413`), thiếu assertion hậu điều kiện, hoặc dựa trên giả định ngoài spec. Bảng dưới đây chốt **Resolved Oracle / Assertion** cho từng case dựa trên `eshop-sut/api_specification.md`, `README.md`, và hành vi thực tế của `eshop-sut/backend/server.js` (giữ nguyên nhãn audit gốc `INCOMPLETE` để bảo toàn tính trung thực của AI Audit).

| TC_ID | API | Lý do INCOMPLETE ban đầu | Resolved Oracle & Concrete Assertion |
|---|---|---|---|
| `A-LOGIN-010` | `POST /api/login` | Không có giới hạn độ dài email trong spec | `401` (spec không giới hạn độ dài; query SQLite không khớp trả `401`) |
| `A-LOGIN-019` | `POST /api/login` | Không rõ field lạ bị bỏ qua hay từ chối | `200` nếu email/password hợp lệ (`server.js` destructure `{ email, password }`, bỏ qua field lạ), `401` nếu sai |
| `A-LOGIN-022` | `POST /api/login` | Spec không quy định mã lỗi sai `Content-Type` | Chuẩn HTTP: `415` hoặc `400`; hành vi SUT thực tế: `bodyParser.json()` bỏ qua `text/plain` -> `500` TypeError |
| `A-LOGIN-028` | `POST /api/login` | Chỉ assert status `200`, thiếu kiểm tra JWT/role | `200` + `token` khớp regex JWT 3 phần + `user.role` thuộc `['user','admin']` + không có `password`/`reset_token` |
| `A-LOGIN-035` | `POST /api/login` | Oracle `200 or 400` không xác định | `200` khi credentials hợp lệ (bỏ qua `__unknown`) |
| `B-CHECKOUT-004` | `POST /api/checkout` | Spec không cấm số thập phân | `200` (SQLite lưu `REAL`); cần chốt thêm với PO nếu nghiệp vụ chỉ cho số nguyên VND |
| `B-CHECKOUT-009` | `POST /api/checkout` | Không có ngưỡng tối đa `total_amount` | `200` theo schema hiện tại; nếu tính theo giỏ hàng thì phụ thuộc tồn kho/hạn mức |
| `B-CHECKOUT-018` | `POST /api/checkout` | Không có max length `shipping_address` | `200` (cột `TEXT` trong SQLite không giới hạn) |
| `B-CHECKOUT-019` | `POST /api/checkout` | Chỉ assert `200`, chưa kiểm tra XSS escaping | `200` khi tạo đơn + kiểm tra `GET /api/orders/:id` và Admin UI escape `<script>` (không thực thi XSS) |
| `B-CHECKOUT-020` | `POST /api/checkout` | Mass assignment cần assert field bị bỏ qua | `200` + `GET /api/orders/:id` phải có `status === 'pending'` và `user_id === currentUser.id` |
| `B-CHECKOUT-026` | `POST /api/checkout` | Thiếu assert giỏ rỗng sau checkout | Sau `POST /api/checkout` `200`, `GET /api/cart` phải trả `[]` (đã thực thi ở `20_Checkout/C06` -> FAIL, `BUG-04`) |
| `B-CHECKOUT-030` | `POST /api/checkout` | Concurrency chỉ assert `200`, thiếu idempotency | Gửi 2 request đồng thời: tối đa 1 đơn được tạo (`200`), request thứ 2 trả `400` vì giỏ đã rỗng |
| `B-CHECKOUT-033` | `POST /api/checkout` | Oracle `200 or 400` không xác định | `200` (`server.js` bỏ qua `__unknown`, tạo đơn `pending`) |
| `B-CHECKOUT-034` | `POST /api/checkout` | Oracle `400 or 413` không xác định | `413 Payload Too Large` nếu payload > `100kb` (limit mặc định của `bodyParser.json()`), ngược lại `200`/`400` |
| `C-ORDER-031` | `PUT /api/admin/orders/:id/status` | Concurrency chỉ assert `200`, thiếu state cuối | Đã hiện thực thành `EXT-A05`: 2 request đồng thời `pending -> confirmed` kỳ vọng 1 lần `200`, 1 lần `400`, state cuối `confirmed` |
| `C-ORDER-033` | `PUT /api/admin/orders/:id/status` | Spec không quy định mã lỗi sai `Content-Type` | Chuẩn HTTP: `415`/`400`; hành vi SUT thực tế: `500` TypeError do `req.body` undefined |
| `C-ORDER-034` | `PUT /api/admin/orders/:id/status` | Oracle `200 or 400` không xác định | `200` (bỏ qua `__unknown`, cập nhật `status = 'confirmed'`) |
| `C-ORDER-035` | `PUT /api/admin/orders/:id/status` | Oracle `400 or 413` không xác định | `413 Payload Too Large` nếu payload > `100kb`, ngược lại `400`/`200` |
