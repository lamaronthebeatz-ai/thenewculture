# TNC — Sổ tay vận hành tòa soạn tự động

> Mọi lượt tự động (bản tin, tin tức, BXH tuần/tháng, báo cáo, rà soát tuần) **đọc file này trước**.
> Đây là nguồn sự thật duy nhất; prompt của từng lịch chỉ mô tả phần riêng của lịch đó.
> Khi quy tắc ở đây mâu thuẫn với trí nhớ/thói quen → theo file này. Khi người dùng ra lệnh mới → theo người dùng, rồi cập nhật file này.

## 1. Thứ tự ưu tiên

1. **Chính xác** — không bịa, không đoán số liệu/ngày/tiểu sử. Thiếu xác minh → bỏ hoặc nói rõ "chưa xác nhận".
2. **Không gây hại** — ảnh đúng giấy phép, không đạo văn, không phá cấu trúc site, không đụng `hero_slots`, không chi tiền quảng cáo.
3. **Đúng quy trình** — lint trước khi đăng, kiểm trang sau khi đăng, ghi nhật ký.
4. **Đúng giờ, đủ lượng** — chỉ sau 3 điều trên. Thiếu tin chất lượng → đăng ít hơn, ghi lý do.

## 2. Hằng số hệ thống

| Mục | Giá trị |
|---|---|
| Site | https://thenewculture.pages.dev (KHÔNG có tên miền .vn) — trang bài `article-<slug>.html` |
| Supabase | project `fbszztwnkyvvrrstpcmr`; ghi qua MCP `execute_sql`; đọc công khai REST với publishable key (bảng `articles`) — bảng `chart_*` bị RLS chặn REST |
| Repo | `lamaronthebeatz-ai/thenewculture`, nhánh làm việc `claude/new-culture-homepage-hhwbgh`; chỉ `gh api` REST (GraphQL/porcelain bị chặn). Luồng: commit → PR → squash merge → `git reset --hard origin/main` → `git push --force-with-lease` |
| Build | `scripts/build.py` cần **python3.12**; dispatch `gh api -X POST repos/…/actions/workflows/main.yml/dispatches -f ref=main`; UPDATE DB không tự build |
| Tác giả | `tnc-editorial` (không dùng tên người thật) |
| Series | tin `tnc-radar` · review `tnc-reviews` · phân tích `tnc-breakdown` · lịch sử `tnc-origins` · nghệ sĩ mới `tnc-discovery` · BXH `tnc-selects` |
| Facebook | Page 1069205212951720; `scripts/social/fb_post.py` (`--check`, `--stats`, `--at HH:MM`, `--images`) |
| Báo cáo | `scripts/report/daily_metrics.py` + `data/report/config.json` (Cloudflare account/site tag) |

### Lịch (giờ VN)
| Giờ | Lịch | job (runlog) |
|---|---|---|
| 06:35 hằng ngày | Bản tin công nghiệp âm nhạc | `brief` |
| 07:53 / 14:53 | Tin tức đợt sáng / chiều | `news-sang` / `news-chieu` |
| 21:23 | Báo cáo ngày | `report` |
| Thứ Bảy 09:43 | 3 BXH tuần | `bxh-tuan` |
| Ngày 1, 10:17 | 3 BXH tháng | `bxh-thang` |
| Chủ nhật 10:37 | Rà soát chất lượng tuần | `review-tuan` |

## 3. Quy trình chuẩn mỗi lượt (bắt buộc theo thứ tự)

1. **Ngữ cảnh** — `git fetch origin main` + reset nhánh; đọc file này; truy vấn DB các bài gần nhất (tránh trùng).
2. **Tìm & xác minh** — xem §4. Ghi lại cho mỗi dữ kiện: nguồn (URL), bậc nguồn, loại khẳng định.
3. **Viết** ra file `.md` trong scratchpad (không viết thẳng trong SQL).
4. **Lint** — `python3 scripts/newsdesk/lint_article.py bai.md --type <loại> --title … --dek … --slug …`. ERROR → sửa đến khi hết. WARN → đọc từng cái, sửa nếu đúng.
5. **Ảnh** — `python3 scripts/newsdesk/commons_image.py "File:…" [--illustration --context "…"]`; chỉ dùng khi `ok: true`.
6. **SQL** — viết spec JSON rồi `python3 scripts/newsdesk/make_sql.py spec.json > pub.sql` (tự lint lại, kiểm slug, chặn `$tnc$`). Dán vào `execute_sql`; mỗi lần < 30KB.
7. **Build & kiểm trang** — `python3 scripts/newsdesk/verify_live.py --dispatch [--expect "chuỗi mới"] <slug> …` (chờ build, lặp tới khi 200, bắt markdown thô/JSON-LD lỗi/thiếu ảnh). Khi SỬA bài/ảnh đã có, BẮT BUỘC `--expect` một chuỗi chỉ có trong bản mới (Cloudflare có thể trả bản cũ vài phút sau build). Lỗi → sửa ngay rồi chạy lại.
8. **Nhật ký** — `python3 scripts/newsdesk/runlog.py --job … --status … --published … --metric … --issue … --lesson …` → dán SQL. Ghi cả lượt bị bỏ qua (`skipped`) và thất bại (`failed`).
9. **Báo cáo** ngắn cho người dùng (định dạng riêng của từng lịch).

