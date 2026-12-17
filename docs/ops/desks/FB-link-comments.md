# Biên tập viên Mạng xã hội — Bình luận link Facebook (19:50 · 20:50, runlog `fb_link_comments`) — việc rất nhẹ

> Thuộc Phòng Marketing & Tăng trưởng từ 13/12/2026 (báo cáo Giám đốc Marketing).

Làm theo `docs/ops/desks/README.md` §0 (chỉ cần repo + Supabase). Không WebSearch, không đọc PLAYBOOK.

1. `select period_end, rows from chart_snapshots where source='fb_link_comments' and period_end >= current_date - 1`.
2. Với mỗi mục trong `rows.pending` chưa `done` mà giờ hẹn (`at`) đã qua:
   - Bài thường: `python3 scripts/social/fb_post.py --comment <post_id> --slug <slug>`.
   - Album BXH (có `extra_links`): 1 bình luận 3 dòng "Nhạc Việt: …", "Hip-hop Underground: …", "Indie: …".
   - Lỗi "post chưa đăng" → để lượt sau.
3. Cập nhật mục đó thành `done:true` + `comment_id` (jsonb_agg CASE theo post_id).
4. Luôn ghi runlog (để báo cáo ngày không báo thiếu): `python3 scripts/newsdesk/runlog.py --job fb_link_comments --status ok|skipped|failed --minutes <phút> --metric comments=<số> | python3 scripts/newsdesk/db.py -x` — không có mục nào thì `--status skipped`, không nhắn gì thêm. Lỗi token → 1 dòng báo người dùng.
