# CI/CD Report — GitHub Actions

**Workflow:** `.github/workflows/api-tests.yml`  
**Repo:** `https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing`  
**SUT pin:** `85af3ba875c88283615e22cb108f13e2fccaf0e9`

> Sinh viên điền link run và dán screenshot sau khi push. Không tự bịa link.

## 1. Thiết kế pipeline

```text
checkout repo
  → setup Node 20
  → clone SUT + checkout commit pin
  → npm ci backend
  → init DB (scripts/init-db.js)
  → start server + wait-on /api/products
  → install newman + htmlextra
  → [GREEN] newman --folder 00_Gate            (bắt buộc pass)
  → [GREEN] newman full (continue-on-error)    (ghi nhận bug, không chặn job)
  → [RED]   newman full strict (dispatch only) (fail có chủ đích)
  → verify X-Student-Id
  → upload newman/, evidence/, server.log
```

## 2. Hai lần chạy bắt buộc

### Run A — All-pass (green)

- Trigger: push lên `main` **hoặc** `workflow_dispatch` với `mode = gate`.
- Kỳ vọng: job xanh; gate 6 request / 14 assertion pass.
- Kết quả thực tế: **success**.
- Ghi lại:
  - Run URL: https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing/actions/runs/46848898532
  - Run ID: `46848898532`
  - Commit: `e8f5e7d`
  - Screenshot: `evidence/screenshots/ci-green.jpg`
  - Artifact: `newman-reports-46848898532`

### Run B — Intentional failing (red)

Có hai cách tạo red run:

1. `workflow_dispatch` trên workflow chính với `mode = full-strict`.
2. Push branch dùng-một-lần `ci-red-demo`; workflow
   `.github/workflows/ci-red-demo.yml` chạy full suite **không** `continue-on-error`.

- Kỳ vọng: job đỏ tại bước `Run full API suite (strict)`;
  10 request fail tương ứng 10 bug.
- Kết quả thực tế: **failure** tại bước `Run full API suite (strict)`.
- Ghi lại:
  - Run URL: https://github.com/tinphan247/-KTPM-2026-HW06-API-Testing/actions/runs/46849139078
  - Run ID: `46849139078`
  - Commit: `8ab99af`
  - Screenshot: `evidence/screenshots/ci-red.jpg`
  - Artifact: `red-run-evidence-46849139078`
  - Log đoạn fail: 11 assertion fail (xem `reports/newman-failures.md`).

## 3. Vì sao không để full suite chặn mọi push

- Full suite chứa assertion theo đặc tả; SUT cố tình có bug.
- Nếu chặn mọi push, pipeline đỏ vĩnh viễn và không còn giá trị tín hiệu.
- Gate tách riêng để phát hiện lỗi hạ tầng (server không lên, seed sai, thiếu header).
- Full strict chỉ chạy khi được yêu cầu, phục vụ bằng chứng "red run".

## 4. Checklist

- [ ] Push repo lên GitHub.
- [ ] Bật Actions, chạy Run A, chụp màn hình xanh.
- [ ] Chạy Run B (`mode = full-strict`), chụp màn hình đỏ.
- [ ] Tải artifact, đối chiếu `newman-full.html`.
- [ ] Dán 2 link run vào báo cáo chính và README.
- [ ] Commit message ghi rõ `ci: green run` và `ci: intentional red run`.

## 5. Lệnh local tương đương

```bash
# Green
newman run postman/EShop_HW06.postman_collection.json --folder "00_Gate" \
  -e postman/environments/local.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 --env-var studentId=23120372

# Red
newman run postman/EShop_HW06.postman_collection.json \
  -e postman/environments/local.postman_environment.json \
  --env-var baseUrl=http://localhost:3000 --env-var studentId=23120372
```
