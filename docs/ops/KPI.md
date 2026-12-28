# KPI toàn tạp chí TNC (Chủ nhiệm duyệt 13/12/2026 — áp dụng ngay)

Mục tiêu nằm ở `data/kpi/targets.json` (đổi mục tiêu cần Chủ nhiệm duyệt). Đo bằng:
```bash
python3 scripts/report/kpi.py --md          # bảng gọn
python3 scripts/report/kpi.py --sql | python3 scripts/newsdesk/db.py -x   # lưu kpi_weekly
```
Giai đoạn: **tháng 1** (tới 31/01/2027) dùng `target_m1`, **quý I** (tới 31/03/2027) dùng `target_q1` — script tự chọn.

| Nhóm | Chỉ số (key) | Cách đo (7 ngày gần nhất) | Mốc 13/12 | Tháng 1 | Quý I | Chịu trách nhiệm |
|---|---|---|---|---|---|---|
| Sản lượng | Bài/tuần (`articles_week`) | `audit_week.py --days 7` | 47 | 45–55 | 45–55 | Các trưởng ban |
| | Tỷ lệ bài Việt Nam (`vn_share_pct`) | audit_week | 66% | ≥ 60% | ≥ 60% | Trưởng ban Tin tức VN |
| | Bài chuyên sâu/review (`deep_week`) | loại phan-tich + chuyen-sau + review-* | 10 | ≥ 10 | ≥ 12 | Trưởng ban Đánh giá · Kinh doanh · Phê bình |
| Phê bình (bàn R, từ 19/12/2026) | Bài Reviews/tuần (`reviews_week`) | dòng bảng `reviews`, bài đăng 7 ngày, mọi định dạng | 0 | 7 | 7 | Trưởng ban Phê bình |
| | Định dạng dùng trong 30 ngày (`reviews_formats_30d`) | số tiểu mục Reviews có bài (/8) | 2 | ≥ 6 | ≥ 7 | Trưởng ban Phê bình |
| | Rubric đủ căn cứ (`reviews_rubric_pct`) | % review mới có `extra.rubric_used` ≥ 3 tiêu chí | — | 100% | 100% | Trưởng ban Phê bình |
| | Review tác phẩm Việt Nam (`reviews_vn_pct`) | % review 30 ngày không gắn tag `quoc-te` | 100% | ≥ 75% | ≥ 75% | Trưởng ban Phê bình |
| | Trung vị điểm (`reviews_median`) | trung vị điểm 30 ngày — chống lạm phát/khắt khe quá mức | 7.4 | 6.5–7.6 | 6.5–7.6 | Trưởng ban Phê bình · TBT |
| | Vi phạm QA review (`reviews_qa_week`) | số vi phạm Q9 7 ngày (`qa_check.py`) | 0 | 0 | 0 | Trưởng ban Phê bình |
| Chất lượng | Đính chính chậm > 24 giờ (`late_corrections`) | `corrections_log` có `late:true` (`correction.py --late`) | 0 | 0 | 0 | Tổng biên tập |
| | Lượt thiếu/bỏ bài (`dropped_runs_week`) | runlog desk-*/news-*/brief status partial/skipped/failed | 8 | ≤ 4 | ≤ 2 | Các trưởng ban |
| Độc giả web | Lượt truy cập/ngày (`visits_day_avg7`) | Cloudflare Web Analytics, visits/7 | 57 | ≥ 100 | ≥ 250 | Marketing & Tăng trưởng |
| | Lượt từ Google (`google_visits_week`) | referer google.* | 6 | ≥ 50 | ≥ 300 | Marketing & Tăng trưởng · Tổng biên tập |
| | Trang/lượt (`pages_per_visit`) | pageviews / visits | 1,37 | ≥ 1,6 | ≥ 1,8 | Tổng biên tập |
| Facebook | Người theo dõi (`fb_followers`) | `fb_post.py --stats` | 86 | ≥ 150 | ≥ 400 | Marketing & Tăng trưởng |
| | Lượt xem/post (`fb_views_per_post`) | trung bình post 7 ngày | 16,9 | ≥ 30 | ≥ 60 | Marketing & Tăng trưởng |
| | Lượt bấm link (`fb_clicks_week`) | lượt truy cập có referer facebook.com (Cloudflare) — từ 14/12/2026 thay `post_clicks` của Graph API (luôn = 0 với post dạng link) | 310 | ≥ 500 | ≥ 1.000 | Marketing & Tăng trưởng |
| Classic Culture (ban CC, thử 29/12/2026–25/1/2027) | Bài CC/tuần · % Việt Nam · đính chính · QA Q10–Q13 · tin hòa nhạc có Lịch diễn | xem `desks/CC-classic-culture.md` §8 | — | 3 · ≥ 70% · 0 · ≥ 95% · ≥ 90% | đánh giá sau thử | Trưởng ban Classic Culture |
| BXH | Lượt xem trang BXH (`bxh_views_week`) | đường dẫn chứa `bxh` hoặc `tnc-selects` | 68 | ≥ 80 | ≥ 200 | Giám đốc BXH |

