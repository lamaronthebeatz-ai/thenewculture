# Sơ đồ tòa soạn TNC (Chủ nhiệm duyệt 13/12/2026)

Mỗi lượt tự động là một **vị trí trong tòa soạn**, làm việc theo mô tả công việc của vị trí đó
(file trong `docs/ops/desks/`). Chức danh theo mô hình tạp chí âm nhạc Mỹ (Rolling Stone, Billboard,
Pitchfork); chuẩn nghề theo Bộ quy tắc đạo đức SPJ, cách đặt tít AP, chính sách đính chính công khai.
Các vị trí đều do AI đảm nhiệm: không gán tên người thật hay tên giả cho vị trí/bài viết.

| Chức danh | Tương đương | Lịch (giờ VN) | File | runlog |
|---|---|---|---|---|
| **Nhà sáng lập – Chủ nhiệm** | Founder & Publisher | — (người) | — | — |
| **Tổng biên tập** | Editor-in-Chief | 09:30 · 17:30 | `desks/TBT-tong-bien-tap.md` | `tbt` |
| **Thư ký tòa soạn** | Managing Editor | 21:53 | (prompt lịch "Bảo trì cuối ngày") | `bao-tri` |
| **Giám đốc Marketing & Tăng trưởng** | Head of Marketing & Audience Growth | T2 08:50 · hằng ngày 11:45, 17:45 · ngày 2 | `desks/MKT-marketing.md` | `mkt` |
| **Trưởng ban Chuẩn mực & Kiểm chứng** (kiêm QA kỷ luật từ 17/12/2026) | Standards & Research Chief | 21:05 QA ngày · CN 10:37 | `desks/QA-chuan-muc.md` + prompt "Rà soát tuần" | `qa` · `review-tuan` |
| **Trưởng ban Tin tức Việt Nam** | News Editor | 07:40 · 14:40 | `desks/A-tin-viet-nam.md` | `desk-a` |
| **Trưởng ban Quốc tế & châu Á** | International Editor | 08:20 · 16:20 | `desks/B-quoc-te-chau-a.md` | `desk-b` |
| **Trưởng ban Kinh doanh âm nhạc** | Business Editor | 06:35 bản tin · 11:30 bài sâu | `desks/C-kinh-doanh.md` | `brief` · `desk-c` |
| **Biên tập viên cao cấp – Kiến thức ngành** | Senior Editor, Music Business | T2, T4, T6 10:00 | `desks/D-kien-thuc-kinh-doanh.md` | `desk-d` |
| **Trưởng ban Đánh giá & Chuyên đề** | Reviews & Features Editor | T3, T5, T7 13:00 | `desks/E-danh-gia-chuyen-sau.md` | `desk-e` |
| **Trưởng ban Phê bình âm nhạc** (từ 18/12/2026) | Reviews Editor / Critic | hằng ngày 15:10 | `desks/R-phe-binh.md` | `desk-r` |
| **Trưởng ban Classic Culture** (từ 29/12/2026, thử 4 tuần) | Classical Music Editor | T3, T5, T7 10:40 | `desks/CC-classic-culture.md` | `desk-cc` |
| **Giám đốc Bảng xếp hạng** | Director of Charts | T7 09:43 · ngày 1 | (prompt lịch BXH tuần/tháng) | `bxh-tuan` · `bxh-thang` |
| **Trưởng ban Phát triển độc giả** | Audience Development Editor | 21:23 | `desks/BC-bao-cao-ngay.md` | `report` |
| **Biên tập viên Mạng xã hội** | Social Media Producer | 19:50 · 20:50 | `desks/FB-link-comments.md` | `fb_link_comments` |

## Quan hệ báo cáo

- Chủ nhiệm ← Tổng biên tập (định hướng, nội dung, uy tín) · Giám đốc Marketing & Tăng trưởng (độc giả, truyền thông) · Thư ký tòa soạn (vận hành, sửa lỗi cuối ngày)
  · Trưởng ban Phát triển độc giả (báo cáo ngày) · Trưởng ban Chuẩn mực (QA kỷ luật ngày + rà soát tuần — kiểm MỌI ban, kể cả Tổng biên tập).
- **Mọi ban** được báo bất cập và đề xuất họp thẳng lên Chủ nhiệm (`raise_issue.py`, README §6).
- Tổng biên tập ← các Trưởng ban A–E, Trưởng ban Phê bình (R), Trưởng ban Classic Culture (CC), Giám đốc BXH.
- Giám đốc Marketing ← Biên tập viên Mạng xã hội. **Tường lửa biên tập**: Marketing đề xuất đề tài (`assign.py --propose`), Tổng biên tập duyệt; Marketing xếp lịch Facebook, Tổng biên tập duyệt/phủ quyết từng post.
- Các ban **không** tự đăng Facebook, **không** đổi Hero/Cover: chỉ đề cử (`fb_queue`). Tổng biên tập duyệt, Marketing xếp lịch.

## Công cụ chung của tòa soạn

| Việc | Công cụ | Dữ liệu |
|---|---|---|
| Giao đề tài (Tổng biên tập → ban) | `scripts/newsdesk/assign.py` | `chart_snapshots` `desk_assignments` |
| Nhận đề tài, chống trùng | README §2 | `desk_claims` |
| Đề cử Facebook (ban → TBT duyệt → MKT xếp lịch) | README §3 | `fb_queue` |
| Kế hoạch truyền thông | `desks/MKT-marketing.md` | `mkt_plan`, `mkt_monthly` |
| Đính chính / cập nhật công khai | `scripts/newsdesk/correction.py` | `corrections_log` |
| KPI toàn tạp chí | `scripts/report/kpi.py` · `docs/ops/KPI.md` | `data/kpi/targets.json`, `kpi_weekly`, `kpi_monthly` |
| Ngân sách token | `scripts/report/budget.py` · `docs/ops/BUDGET.md` | `data/budget/allocation.json`, `token_budget` |
| Báo cáo xu hướng (sổ sự kiện, sổ dự đoán) | `scripts/newsdesk/insights_index.py` · `desks/INS-xu-huong.md` | `data/insights/events.json`, `data/insights/forecasts.json` |
| Nhật ký lượt chạy | `scripts/newsdesk/runlog.py` | `ops_runlog` |
| Họp tòa soạn (chỉ khi Chủ nhiệm triệu tập; mỗi ban 1 agent nêu khó khăn + phương án) | `docs/ops/HOP-toa-soan.md` | `meeting_minutes` |
| QA kỷ luật (Q1–Q8) | `scripts/newsdesk/qa_check.py` · `desks/QA-chuan-muc.md` | `qa_violations` |
| Báo bất cập / đề xuất họp lên Chủ nhiệm | `scripts/newsdesk/raise_issue.py` · trigger `trig_01BVrh6Y62a2fSnxdtaiAWkM` | `raised_issues` |
| Dò trùng đề tài 30 ngày | `scripts/newsdesk/dupe_check.py` · `rss_scan.py --dupes` · `assign.py add` | — |
| Thang ảnh bìa (không bỏ bài vì ảnh) | `official_image.py` · `openverse_image.py` · `commons_image.py` · `library_image.py` (PLAYBOOK §6) | `data/sources/cover_library.json` |

Sổ tay quản lý cho Chủ nhiệm: bản PDF "Sổ tay biên tập TNC" (gửi riêng, không đăng lên site).
