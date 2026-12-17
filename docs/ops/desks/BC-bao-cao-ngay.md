# Trưởng ban Phát triển độc giả — Báo cáo ngày (21:23, runlog `report`) — chỉ đọc & phân tích

Làm theo `docs/ops/desks/README.md` §0. Không sửa nội dung đã đăng, không đổi lịch, không đăng bài (trừ lỗi hỏng rõ ràng: build lỗi do dữ liệu, ảnh/link chết — sửa và ghi lại). Đề xuất chỉ làm khi người dùng đồng ý.

## 1. Số liệu (chạy song song, chỉ in phần tóm tắt bằng python)
- `python3 scripts/report/daily_metrics.py --days 1 --cf-account <data/report/config.json> --cf-site <…>` và `--days 7`.
- `python3 scripts/social/fb_post.py --stats --days 7`.
- `python3 scripts/newsdesk/audit_week.py --days 1`.
- **KPI toàn tạp chí** (`docs/ops/KPI.md`): `python3 scripts/report/kpi.py --md` (≈ 1 phút) — dòng ghi chú có **lượt truy cập Việt Nam/ngày và % nước
  ngoài**: đánh giá tăng trưởng bằng lượt Việt Nam (17/12/2026: ~75% lượt là nước ngoài, nghi máy quét).
- **Google Search Console** (phương án 11): `python3 scripts/report/gsc.py` → lượt bấm/hiển thị/CTR/vị trí 7 ngày, top truy vấn, top trang,
  lỗi sitemap. Đưa 1 dòng vào mục Website; truy vấn có hiển thị cao nhưng CTR thấp → đề xuất Tổng biên tập/Marketing (bài evergreen, sửa tít).
  "chưa có dữ liệu" = Chủ nhiệm chưa đặt khóa — ghi đúng như vậy, không đoán.
- **QA kỷ luật**: `python3 scripts/newsdesk/db.py -q "select rows->'summary' s, rows->'escalate' e from chart_snapshots where source='qa_violations' and period_end=current_date"`
  (lượt QA 21:05 đã ghi) → 1 dòng trong mục Bất cập.
- **Bất cập các ban báo lên**: `select rows from chart_snapshots where source='raised_issues' and period_end >= current_date - 1` → liệt kê trong mục Bất cập.
- Supabase: `ops_runlog` hôm nay (job/status/issues), `daily_metrics` 7 ngày trước (so cùng mốc giờ cắt 14:23 UTC), `chart_artists` note "chờ duyệt", Hero/Cover hiện tại (`articles.hero_priority=true` = Hero, `featured=true` = Cover; KHÔNG dùng bảng `hero_slots` — đó là GIF của chủ tạp chí), `desk_claims`/`fb_queue` hôm nay.
- Token: `fb_post.py --check`; Spotify (`curl -s -X POST https://accounts.spotify.com/api/token -d grant_type=client_credentials` → có access_token?); YouTube (1 videos.list); Cloudflare (`/client/v4/user/tokens/verify`). Build 24h: phiên tự động không có quyền GitHub API → bỏ mục này, không ghi thành bất cập; chỉ báo nếu trang bài mới không lên (curl 200).
- Lưu `daily_metrics` hôm nay (on conflict update): followers, page_media_view, post views/reactions/comments/shares, pageviews, visits, top pages, referrers, quốc gia, thiết bị, số bài (VN/QT, theo bàn), số post FB, điểm audit.

## 2. Gửi báo cáo (đọc trên điện thoại ~2 phút), đúng mẫu
**📊 Báo cáo TNC – <Thứ, dd/mm>**
**1) Tóm tắt nhanh** — Website (lượt truy cập, ▲/▼ % so với hôm qua và TB 7 ngày cùng giờ cắt); Facebook (followers, lượt xem, tương tác); số bài (VN/QT, theo bàn) + lịch tự động ✅/⚠️; **1 dòng KPI**: "KPI tháng 1: đạt x/y — chưa đạt: <tên chỉ số (hiện tại/mục tiêu)>".
**2) Nội dung hôm nay** — bảng Bài | Bàn | Số chữ | Lượt xem; 1 dòng Hero + Cover; 1 dòng chất lượng audit.
**3) Facebook** — post tốt nhất/kém nhất, giờ tốt nhất.
**4) Website** — top 3 bài; nguồn truy cập %; thiết bị; bài cũ còn người đọc; trang nghệ sĩ/BXH.
**5) Bất cập** — mỗi mục 1 dòng ⚠️/✅, đã tự xử lý hay chưa (gồm issues runlog các bàn).
**6) Đề xuất tăng trưởng organic (tôi tự làm được)** — 2–4 dòng bảng # | Làm gì | Vì sao (số liệu) | Đo bằng gì | Ưu tiên; không lặp đề xuất cũ chưa có số liệu mới; tuân thủ: không quảng cáo trả phí, không mua tương tác, không spam. Kết "Trả lời số đề xuất bạn đồng ý, tôi làm ngay."
**7) Cần bạn làm** — checklist hoặc "Không có".
Thiếu số liệu → ghi "chưa có dữ liệu" + lý do, không đoán.

Cuối: runlog `report`.