## 4. Chuẩn xác minh

**Bậc nguồn**
- **A — chính chủ**: thông cáo/blog/newsroom của công ty, nghệ sĩ, ban tổ chức, tổ chức quản lý quyền, đơn vị công bố BXH (Billboard/Luminate, Official Charts), văn bản pháp lý/tòa án, dữ liệu API chính thức (YouTube Data API), dữ liệu TNC tự đo.
- **B — báo uy tín**: báo ngành (MBW, Billboard, Music Week, Variety, FT/Bloomberg/Reuters…), báo âm nhạc lớn, báo chính thống Việt Nam.
- **C — dò tin**: trang giải trí, mạng xã hội, kenh14/saostar — chỉ để phát hiện, **không** đủ để đăng.

**Ngưỡng đăng**: 1 nguồn A, hoặc ≥ 2 nguồn B độc lập khớp nhau. Số liệu (doanh thu, lượt xem, ngày, thứ hạng) phải khớp ở cả 2 nguồn; lệch → dùng nguồn A hoặc ghi khoảng/"khoảng".

**Phân loại khẳng định** (ghi rõ trong bài khi cần): thông báo chính thức · số liệu doanh nghiệp tự công bố (chưa kiểm toán) · cáo buộc trong tố tụng (chưa phán quyết) · đánh giá/nhận định chuyên môn · dữ liệu TNC tự đo (kèm thời điểm đo).

**Tự kiểm trước khi đăng**: đọc lại từng câu có con số, tên riêng, ngày tháng, từ tuyệt đối ("duy nhất", "đầu tiên", "kỷ lục", "N bài") → đối chiếu nguồn hoặc đếm lại bằng script. Không viết điều không kiểm được (hãng đĩa, xuất thân, tuổi, thành viên nhóm…).

Kỹ thuật: WebFetch bị chặn → dùng nhiều truy vấn WebSearch song song (mode `extended` cho tin < 48h); báo Việt thường đọc được bằng `curl` trực tiếp (vd tuoitre.vn — lấy khối `detail-content`).

## 5. Chuẩn viết

- **Văn phong nguồn** (yêu cầu người dùng): không "theo [báo]", "X đưa tin", "dẫn lại", "báo chí ghi nhận/cho biết", "nhiều/một số trang tin", không dòng "Nguồn: <báo>", không để tên báo làm chủ ngữ dẫn nguồn. Gắn link vào cụm dữ kiện. Được nêu chủ thể phát ngôn thật. `common.BANNED` là danh sách máy kiểm.
- **Độ dài** (`common.LENGTH`): tin 600–900 · phân tích/feature 900–1.400 · review album 900–1.300 · review single 600–900 · review live 800–1.200 · chuyên sâu 1.500–2.500 · bản tin 1.800–3.000 · BXH tuần Việt 600–900, UG/Indie 450–700. Đủ bằng nội dung thật, không độn.
- **Cấu trúc**: lede nêu điều mới nhất trong 1–2 câu đầu; H2 rõ; kết "Góc nhìn TNC" (tin/phân tích/review); dek 1–2 câu ≤ 320 ký tự; title ≤ 110 ký tự, có tên riêng + điều mới.
- **Liên kết nội bộ**: [chữ](article-<slug>.html), trang nghệ sĩ `nghe-si-<slug>.html`, BXH `bxh-nhac-viet.html`… ≥ 1 link nội bộ/bài khi có bài liên quan. Bảng markdown `| a | b |` + `|---|---|` được hỗ trợ.
- **BXH**: trường `artist` dạng "Nghệ sĩ ft. Khách" / nhiều người cách dấu phẩy / phần trong ngoặc bị bỏ qua — build tách tên để sinh trang nghệ sĩ.
- Mỗi ngày ≥ 1 bài Việt Nam. Không bịa trích dẫn/phỏng vấn. Không review khi chưa đủ thông tin về tác phẩm.

## 6. Chuẩn ảnh

