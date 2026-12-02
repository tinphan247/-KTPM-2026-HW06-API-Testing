# AI Audit Report — HW06

**Sinh viên:** 23120372 — Phan Trung Tín  
**Lớp:** Kiểm thử phần mềm — CQ2023/31  
**Công cụ AI:** OpenCode — model DeepSeek V4.1 Flash Free  
**Nguyên tắc:** AI chỉ tạo draft; sinh viên review, sửa và chịu trách nhiệm. Không có kết quả execution nào do AI tự bịa.

> **Lưu ý:** Các entry dưới đây ghi lại các phiên hỗ trợ thực tế. Sinh viên cần bổ sung các phiên AI khác (nếu có) và cập nhật cột "Human review" sau khi tự kiểm tra.

---

## AI-001 — Đọc yêu cầu và viết SPEC

| Trường | Nội dung |
|---|---|
| Tool/Model | OpenCode — DeepSeek V4.1 Flash Free |
| Date/time | 2026-12-02 15:40 (UTC+7) |
| Task | Đọc PDF HW06, đọc README/api spec/source SUT, viết spec thực thi |
| Prompt | "Đọc yêu cầu bài tập api testing viết spec thực hiện yêu cầu" |
| Output | `SPEC.md` (~1.500 dòng): chọn 3 API, pipeline, test design, Postman/Newman, CI/CD, Agent Skill, AI audit, packaging |
| Human review | **Pending** — sinh viên đọc lại, xác nhận API selection và các giả thuyết bug |

**Raw log:** `ai-audit/raw/AI-001.md`

---

## AI-002 — Chốt thông tin và scaffold repo

| Trường | Nội dung |
|---|---|
| Tool/Model | OpenCode — DeepSeek V4.1 Flash Free |
| Date/time | 2026-12-02 15:53 (UTC+7) |
| Task | Cập nhật SPEC với thông tin sinh viên; scaffold repo; tạo Postman collection baseline; tạo Agent Skill |
| Prompt | "1. 23120372 Phan Trung Tín ... 2. ko 3. https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing.git 4. local. 5. đóng gói thành OpenCode/Claude skill." |
| Output | `README.md`, `.gitignore`, `postman/`, `.github/workflows/api-tests.yml`, `agent-skill/`, `scripts/`, `testcases/HW06_TestCases.xlsx` |
| Human review | **Pending** — sinh viên kiểm tra file, chạy local, chụp screenshot |

**Raw log:** `ai-audit/raw/AI-002.md`

---

## AI-003 — Mở rộng 105 test case và audit

| Trường | Nội dung |
|---|---|
| Tool/Model | OpenCode — DeepSeek V4.1 Flash Free |
| Date/time | 2026-12-02 16:00 (UTC+7) |
| Task | Sinh 35 case/API, audit VALID/INVALID/INCOMPLETE, build Excel + extension |
| Prompt | "Tiếp tục theo SPEC: mở rộng test case, audit, build Excel, chạy Newman." |
| Output | 105 case; 80 VALID / 7 INVALID / 18 INCOMPLETE; `HW06_TestCases.xlsx`; `extensions.md` (15 extension) |
| Human review | **Reviewed** — 7 case INVALID đã loại/sửa; 18 INCOMPLETE được ghi rõ lý do |

**Raw log:** `ai-audit/raw/AI-003.md`

---

## AI-004 — Chạy Newman và xác minh bug

| Trường | Nội dung |
|---|---|
| Tool/Model | OpenCode — DeepSeek V4.1 Flash Free |
| Date/time | 2026-12-02 16:58 (UTC+7) |
| Task | Chạy gate/full, trích failure, probe lockout, viết bug/CI report |
| Prompt | "Chạy Newman, xác minh bug, viết bug report và CI report." |
| Output | Gate 14/14 pass; full 11 assertion fail; 10 bug; header audit 33/33; CI workflow 2 mode |
| Human review | **Reviewed** — từng bug đối chiếu source; lockout probe thủ công |

**Raw log:** `ai-audit/raw/AI-004.md`

---

## Tuyên bố sử dụng AI

Tôi sử dụng AI cho các công việc sau:

1. Đọc và tóm tắt yêu cầu HW06.
2. Đọc SUT specification/source để đặt giả thuyết bug.
3. Sinh test case draft và audit chéo.
4. Thiết kế Agent Skill.
5. Hỗ trợ viết báo cáo.

Mọi kết quả đã được tôi kiểm tra lại với spec và execution thực tế. Các bug chỉ được báo cáo sau khi tái hiện.

---

## Ghi chú kiểm soát

- Không đưa token/password thật vào prompt.
- Không dùng output AI làm bằng chứng execution.
- Không nộp sơ đồ Agent Skill do AI tạo; sinh viên tự vẽ.
- Không copy prompt của sinh viên khác.
