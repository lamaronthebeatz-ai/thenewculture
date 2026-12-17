# Họp tòa soạn TNC (Chủ nhiệm duyệt 17/12/2026)

**Không có lịch cố định.** Chỉ họp khi Chủ nhiệm triệu tập (nhắn "họp", "họp tòa soạn", "họp các ban"…
trong phiên chính). Không lượt tự động nào được tự mở cuộc họp — nhưng **mọi ban được ĐỀ XUẤT họp** và báo bất cập thẳng lên
Chủ nhiệm (`scripts/newsdesk/raise_issue.py --meeting`, `desks/README.md` §6; Chủ nhiệm cho phép 17/12/2026). Thư ký chuyển đề xuất,
Chủ nhiệm quyết có họp không.

## 1. Thành phần

Mỗi ban là **một agent riêng** (agent con, chạy song song), chỉ đọc hướng dẫn và dữ liệu của ban mình
để ý kiến độc lập. Phiên chính đóng vai **Thư ký tòa soạn**: triệu tập, giữ biên bản, tổng hợp.

| Ban dự họp | Đọc hướng dẫn | runlog |
|---|---|---|
| Tổng biên tập | `desks/TBT-tong-bien-tap.md` | `tbt` |
| Ban Tin tức Việt Nam (A) | `desks/A-tin-viet-nam.md` | `desk-a` |
| Ban Quốc tế & châu Á (B) | `desks/B-quoc-te-chau-a.md` | `desk-b` |
| Ban Kinh doanh âm nhạc (C) | `desks/C-kinh-doanh.md` | `brief`, `desk-c` |
| Kiến thức ngành (D) | `desks/D-kien-thuc-kinh-doanh.md` | `desk-d` |
| Đánh giá & Chuyên đề (E) + Insights | `desks/E-danh-gia-chuyen-sau.md`, `desks/INS-xu-huong.md` | `desk-e`, `insights` |
| Marketing & Tăng trưởng (+ Mạng xã hội) | `desks/MKT-marketing.md`, `desks/FB-link-comments.md` | `mkt`, `fb_link_comments` |
| Phát triển độc giả (báo cáo ngày) + Bảng xếp hạng | `desks/BC-bao-cao-ngay.md`, `data/chart/README.md` | `report`, `bxh-tuan`, `bxh-thang` |
| Chuẩn mực & Kiểm chứng | `PLAYBOOK.md` §4–§6, §9 | `review-tuan` |

Chủ nhiệm có thể gọi một phần (vd "họp ban A, B và Marketing").

## 2. Chuẩn bị (mỗi agent ban, ≤ 6 phút, không WebSearch)

Dữ liệu: `ops_runlog` 14 ngày của ban mình (issues, lessons, status, minutes), `desk_assignments`
(phiếu nhận/trả), `audit_week.py --days 14` phần bài của ban, `kpi.py --md --no-fb --no-cf` mục ban phụ trách,
`budget.py --status`. Chỉ ĐỌC — agent ban không sửa DB/code/bài.

Mỗi ban nộp đúng khung (≤ 250 chữ):
```
BAN: …
1. Kết quả 14 ngày: số bài/lượt, đạt/chưa đạt (số liệu).
2. Khó khăn (tối đa 3): mô tả · bằng chứng (runlog ngày…, số lần lặp) · nguyên nhân gốc.
3. Phương án (mỗi khó khăn 1–2): làm gì · ai làm (ban mình / ban khác / Chủ nhiệm) ·
   chi phí đơn vị token/tuần · cách đo đã giải quyết · có cần Chủ nhiệm duyệt không.
4. Cần ban khác hỗ trợ: …
```
Không bịa số; không có dữ liệu thì ghi "chưa có số liệu".

## 3. Phiên họp (Thư ký tòa soạn)

1. Gom ý kiến các ban, gộp khó khăn trùng nhau giữa các ban (vd "RSS Việt Nam mỏng" của A và TBT).
2. Tổng biên tập (agent) phản hồi các phương án liên quan biên tập; Marketing phản hồi phần độc giả —
   chỉ khi có xung đột giữa các ban mới cần vòng 2 (tối đa 1 vòng).
3. Biên bản gửi Chủ nhiệm (tiếng Việt, đọc trên điện thoại):
   - **Khó khăn chính** (xếp theo mức ảnh hưởng tới KPI) — ban nêu, bằng chứng.
   - **Phương án đề xuất** — đánh số; mỗi mục: việc, ban phụ trách, chi phí đơn vị/tuần, cách đo.
   - **Việc tòa soạn tự làm được ngay** (không đổi định hướng/cấu trúc/lịch/giao diện lớn).
   - **Cần Chủ nhiệm quyết** — "Trả lời số phương án bạn duyệt".
4. Lưu biên bản: `chart_snapshots` source `meeting_minutes`, period_end = ngày họp,
   rows = {attendees, issues[], proposals[{id, desk, action, cost_units, measure, needs_approval}], decisions[]}.

## 4. Sau họp

- Chủ nhiệm duyệt số nào → Thư ký tòa soạn thực hiện ngay trong phiên chính: sửa hướng dẫn ban
  (`docs/ops/desks/`), công cụ (`scripts/newsdesk/`), giao phiếu (`assign.py --by meeting`), cập nhật
  `meeting_minutes.decisions` + `activity_log`. Đổi lịch/cấu trúc/giao diện vẫn theo quy tắc duyệt chung.
- Lượt Tổng biên tập kế tiếp đọc `decisions` của biên bản mới nhất (≤ 14 ngày) để theo dõi thực hiện;
  họp lần sau mở đầu bằng mục "Việc của buổi họp trước: xong / chưa / vì sao".

## 5. Chi phí

Một buổi họp đủ 9 ban ≈ **3–5 đơn vị** (1 đơn vị = 1% hạn mức tuần), tính vào quỹ Chủ nhiệm (18/tuần,
`data/budget/allocation.json`). Chế độ tiết kiệm (`budget.py --status` → `tiet-kiem`): gộp thành 4 nhóm
(Biên tập A–E · Tổng biên tập · Marketing+Độc giả · Chuẩn mực) ≈ 2 đơn vị.
