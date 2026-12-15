# Các bàn biên tập TNC — sơ đồ chức danh: docs/ops/MASTHEAD.md (từ 11/12/2026, người dùng duyệt 10/12/2026)

Mỗi bàn là 1 lịch tự động, **mỗi lượt chạy trong một phiên mới**. File bàn = toàn bộ hướng dẫn của lượt đó; kỹ thuật chung vẫn theo `docs/ops/PLAYBOOK.md` (§4 nguồn, §5 viết, §6 ảnh, §8 sự cố, §10 bài học — chỉ đọc mục cần).

| Chức danh (sơ đồ: `docs/ops/MASTHEAD.md`) | File | Lịch (giờ VN) | runlog job |
|---|---|---|---|
| Trưởng ban Tin tức Việt Nam (bàn A) | `A-tin-viet-nam.md` | 07:40 · 14:40 hằng ngày | `desk-a` |
| Trưởng ban Quốc tế & châu Á (bàn B) | `B-quoc-te-chau-a.md` | 08:20 · 16:20 hằng ngày | `desk-b` |
| Trưởng ban Kinh doanh âm nhạc (bàn C) | `C-kinh-doanh.md` | 06:35 (bản tin) · 11:30 (bài sâu) | `brief` · `desk-c` |
| Biên tập viên cao cấp – Kiến thức ngành (bàn D) | `D-kien-thuc-kinh-doanh.md` | T2, T4, T6 10:00 | `desk-d` |
| Trưởng ban Đánh giá & Chuyên đề (bàn E) | `E-danh-gia-chuyen-sau.md` | T3, T5, T7 13:00 | `desk-e` |
| Tổng biên tập | `TBT-tong-bien-tap.md` | 09:30 · 17:30 | `tbt` |
| TNC Insights — Nhịp thị trường (Trưởng ban Đánh giá & Chuyên đề) | `INS-xu-huong.md` | ngày 3 hằng tháng 10:37 | `insights` |
| Giám đốc Marketing & Tăng trưởng | `MKT-marketing.md` | T2 08:50 · 11:45 · 17:45 · ngày 2 | `mkt` |
| Biên tập viên Mạng xã hội | `FB-link-comments.md` | 19:50 · 20:50 | `fb_link_comments` |
| Trưởng ban Phát triển độc giả | `BC-bao-cao-ngay.md` | 21:23 | `report` |

Giám đốc Bảng xếp hạng (BXH tuần T7 09:43, tháng ngày 1), Trưởng ban Chuẩn mực & Kiểm chứng (rà soát tuần CN 10:37), Thư ký tòa soạn (bảo trì 21:53) chạy theo prompt lịch riêng.

## 0. Khởi động mỗi lượt (bắt buộc, làm nhanh)

```bash
cd /home/user/thenewculture 2>/dev/null || { git clone -q https://github.com/lamaronthebeatz-ai/thenewculture /home/user/thenewculture && cd /home/user/thenewculture; }
git fetch -q origin main && git checkout -q -B claude/new-culture-homepage-hhwbgh origin/main
```
Supabase project `fbszztwnkyvvrrstpcmr`: phiên tự động KHÔNG có MCP — mọi SQL chạy bằng `scripts/newsdesk/db.py`
(khóa bí mật do proxy gắn vào header `apikey`; không tự thêm/in khóa):
- Đọc: `python3 scripts/newsdesk/db.py -q "select …"` (in mỗi dòng 1 JSON).
- Ghi: `python3 scripts/newsdesk/db.py -x "insert …"` hoặc `-x -f file.sql`.
- Đăng bài không cần dán SQL: `python3 scripts/newsdesk/make_sql.py a.json b.json | python3 scripts/newsdesk/db.py -x`.
- Nhật ký: `python3 scripts/newsdesk/runlog.py --job … | python3 scripts/newsdesk/db.py -x`.
Mọi khối SQL trong các file bàn đều chạy theo cách này.

**Ngân sách token** (`docs/ops/BUDGET.md`): ngay sau khi khởi động, đọc chế độ tuần
`python3 scripts/report/budget.py --status | grep '"mode"'` (chỉ tính tuần hiện tại; tuần mới tự về `binh-thuong`).
Nếu `tiet-kiem` và lượt của bạn nằm trong danh sách bỏ (bàn Quốc tế 16:20, Tổng biên tập 09:30, Marketing 11:45) → runlog
`--status skipped --issue "chế độ tiết kiệm token"` rồi dừng.

## 1. Tiết kiệm hạn mức (coi như chi phí — nhưng KHÔNG giảm chuẩn chất lượng)

