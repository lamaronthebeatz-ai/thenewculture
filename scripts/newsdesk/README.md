# scripts/newsdesk — công cụ tòa soạn tự động

Quy trình và quy tắc: `docs/ops/PLAYBOOK.md`.

| Công cụ | Việc |
|---|---|
| `lint_article.py` | kiểm bài trước khi đăng (độ dài, cụm cấm, markdown, link nội bộ, cấu trúc, mật độ nguồn) |
| `official_image.py` | ảnh LIÊN QUAN: khung hình MV YouTube chính thức / ảnh truyền thông chính chủ — kiểm kênh, chặn nguồn cấm, sinh credit theo Điều 25 Luật SHTT |
| `commons_image.py` | xác minh ảnh Wikimedia (giấy phép, tác giả, kích thước, trùng) + sinh `cover_image_url`/`cover_credit` |
| `make_sql.py` | spec JSON → SQL đăng bài (tự lint, kiểm slug, chặn `$tnc$`) |
| `suggest_links.py` | gợi ý link nội bộ cho bài (tag chung, cùng chuyên mục, tên riêng trùng, trang nghệ sĩ/BXH) — lint bắt ≥ 2 link nội bộ |
| `verify_live.py` | dispatch build, chờ, kiểm trang thật (200, markdown thô, JSON-LD, ảnh) |
| `runlog.py` | SQL ghi nhật ký lượt chạy (`chart_snapshots` source `ops_runlog`) |
| `audit_week.py` | rà soát chất lượng 7 ngày (dùng cho lịch Chủ nhật) |
| `common.py` | hằng số + quy tắc dùng chung |
