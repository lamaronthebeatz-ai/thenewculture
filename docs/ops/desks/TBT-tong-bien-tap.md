# Tổng biên tập (09:30 · 17:30, runlog `tbt`) — không viết bài

Làm theo `docs/ops/desks/README.md` §0. Việc nhẹ: tối đa 2 lượt WebSearch, không đọc lại PLAYBOOK trừ §7, §7b.

## 1. Kiểm nhanh các bài mới (từ lượt TBT trước)
```sql
select a.slug, a.title, a.published_at, c.slug cat, a.cover_credit, (select count(*) from article_tags t where t.article_id=a.id) tags
from articles a left join categories c on c.id=a.category_id where a.deleted_at is null and a.status='published' and a.published_at > now() - interval '12 hours' order by a.published_at desc;
```
Bài trùng sự kiện với bài khác trong 48 giờ → ghi issue (không xoá; báo người dùng ở báo cáo tối). Chạy `python3 scripts/newsdesk/audit_week.py --days 1` chỉ ở lượt 17:30; lỗi lint/trang lỗi → sửa ngay (UPDATE body) rồi verify_live.

## 2. Trang chủ (luật PLAYBOOK §7 + quy tắc cũ)
Ứng viên: bài published ≤ 4 ngày + bài đang hero/featured. HERO đúng 3 bài, ≤ 72 giờ, ≥ 1 (ưu tiên 2) bài Việt Nam, ảnh bìa liên quan (không "Ảnh minh họa"), không 2 bài cùng sự kiện, không 3 bài cùng tiểu mục; bản tin ngày không lên Hero. COVER STORY: 1 bài featured, không trùng Hero, ưu tiên phân tích/chuyên sâu/kiến thức dài; giữ tối đa 3–4 ngày. Một câu UPDATE:
```sql
update articles set hero_priority=(slug in ('s1','s2','s3')), featured=(slug='cover'), updated_at=now()
where deleted_at is null and (hero_priority or featured or slug in ('s1','s2','s3','cover')) returning slug, hero_priority, featured;
```
Không đổi gì thì bỏ qua. Không đụng `hero_slots`. Có thay đổi → `verify_live.py --dispatch --expect "index.html::<slug mới>" index.html`.

## 3. Facebook (tối đa 4 post/ngày, cách nhau ≥ 45 phút)
Khung giờ: **12:15**, **19:15**, **20:15**, **21:15**. Lượt 09:30 xếp 12:15 + 19:15; lượt 17:30 xếp 20:15 + 21:15 (khung nào đã có post hẹn thì bỏ). Xem post đã hẹn: `python3 scripts/social/fb_post.py --stats --days 1` (mục `scheduled`).
- Lấy hàng đợi: `select rows from chart_snapshots where source='fb_queue' and period_end >= current_date - 1`; chọn bài chưa đăng (không có trong `published_posts`/`scheduled`), ưu tiên prio 1, bài Việt Nam, bài đang Hero; bỏ bản tin ngày.
- Định dạng: 19:15 và 20:15 dùng `--format auto` (thử nghiệm ảnh/link tới 13/12 — PLAYBOOK §7b); 12:15 và 21:15 luôn `--format link`. Dạng ảnh: câu kết "Đọc bài đầy đủ ở bình luận 👇", không link trong chữ, và ghi `fb_link_comments` (PLAYBOOK §7b). Dạng link: kết "Đọc trên TNC 👇".
- `python3 scripts/social/fb_post.py --check` → `--slug <slug> --message-file <file> --at HH:MM --format …`. Token lỗi → ghi issue, báo người dùng.
- Đánh dấu bài đã xếp trong `fb_queue` (thêm `"done":true,"post_id":…`).

## 4. Runlog `tbt` + báo cáo ≤ 6 dòng
Hero/Cover (thay đổi + lý do 1 câu), post FB đã hẹn (giờ, dạng, link chỉ mở được sau giờ hẹn), vấn đề phát hiện.
