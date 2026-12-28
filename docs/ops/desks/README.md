# Các bàn biên tập TNC — sơ đồ chức danh: docs/ops/MASTHEAD.md (từ 11/12/2026, người dùng duyệt 10/12/2026)

Mỗi bàn là 1 lịch tự động, **mỗi lượt chạy trong một phiên mới**. File bàn = toàn bộ hướng dẫn của lượt đó; kỹ thuật chung vẫn theo `docs/ops/PLAYBOOK.md` (§4 nguồn, §5 viết, §6 ảnh, §8 sự cố, §10 bài học — chỉ đọc mục cần).

| Chức danh (sơ đồ: `docs/ops/MASTHEAD.md`) | File | Lịch (giờ VN) | runlog job |
|---|---|---|---|
| Trưởng ban Tin tức Việt Nam (bàn A) | `A-tin-viet-nam.md` | 07:40 · 14:40 hằng ngày | `desk-a` |
| Trưởng ban Quốc tế & châu Á (bàn B) | `B-quoc-te-chau-a.md` | 08:20 · 16:20 hằng ngày | `desk-b` |
| Trưởng ban Kinh doanh âm nhạc (bàn C) | `C-kinh-doanh.md` | 06:35 (bản tin) · 11:30 (bài sâu) | `brief` · `desk-c` |
| Biên tập viên cao cấp – Kiến thức ngành (bàn D) | `D-kien-thuc-kinh-doanh.md` | T2, T4, T6 10:00 | `desk-d` |
| Trưởng ban Đánh giá & Chuyên đề (bàn E) | `E-danh-gia-chuyen-sau.md` | T3, T5, T7 13:00 | `desk-e` |
| Trưởng ban Phê bình âm nhạc — Reviews (bàn R) | `R-phe-binh.md` | hằng ngày 15:10 | `desk-r` |
| Trưởng ban Classic Culture (CC) | `CC-classic-culture.md` | T3, T5, T7 10:40 | `desk-cc` |
| Tổng biên tập | `TBT-tong-bien-tap.md` | 09:30 · 17:30 | `tbt` |
| TNC Insights — Nhịp thị trường (Trưởng ban Đánh giá & Chuyên đề) | `INS-xu-huong.md` | ngày 3 hằng tháng 10:37 | `insights` |
| Giám đốc Marketing & Tăng trưởng | `MKT-marketing.md` | T2 08:50 · 11:45 · 17:45 · ngày 2 | `mkt` |
| Biên tập viên Mạng xã hội | `FB-link-comments.md` | 19:50 · 20:50 | `fb_link_comments` |
| Trưởng ban Phát triển độc giả | `BC-bao-cao-ngay.md` | 21:23 | `report` |
| Trưởng ban Chuẩn mực & Kiểm chứng — QA kỷ luật | `QA-chuan-muc.md` | 21:05 (QA ngày) · CN 10:37 (rà soát tuần) | `qa` · `review-tuan` |

Giám đốc Bảng xếp hạng (BXH tuần T7 09:43, tháng ngày 1), Thư ký tòa soạn (bảo trì 21:53) chạy theo prompt lịch riêng.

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
- Nhật ký: `python3 scripts/newsdesk/runlog.py --job … --minutes <phút> | python3 scripts/newsdesk/db.py -x`.
Mọi khối SQL trong các file bàn đều chạy theo cách này.

**Kỷ luật & trần sản lượng (họp tòa soạn 17/12/2026 — bắt buộc, Ban Chuẩn mực kiểm hằng ngày bằng `qa_check.py`)**:
- Xem vi phạm QA của ban mình hôm qua và SỬA trong lượt này (nếu còn sửa được):
  `python3 scripts/newsdesk/db.py -q "select rows->'violations' v from chart_snapshots where source='qa_violations' and period_end >= current_date - 1"`