> 28/12/2026 Chủ nhiệm nâng trần 45 → 55 bài/tuần → mục tiêu bài/tuần 45–55; lập ban Classic Culture (KPI thử nghiệm ở trên).
> 13/12/2026 Chủ nhiệm duyệt nâng mục tiêu bài chuyên sâu/review lên ≥ 10 (tháng 1), ≥ 12 (quý I) và giao các chỉ số độc giả/Facebook cho Phòng Marketing & Tăng trưởng.
> Mốc 13/12 đo bằng script; 3 mốc ước tính lúc đề xuất lệch (chuyên sâu 10 chứ không phải ~3, bấm link 8 chứ không phải 0,
> BXH 68 chứ không phải ~30). Mục tiêu giữ nguyên theo bản đã duyệt — Tổng biên tập đề xuất điều chỉnh ở đánh giá tháng.

## Nhịp vận hành
1. **Hằng ngày 21:23** — Trưởng ban Phát triển độc giả chạy `kpi.py --md`, đưa 1 dòng "KPI: đạt x/y, chưa đạt: …" vào mục Tóm tắt nhanh.
2. **Tổng biên tập mỗi lượt 09:30** — đọc snapshot `kpi_weekly` gần nhất; chỉ số chưa đạt → giao phiếu đúng ban chịu trách nhiệm
   (vd thiếu bài chuyên sâu → phiếu ban E; Google thấp → bài evergreen tìm kiếm được; trang/lượt thấp → bổ sung link nội bộ bài cũ).
2b. **Marketing thứ Hai 08:50** — đọc `kpi_weekly`, đặt mục tiêu tuần cho các chỉ số độc giả/Facebook, chọn chiến dịch + thử nghiệm (`mkt_plan`).
3. **Chủ nhật 10:37** — Trưởng ban Chuẩn mực chạy `kpi.py --sql | db.py -x` (lưu `kpi_weekly`), đưa bảng KPI ▲▼ vào báo cáo tuần.
4. **Ngày 1 hằng tháng, lượt 09:30** — Tổng biên tập viết **Đánh giá KPI tháng** gửi Chủ nhiệm: bảng 4 tuần, nguyên nhân chỗ chưa đạt,
   kế hoạch tháng sau (giao phiếu cụ thể), đề xuất chỉnh mục tiêu (chờ duyệt). Lưu `chart_snapshots` source `kpi_monthly`.

## Nguyên tắc
- KPI độc giả **không** được đặt trên chuẩn chính xác/đạo đức (Sổ tay §10): không giật tít, không chi tiền quảng cáo,
  không mua tương tác, không spam nhóm/bình luận, không đăng ít chuẩn hơn để đủ số.
- Thiếu dữ liệu (Cloudflare giới hạn tốc độ, token hết hạn) → ghi "chưa có dữ liệu", không đoán.