1. **Dò tin bằng RSS trước**: `python3 scripts/newsdesk/rss_scan.py --group <vn|biz|intl|kpop> --hours <N>` (chỉ in tiêu đề). WebSearch chỉ để kiểm chứng/đối chiếu chủ đề đã chọn: mặc định `standard`; `extended` chỉ khi tin rất mới hoặc nguồn khó. Trần mỗi lượt: Marketing lượt tuần ≤ 4, lượt lịch đăng 0; bàn A/B/E ≤ 10 lượt WebSearch, C bản tin ≤ 16, C bài sâu/D ≤ 12, TBT ≤ 3.
2. Đọc bài nguồn bằng `curl` + trích `<p>` (xem PLAYBOOK) thay vì nhiều lượt WebSearch; chỉ in đoạn cần (≤ 60 dòng).
3. Không Read lại file vừa Write/Edit; không in cả JSON lớn — lọc bằng python trước khi in.
4. Chọn chủ đề **trước** khi nghiên cứu sâu; chủ đề không đạt ngưỡng nguồn §4 sau 2–3 lượt tìm → bỏ ngay.
5. Đăng bằng ống `make_sql.py a.json b.json | db.py -x` — KHÔNG Read/dán SQL vào lệnh (tiết kiệm nhiều nhất).
6. `verify_live.py --dispatch` 1 lần cho tất cả slug của lượt. Phiên tự động thường KHÔNG có quyền GitHub API: script tự bỏ dispatch và chờ trang (bài mới build qua webhook ~2–4 phút; đổi Hero/Cover chờ cron 15 phút) — không thử gh api lại, không chờ thủ công. Cần sửa code (build.py/script) → ghi runlog issue để phiên chính xử lý, không tự PR.
7. Không có tin đạt chuẩn → runlog `skipped`, kết thúc ngay (không viết cho đủ).
8. Báo cáo cuối lượt ≤ 8 dòng (người dùng đọc trên điện thoại).
9. **Runlog luôn có `--minutes <số phút từ lúc bắt đầu lượt>`** — thước đo chi phí của ngân sách token (BUDGET.md).

## 2. Chống trùng giữa các bàn

Trước khi viết, xem bài đã có và chủ đề bàn khác đã nhận:
```sql
select title, slug, published_at from articles where deleted_at is null order by published_at desc limit 40;
select rows from chart_snapshots where source='desk_claims' and period_end >= current_date - 1;
```
Nhận chủ đề (ghi ngay khi chọn, TRƯỚC khi viết):
```sql
insert into chart_snapshots(source, period_end, rows) values ('desk_claims', current_date,
 '{"claims":[{"desk":"A","topic":"<sự kiện, 5–10 chữ>","slug":"<slug dự kiến>","at":"<HH:MM>"}]}'::jsonb)
on conflict (source, period_end) do update set rows = jsonb_set(chart_snapshots.rows,'{claims}',
 coalesce(chart_snapshots.rows->'claims','[]'::jsonb) || (excluded.rows->'claims'));
```
Chủ đề đã có bàn khác nhận hoặc đã có bài → bỏ (trừ khi có diễn biến mới đáng viết bài tiếp theo với góc mới). Bản tin ngành 06:35 là tóm tắt, không tính trùng.

## 2b. Phiếu giao việc của Tổng biên tập (làm NGAY sau §0, trước khi dò tin)

```bash
python3 scripts/newsdesk/db.py -q "$(python3 scripts/newsdesk/assign.py list --desk <A|B|C|D|E>)"
```
- Phiếu **prio 1** dành cho ban → phải làm trong lượt này (tính vào số bài của lượt). Chỉ được trả phiếu khi không đạt
  chuẩn nguồn §4 hoặc không có ảnh hợp lệ §6: `assign.py drop --id <id> --reason "…"`.
- Phiếu prio 2–3 → làm nếu còn chỗ trong lượt; không làm thì để nguyên (Tổng biên tập xử lý).
- Nhận phiếu: `assign.py take --id <id> --slug <slug dự kiến> | db.py -x` (vẫn claim §2 như thường); đăng xong:
  `assign.py done --id <id> --slug <slug> | db.py -x`.

## 3. Đề cử Facebook (các bàn KHÔNG tự đăng Facebook, KHÔNG đổi Hero/Cover)

Sau khi bài đã lên site, đề cử (Tổng biên tập duyệt, Phòng Marketing xếp lịch & hoàn thiện chữ post):
```sql
insert into chart_snapshots(source, period_end, rows) values ('fb_queue', current_date,
 '{"pending":[{"slug":"<slug>","desk":"A","prio":1,"vn":true,"msg":"<2–4 câu viết riêng cho Facebook, kết Đọc trên TNC 👇>"}]}'::jsonb)
on conflict (source, period_end) do update set rows = jsonb_set(chart_snapshots.rows,'{pending}',
 coalesce(chart_snapshots.rows->'pending','[]'::jsonb) || (excluded.rows->'pending'));
```
prio 1 = rất nên đăng, 2 = nên, 3 = dự phòng. Message theo PLAYBOOK §7b (không link trong chữ nếu là dạng ảnh — TBT tự đổi câu kết khi chọn dạng ảnh).

## 4. Chuẩn chung (không đổi)

Nguồn §4 (1 bậc A hoặc ≥ 2 bậc B), văn phong nguồn (lint), ảnh bìa §6, độ dài theo loại, ≥ 2 link nội bộ, `lint_article.py` → `make_sql.py … | db.py -x` → `verify_live.py --dispatch` → `runlog.py … | db.py -x` (job theo bảng trên). Mỗi ngày ≥ 1 bài Việt Nam; mục tiêu ≥ 50% bài là Việt Nam.

## 5. Đính chính (mọi ban)

Phát hiện bài TNC (của ban mình hoặc ban khác) sai sự thật: sửa thân bài (UPDATE `body` bằng `replace`, giữ slug) rồi
`python3 scripts/newsdesk/correction.py --slug <slug> --note "<đã sửa gì>" --severity minor|major | python3 scripts/newsdesk/db.py -x`.
Không sửa lặng lẽ. Lỗi major (sai người, sai tin qua đời, cáo buộc sai, sai số ở tít) → ghi runlog issue "ĐÍNH CHÍNH MAJOR"
để Tổng biên tập xử lý Facebook và báo Chủ nhiệm. Chuẩn đạo đức chung: `TBT-tong-bien-tap.md` §6.