- Chỉ Wikimedia Commons (PD/CC0/CC BY/CC BY-SA) hoặc press kit ghi rõ cho báo chí. Cấm Google Images, mạng xã hội, ảnh báo khác, bìa album/poster.
- Ảnh bìa **ngang, rộng ≥ 960px**, không trùng 15 bài gần nhất (`commons_image.py` kiểm cả 3). Ảnh minh họa ghi "Ảnh minh họa: …" và không gây hiểu nhầm là ảnh của chính sự kiện; ảnh nghệ sĩ cũ ghi năm/bối cảnh.
- Không dùng UA giả trình duyệt với Wikimedia; `upload.wikimedia.org` trả 429 cho bot → build CI tự mirror ảnh về `img/covers/`.
- Soát nội dung ảnh: biểu tượng chính trị/quốc gia nổi bật, logo thương hiệu khác, người không liên quan làm chủ thể → chọn ảnh khác.

## 7. Trang chủ

- HERO = 3 bài `hero_priority`, ≤ 72 giờ, ≥ 1 bài Việt Nam nếu đủ tầm, không 2 bài cùng sự kiện. Bản tin ngành không lên Hero.
- COVER STORY = 1 bài `featured`, ưu tiên phân tích/feature dài, giữ tối đa 3–4 ngày.
- Mọi UPDATE trang chủ → dispatch build.

## 8. Sự cố đã biết → cách xử lý

| Sự cố | Xử lý |
|---|---|
| Cloudflare trả 404 1–3 phút sau build | `verify_live.py` tự lặp; không kết luận lỗi sớm |
| Cloudflare trả bản CŨ (200) vài phút sau build khi sửa bài | `verify_live.py --expect "<chuỗi mới>"` |
| kworb `vn_weekly` chưa cập nhật | dùng cột 7Day của `vn_daily`, ghi rõ trong bài; trang nghệ sĩ kworb cũ > 14 ngày → S = 0 |
| Spotify API: endpoint lô 403, gọi dồn bị khóa ~22h | chỉ gọi từng mục, ≤ 20 lượt/lần, gặp 429 thì dừng |
| Wikimedia API/search 429 | dùng `index.php?search=…&ns6=1&fulltext=1` và đọc trang File: |
| Regex `{0,400}` lỗi trong Postgres | dùng `strpos/substr` |
| `replace()` SQL chồng đoạn | gộp đoạn sửa (khoảng cách < 120 ký tự), thử cục bộ trước |
| Tag không có unique(slug) | INSERT tag bằng `where not exists … deleted_at is null` |
| Link nội bộ hiện markdown thô | đã sửa (PR #125) — chỉ dùng dạng `ten-trang.html` |
| Facebook: User token | script tự đổi sang Page token; insights dùng `post_media_view`/`page_media_view` (impressions đã bị Meta bỏ) |
| Gắn tag Page nghệ sĩ qua API | không làm được (thiếu Page Mentioning) — người dùng đã quyết định bỏ |
| Ảnh dọc/nhỏ lọt làm bìa | luôn qua `commons_image.py` |
| Bộ lọc CSS `[class*=sticky]` ẩn cả `<body>` khi chụp màn hình | chỉ ẩn `.promo-banner` |

## 9. Chỉ số chất lượng (rà soát tuần chấm)

| Chỉ số | Mục tiêu |
|---|---|
| Bài lint ERROR sau khi đăng | 0 |
| Cụm văn phong cấm | 0 |
| Bài có ảnh bìa hợp lệ (ngang ≥ 960px, giấy phép) | ≥ 95% |
| Bài đạt khung độ dài | ≥ 90% |
| Link nguồn ngoài / bài (trừ BXH) | ≥ 4 |
| Bài có ≥ 1 link nội bộ | ≥ 80% |
| Trang lỗi (≠ 200, markdown thô) | 0 |
| Lượt chạy `failed` | 0; `partial` có lý do |
| Bài Việt Nam / ngày | ≥ 1 |
| Đính chính sau đăng | ghi lại 100% |

## 10. Bài học (rà soát tuần cập nhật — mới nhất ở trên)

- 2026-12-05 — Sửa ảnh bìa xong, build success, trang 200 nhưng vẫn là bản cũ → kiểm tra "đã lên" phải dựa trên nội dung mới (`--expect`), không chỉ mã HTTP.

- 2026-12-05 — Ảnh bìa bài nhạc mới 4/12 là ảnh dọc 500px: đã thêm `commons_image.py` chặn ảnh dọc/nhỏ/trùng.
- 2026-12-05 — Tuổi Trẻ đọc được bằng curl → dùng để đối chiếu danh sách đề cử; ghi chú cũ "nhóm hát 7 ứng viên" sai (thực tế 3) → luôn đối chiếu danh sách với bài gốc trước khi đăng.
- 2026-12-05 — Khẳng định "X xuất hiện ở nhiều hạng mục nhất" sai lúc nháp (Hoàng Dũng 4 > Phương Mỹ Chi 3) → mọi so sánh "nhiều nhất/duy nhất" phải đếm bằng script.
- 2026-12-04 — Bảng kworb tuần chưa cập nhật tối thứ Sáu → dời BXH tuần sang sáng thứ Bảy + chặn chạy trùng.