- **Trần 55 bài/tuần** (Chủ nhiệm nâng từ 45 ngày 28/12/2026; review Classic Culture `cc-review` cũng miễn trần): `python3 scripts/newsdesk/cap.py --desk <A|B|C…>` — MỘT cách đếm cho mọi bàn (rà soát tuần 20/12/2026: các bàn tự đếm lệch 45–54), in luôn quyết định; ghi `n` của cap.py vào runlog (bài Reviews không tính vào trần)
  → n ≥ 45: lượt này CHỈ làm phiếu của Tổng biên tập (§2b) + tối đa 1 bài Việt Nam nếu hôm nay chưa có bài Việt Nam nào; không có phiếu
  → runlog `skipped --issue "đạt trần 55 bài/tuần"`. (Bàn D, E, **R — Reviews (miễn trần, Chủ nhiệm duyệt 19/12/2026)**, tối đa 5 bài scene/tuần gắn tag `underground`/`indie` (Chủ nhiệm duyệt 20/12/2026, `cap.py` tự trừ), bản tin 06:35, BXH, Insights không bị trần.)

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
9. **Runlog bắt buộc `--minutes <số phút từ lúc bắt đầu lượt>`** (thiếu thì runlog.py báo lỗi, không ghi được) — thước đo chi phí
   ngân sách token. Bàn viết bài ghi thêm `--tier <bậc nguồn chính mỗi bài, vd A,B>` và `--image <bậc ảnh mỗi bài>` (QA kiểm).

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
**Dò trùng tự động trước khi claim** (họp 17/12): `python3 scripts/newsdesk/dupe_check.py "<tên nghệ sĩ/sự kiện>"` (30 ngày; RSS có sẵn
`rss_scan.py … --dupes` đánh dấu `[ĐÃ CÓ BÀI: slug]`). Chủ đề đã có bàn khác nhận hoặc đã có bài → bỏ (trừ khi có diễn biến mới đáng viết bài tiếp theo với góc mới). Bản tin ngành 06:35 là tóm tắt, không tính trùng.

## 2b. Phiếu giao việc của Tổng biên tập (làm NGAY sau §0, trước khi dò tin)

```bash
python3 scripts/newsdesk/db.py -q "$(python3 scripts/newsdesk/assign.py list --desk <A|B|C|D|E>)"
```
- Phiếu **prio 1** dành cho ban → phải làm trong lượt này (tính vào số bài của lượt). Chỉ được trả phiếu khi không đạt
  chuẩn NGUỒN §4: `assign.py drop --id <id> --reason "…"`. **Thiếu ảnh KHÔNG phải lý do trả phiếu** — đi hết thang ảnh PLAYBOOK §6 (bậc 7 luôn có).
- Tin chưa có nguồn chính chủ (lệch ngày, chờ công bố) → `assign.py wait --id <id> --reason "chờ <gì>"` (trạng thái "chờ nguồn");
  phiếu có hạn 72 giờ, quá hạn Tổng biên tập đóng hoặc giao lại. Báo sớm trong runlog khi phiếu không làm được.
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

## 6. Báo bất cập / đề xuất họp lên Chủ nhiệm (Chủ nhiệm cho phép 17/12/2026)

Mọi ban có quyền báo thẳng Chủ nhiệm khi quy tắc, công cụ, lịch hoặc việc được giao cản trở chất lượng — kèm **bằng chứng** (runlog/ngày/số liệu)
và **phương án** (ai làm, chi phí đơn vị/tuần). Được đề xuất Chủ nhiệm triệu tập họp (`docs/ops/HOP-toa-soan.md`).
```bash
python3 scripts/newsdesk/raise_issue.py --desk <A|B|C|D|E|TBT|MKT|BC|BXH|QA> --issue "…" --proposal "…" [--meeting] [--urgent] | python3 scripts/newsdesk/db.py -x
```
Thư ký tòa soạn (21:53) chuyển cho Chủ nhiệm mỗi tối. Việc **khẩn** (`--urgent`) và phiên có công cụ `fire_trigger` → gọi thêm
`fire_trigger` trigger_id `trig_01BVrh6Y62a2fSnxdtaiAWkM` với `text` = 1–3 câu tóm tắt (đánh thức phiên chính ngay). Không dùng để than phiền
chung chung; không tự đổi quy tắc thay vì báo.

## 7. Ban Chuẩn mực & Kiểm chứng = QA kỷ luật (từ 17/12/2026)

Ban Chuẩn mực kiểm mọi ban theo quy tắc cứng (`docs/ops/desks/QA-chuan-muc.md`, mã Q1–Q8). Vi phạm ghi `qa_violations`; lặp lại ≥ 2 lần/7 ngày
→ báo Chủ nhiệm và giao phiếu sửa (`--by qa`). Phiếu của QA là phiếu bắt buộc như phiếu Tổng biên tập.

## 8. Scene underground & indie (Chủ nhiệm giao 19/12/2026)
Mọi bàn A, B, C, D, E, R mở rộng đề tài sang underground miền Nam/miền Bắc, crew/hãng độc lập, ban nhạc indie/punk/rock và thị trường bên trong. Nguồn khai thác + hạn mức tuần + chuyên mục: `docs/ops/desks/SCENE-underground-indie.md`. Dữ kiện trong file là điểm xuất phát — vẫn phải xác minh nguồn chính chủ trước khi viết. Bàn nào xác minh được crew/ban/hãng mới → thêm vào file (PR) kèm nguồn.

## Tài khoản tác giả & giọng văn (28/12/2026)

Mỗi ban ký bài bằng tài khoản ban riêng và viết theo giọng văn riêng: **đọc [`GIONG-VAN.md`](GIONG-VAN.md) trước khi viết.** `make_sql.py` tự gán tác giả theo chuyên mục; ghi `"author"` trong spec khi cần.
