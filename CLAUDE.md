# CLAUDE.md — The New Culture (TNC)

> Đọc file này đầu tiên ở mọi phiên. Quy trình vận hành tòa soạn tự động chi tiết nằm ở
> [`docs/ops/PLAYBOOK.md`](docs/ops/PLAYBOOK.md) — nguồn sự thật cho mọi lượt tự động.
> Cập nhật lần cuối: 28/12/2026 (ban Classic Culture, trần 55 bài/tuần).

## 1. TNC là gì

- **Tôn chỉ (từ 06/12/2026):** tạp chí độc lập về **âm nhạc Việt Nam** — mọi dòng nhạc, từ underground
  đến mainstream. Trước đây TNC chỉ dành cho hip-hop underground Việt Nam; giọng văn, chuẩn biên tập,
  thiết kế giữ nguyên, chỉ **quy mô** mở rộng. Tin quốc tế vẫn có khi có ý nghĩa với ngành/khán giả Việt.
- Mô tả chính thức (Site Settings + Footer): **"Tạp chí nghiên cứu âm nhạc đương đại đầu tiên tại Việt Nam."**
- Site tĩnh: https://thenewculture.net (Cloudflare Pages, tên miền mua 12/12/2026; `thenewculture.pages.dev` và `www.` tự chuyển 301 qua `functions/_middleware.js`).
- Dashboard biên tập (TNCOS): https://thenewculturedashboard.pages.dev — mã nguồn `dashboard/` (React + Vite + Supabase).
- Facebook Page "The New Culture" (id 1069205212951720).
- Ngôn ngữ làm việc với chủ tạp chí: **tiếng Việt**, ngắn gọn.

## 2. Nguyên tắc số 1: Dashboard là trung tâm biên tập

Mọi thứ biên tập viên có thể muốn đổi **phải nằm trong dữ liệu Dashboard quản lý**, không viết cứng vào code:

| Nội dung | Bảng Supabase | Màn hình Dashboard |
|---|---|---|
| Bài viết, ảnh bìa, credit, hero/featured | `articles`, `article_tags`, `tags` | Articles, Tags, Hero Manager |
| Chuyên mục & tiểu mục | `categories` (`parent_id`, `sort_order`) | Categories |
| Series | `series` | Series |
| Menu đầu trang 2 cấp | `menus` (key `header_primary`) + `menu_items` (`parent_id`, `link_kind` = category/series/article/external/custom_path) | Menu Builder |
| Menu phụ | `menus` key `quick_link`, `header_mega`, `footer`, `social` | Menu Builder |
| Mô tả site, logo, mạng xã hội, analytics | `site_settings` | Site Settings |
| Footer | `footer_settings`, `footer_partners` | Footer Builder |
| Reviews: tác phẩm, nghệ sĩ, điểm 0–10, ảnh bìa, dòng nhạc, Essential, Featured | `reviews` (khóa `article_id`), `review_genres` | Reviews |
| Nghệ sĩ BXH (duyệt cờ Việt/Underground/Indie) | `chart_artists` | Nghệ sĩ BXH |
| Lịch diễn (buổi diễn, vé, poster; khối trang chủ `events_week`, `lich-dien.html`, `su-kien-*.html`) | `events` | Lịch diễn |
| Bố cục trang | `page_layouts`, `layout_blocks` | Bố cục Website |
| Nhật ký thay đổi | `activity_log` | Activity Log |

Quy tắc khi Claude sửa dữ liệu:
1. Ghi thẳng vào đúng bảng trên (qua MCP Supabase `execute_sql`, project `fbszztwnkyvvrrstpcmr`) để thay đổi **hiện ngay trong Dashboard**.
2. Mỗi thay đổi cấu trúc (chuyên mục, series, menu, cài đặt) → thêm 1 dòng `activity_log` (`actor_email='claude-newsroom'`, `action`, `target_type`, `metadata` mô tả).
3. Code (`scripts/build.py`) chỉ **đọc** dữ liệu để hiển thị; chỉ giữ giá trị viết cứng làm *fallback* khi bảng rỗng.
4. Trước khi đổi cấu trúc/định hướng: **gửi đề xuất, chờ chủ tạp chí đồng ý** rồi mới làm.
5. Không đụng `hero_slots` (GIF hero do chủ tạp chí quản lý). Không xoá bài (chỉ xoá mềm khi được yêu cầu).

## 3. Cây chuyên mục (06/12/2026)

Trục chuyên mục = **loại bài**. Khu vực (`viet-nam` / `quoc-te`), dòng nhạc, nghệ sĩ đi bằng **tag**.
Slug cũ được giữ nguyên để không gãy link (vì vậy có vài slug không khớp tên, vd `phong-van` = "Nghệ sĩ").

| Mục (slug) | Tiểu mục (slug) |
|---|---|
| Tin tức `tin-tuc` | Phát hành mới `phat-hanh-moi` · Concert & Sự kiện `su-kien-luu-dien` · Giải thưởng `giai-thuong` · Bảng xếp hạng `bang-xep-hang` · Công nghiệp âm nhạc `cong-nghiep-am-nhac` |
| **Reviews** `danh-gia` (18/12/2026) | Album Reviews `danh-gia-album` · EP Reviews `danh-gia-ep` · Track Reviews `danh-gia-single-mv` · Live Reviews `danh-gia-live` · Reissue Reviews `danh-gia-reissue` · Retrospective Reviews `danh-gia-retrospective` · Track-by-track `danh-gia-track-by-track` · Producer Reviews `danh-gia-producer` · Special Projects `danh-gia-dac-biet` |
| Nghệ sĩ `phong-van` | Phỏng vấn `phong-van-nghe-si` · Chân dung `chan-dung` · Nghệ sĩ mới `nghe-si-moi` · Người làm nghề `phong-van-hau-truong` |
| Dòng nhạc `am-nhac` | Rap / Hip-hop `hip-hop-rap` · V-pop `v-pop` · Indie `indie-alternative` · R&B / Soul `rnb-soul` · Rock / Metal `rock-metal` · Điện tử `dien-tu-edm` · Dân gian đương đại `dan-gian-duong-dai` · Bolero & Trữ tình `bolero-tru-tinh` · K-pop & Châu Á `k-pop-chau-a` |
| Chuyên sâu `nghien-cuu` | Phân tích `phan-tich` · Lịch sử nhạc Việt `lich-su-am-nhac` · Dữ liệu & Xu hướng `du-lieu-xu-huong` · Kiến thức âm nhạc `kien-thuc-am-nhac` · Góc nhìn `goc-nhin` (bài quan điểm của ban biên tập) · Kinh doanh âm nhạc `kinh-doanh-am-nhac` |
| Văn hóa `van-hoa` | Thời trang & Phong cách `thoi-trang-phong-cach` · Nhạc phim & Truyền hình `nhac-phim-giai-tri` · Mạng xã hội & Trend `mang-xa-hoi-trend` |
| **Classic Culture** `classic-culture` (28/12/2026) | Tin hòa nhạc `cc-tin-hoa-nhac` · Nghe cổ điển `cc-nghe-co-dien` · Review `cc-review` · Chân dung `cc-chan-dung` · Thị trường & Thiết chế `cc-thi-truong` |
| Cộng đồng `cong-dong` | Scene địa phương `scene-dia-phuong` · Sự kiện TNC `su-kien-tnc` |
| Hình ảnh `hinh-anh` | Phóng sự ảnh `phong-su-anh` · Video `video` |

- **Reviews** (Chủ nhiệm duyệt 18/12/2026, kiểu Pitchfork): `category-danh-gia.html` = trang chủ Reviews (Featured, Latest, TNC Essential, Browse by Genre); tiểu mục = kho lưu trữ có lọc; `reviews-archive.html` (lọc dòng nhạc/loại, sắp xếp thời gian/điểm, tìm nghệ sĩ/album, load more); `reviews-thang-diem.html`. Trang bài review có điểm 0.0–10.0 + nhãn, JSON-LD Review. Dữ liệu ở bảng `reviews` (`render_review_page`, `_load_reviews` trong build.py). Bài thuộc Reviews chưa có dòng `reviews` hiển thị như bài thường.
- **Classic Culture** (Chủ nhiệm duyệt 28/12/2026): ban CC, cổ điển & hàn lâm tại Việt Nam; trang mục có masthead logo `public/img/cc/cc-logo.png`; MỌI tên tiểu mục CC trên site có logo CC nhỏ phía trước (`CC_MARK_CH` + `_cc_mark_labels()` trong build.py — tiểu mục CC có tên trùng mục khác như "Chân dung" vẫn phân biệt được). Menu đầu trang: Classic Culture ▾ sau Reviews.
- Bài gán vào **tiểu mục** cụ thể nhất; trang mục cha tự gộp bài của tiểu mục.
- Trang tiểu mục gom thêm bài có **tag trùng slug tiểu mục** hoặc bí danh trong `CATEGORY_TAG_ALIASES`
  (`scripts/build.py`) — vì thế các trang "Dòng nhạc" có bài dù bài thuộc chuyên mục loại bài khác.
- Đã xoá mềm: `pop-quoc-te` (0 bài). Đã đổi tên: Sự kiện & Lưu diễn → Concert & Sự kiện, Ngành công nghiệp →
  Công nghiệp âm nhạc, Phỏng vấn (mục) → Nghệ sĩ, Producer & Hậu trường → Người làm nghề, Thể loại nhạc → Dòng nhạc,
  Lịch sử âm nhạc → Lịch sử nhạc Việt, Nhạc phim & Giải trí → Nhạc phim & Truyền hình, Live & Concert → Concert & Live.

## 4. Series — đã GỘP vào chuyên mục (06/12/2026)

Series không còn là tầng điều hướng trên site. Bảng `series` có cột `merge_category_id`
(Dashboard › Series › "Gộp vào chuyên mục"):

| Series | Gộp vào |
|---|---|
| TNC Radar | Tin tức |
| TNC Selects | Tin tức › Bảng xếp hạng (menu BXH) |
| TNC Reviews · Records · Tracks | Đánh giá · Album & EP · Single & MV |
| TNC Profiles · Discovery | Nghệ sĩ › Chân dung · Nghệ sĩ mới |
| TNC Breakdown | Chuyên sâu › Phân tích |
| TNC Editorial | Chuyên sâu › **Góc nhìn** (tiểu mục mới cho bài quan điểm) |
| TNC Origins · Timeline | Chuyên sâu › Lịch sử nhạc Việt |
| TNC Music 101 | Chuyên sâu › Kiến thức âm nhạc |
| TNC Culture | Văn hóa |
| TNC Community · Behind The Culture | Cộng đồng › Sự kiện TNC |
| **Giữ riêng** | **TNC Premium** (phát triển sau) · **Inside The Culture** (series phỏng vấn sau này; menu Nghệ sĩ › Inside The Culture tự hiện khi có bài) |

Cách hiển thị (`_apply_series_merge()` trong build.py): bài thuộc series đã gộp (hoặc không có series)
hiển thị **chuyên mục của chính bài** ở nhãn thẻ, breadcrumb, bài trước/sau. Tên series **không** hiện trong
trang bài. Trang `series-<slug>.html` cũ chuyển hướng về chuyên mục; `all-series.html` → `all-categories.html`.
Ngoại lệ giữ trang: `series-tnc-profiles.html` = danh bạ "Hồ sơ nghệ sĩ", `series-tnc-community.html` = "Cộng đồng TNC"
(các khối trang chủ dẫn tới). Khối "Series" trang chủ đã tắt (Bố cục Trang chủ › `series_grid`).
Khi đăng bài vẫn gán series nội bộ như cũ (tin `tnc-radar`, review `tnc-reviews`, phân tích `tnc-breakdown`,
quan điểm `tnc-editorial`, lịch sử `tnc-origins`, nghệ sĩ mới `tnc-discovery`, kiến thức `tnc-music-101`,
BXH `tnc-selects`) — chỉ để thống kê; người đọc thấy chuyên mục.

## 5. Menu đầu trang

- Dữ liệu: Menu Builder, key `header_primary`, 2 cấp. Thứ tự: Tin tức ▾ · Reviews ▾ · Nghệ sĩ ▾ · Dòng nhạc ▾ ·
  Chuyên sâu ▾ · Văn hóa ▾ · Cộng đồng ▾ · Hình ảnh ▾ · BXH ▾ (3 bảng TNC Selects + bảng tháng) · Quốc tế (trang tag `quoc-te`).
  Bấm vào mục chỉ MỞ danh sách tiểu mục (dòng đầu "Tất cả … →" vào trang mục). Footer cũng nằm trong Menu Builder (key `footer`).
- Hiển thị (`masthead()` + `_visible_menu()` trong `scripts/build.py`): máy tính — rê chuột hiện tiểu mục;
  điện thoại — menu ☰ có cột "Chuyên mục" dạng mở/đóng. Mục/tiểu mục **chuyên mục (hoặc series) chưa có bài tự ẩn**,
  có bài là tự hiện lại (dữ liệu menu không cần sửa).
- Thêm tiểu mục mới → thêm mục tương ứng trong Menu Builder.

## 6. Kiến trúc kỹ thuật

| Phần | Vị trí / ghi chú |
|---|---|
| Build site | `scripts/build.py` (**python3.12**), đọc Supabase REST (publishable key), ghi `public/`. CI (`.github/workflows/main.yml`) build & commit `public/` khi push main, theo lịch, hoặc dispatch. Không commit `public/` từ build thử cục bộ (`git checkout -- public && git clean -fdq public`). |
| CSS | `scripts/style.css` → `public/style.css`. Font: **Newsreader** (tiêu đề) + **Inter** (thân bài và mọi nhãn/tag/nút). IBM Plex Mono đã bỏ (06/12/2026) — biến `--f-mono` nay trỏ Inter. |
| SEO | Canonical/og:url/JSON-LD/sitemap/news-sitemap/RSS/IndexNow dùng URL **không đuôi .html** (Pages chuyển 308) — `_canonicalize_abs_urls()`. Search Console đã xác minh (meta tag). |
| Bảng xếp hạng | TNC Selects tuần (Nhạc Việt top 20, Hip-hop Underground top 10, Indie top 10) & tháng; dữ liệu `chart_*`, `data/chart/README.md`; trang `bxh*.html`, `nghe-si-*.html`. |
| Newsdesk tools | `scripts/newsdesk/` — `lint_article.py` (≥ 2 link nội bộ, cụm cấm, độ dài), `suggest_links.py`, `official_image.py`, `commons_image.py`, `make_sql.py`, `verify_live.py` (`--expect "<trang>::chuỗi"`), `runlog.py`, `audit_week.py`, `rss_scan.py` (dò tin qua RSS), `db.py` (SQL qua REST RPC `tnc_exec` bằng khóa bí mật do proxy gắn — dùng trong phiên tự động không có MCP). |
| Facebook | `scripts/social/fb_post.py` (`--check`, `--stats`, `--at HH:MM`, `--format auto|photo|link`, `--images`, `--comment`), `chart_cards.js` (ảnh BXH). Post ảnh/album: chữ KHÔNG có link và credit ảnh; link bài nằm ở **bình luận đầu tiên** (PLAYBOOK §7b). Token do proxy gắn — không in/không tự thêm token. |
| Báo cáo | `scripts/report/daily_metrics.py` + `data/report/config.json` (Cloudflare account/site tag). |
| Git | Nhánh làm việc `claude/new-culture-homepage-hhwbgh`. Chỉ `gh api` REST. Luồng: commit → PR → squash merge → `git reset --hard origin/main` → `git push --force-with-lease`. |

## 7. Lịch tự động — BÀN BIÊN TẬP (từ 11/12/2026)

Mỗi lượt chạy trong một phiên mới; hướng dẫn nằm trong `docs/ops/desks/` (README + file từng bàn). Từ 13/12/2026 mỗi lượt là **một chức danh tòa soạn** (sơ đồ `docs/ops/MASTHEAD.md`); Tổng biên tập giao đề tài qua `assign.py`, đính chính công khai qua `correction.py`. **KPI toàn tạp chí** (duyệt 13/12/2026): `docs/ops/KPI.md`, mục tiêu `data/kpi/targets.json`, đo `scripts/report/kpi.py`. **Họp tòa soạn** (duyệt 17/12/2026): chỉ khi Chủ nhiệm triệu tập, mỗi ban 1 agent nêu khó khăn + phương án, quy trình `docs/ops/HOP-toa-soan.md`; mọi ban được báo bất cập/đề xuất họp lên Chủ nhiệm (`raise_issue.py`, desks README §6). **Ban Chuẩn mực = QA kỷ luật** (từ 17/12/2026, lượt 21:05, `desks/QA-chuan-muc.md`, `qa_check.py`). Họp 17/12 duyệt: không bỏ bài vì ảnh (thang ảnh PLAYBOOK §6, bậc cuối `library_image.py` — ảnh thật; thẻ chữ nền đen bị cấm từ 18/12), trần 55 bài/tuần (nâng từ 45 ngày 28/12/2026; Reviews và review Classic Culture miễn trần, không tính vào trần), phiếu hạn 72 giờ, dò trùng 30 ngày, Facebook ≥ 50% ảnh, khung 19:15/20:15 (12:15 chỉ tin nóng, bỏ 21:15). **Ngân sách token** (duyệt 15/12/2026): 1 đơn vị = 1% hạn mức tuần, `docs/ops/BUDGET.md`, `scripts/report/budget.py`; mọi đề xuất mới kèm chi phí đơn vị/tuần; mọi runlog có `--minutes`. Bảng lịch đầy đủ: PLAYBOOK §2 "Lịch".
Bàn A tin Việt Nam (07:40, 14:40) · Bàn B quốc tế & châu Á (08:20, 16:20) · Bàn C kinh doanh & công nghiệp (bản tin 06:35, bài sâu 11:30) ·
Bàn D kiến thức kinh doanh âm nhạc (T2/T4/T6 10:00, tiểu mục `kinh-doanh-am-nhac`) · Bàn E phân tích dữ liệu & chuyên sâu (T3/T5/T7 13:00) ·
Bàn R **Phê bình âm nhạc — Reviews** (hằng ngày 15:10, 7 bài/tuần, 8 định dạng Album/Track/EP/Live/Reissue/Retrospective/Track-by-track/Producer, `desks/R-phe-binh.md`, chấm điểm bằng `scripts/newsdesk/review_score.py`: rubric 5 tiêu chí, mỗi tiêu chí phải có căn cứ, hiệu chuẩn chống lạm phát điểm; Essential/Featured do TBT/Chủ nhiệm quyết) ·
Ban **Classic Culture — CC** (T3/T5/T7 10:40, 3 bài/tuần, thử 4 tuần từ 29/12/2026, `desks/CC-classic-culture.md`, tác giả `tnc-classic`, 3 đơn vị/tuần lấy từ quỹ Chủ nhiệm 18 → 15) ·
Tổng biên tập (09:30, 17:30: Hero/Cover + duyệt post Facebook) · Marketing & Tăng trưởng (T2 08:50 kế hoạch tuần; 11:45, 17:45 xếp post Facebook ở 19:15, 20:15 + 12:15 chỉ tin nóng; ngày 2 kế hoạch tháng) · Bình luận link FB 19:50/20:50 ·
Báo cáo 21:23 · BXH tuần T7 09:43 · BXH tháng ngày 1 · Rà soát tuần CN 10:37 · TNC Insights "Nhịp thị trường" ngày 3 hằng tháng (`docs/ops/desks/INS-xu-huong.md`, sổ dự đoán `data/insights/forecasts.json`). Các bàn viết bài KHÔNG tự đăng Facebook/đổi Hero. **Tác giả = tài khoản ban** (duyệt 28/12/2026): `tnc-newsdesk`, `tnc-business`, `tnc-data`, `tnc-phe-binh`, `tnc-charts`, `tnc-editorial`, `tnc-classic` (+ `lamar` cho bài Chủ nhiệm); giọng văn từng ban ở `docs/ops/desks/GIONG-VAN.md`, `make_sql.py` tự gán theo chuyên mục.
Phạm vi từ 10/12/2026: mọi thứ về âm nhạc, kể cả kinh doanh/công nghiệp âm nhạc và kiến thức kinh doanh âm nhạc; Việt Nam ≥ 50% số bài.

## 8. Chuẩn biên tập (tóm tắt — đầy đủ trong PLAYBOOK §4–§6)

- **Chính xác trước hết**: 1 nguồn chính chủ hoặc ≥ 2 nguồn uy tín độc lập; không bịa số liệu/trích dẫn/tiểu sử.
- **Văn phong nguồn**: KHÔNG "theo [báo]", "đưa tin", "dẫn lại", "báo chí ghi nhận", "nhiều trang tin", dòng "Nguồn: …"; gắn link thẳng vào cụm dữ kiện. Billboard/Luminate được nêu với tư cách đơn vị công bố BXH.
- **Ảnh bìa liên quan trực tiếp** (điểm đ khoản 1 Điều 25 Luật SHTT, Điều 28 NĐ 17/2023): MV/video chính thức → ảnh chính chủ/poster → Openverse/Commons đúng chủ thể → bối cảnh → minh họa → thư viện ảnh bối cảnh (`library_image.py`). **Không bao giờ bỏ bài vì ảnh; CẤM thẻ chữ nền đen** (`cover_card.py` đã khóa 18/12/2026). Luôn ghi tác giả + nguồn. Cấm ảnh báo khác, kho ảnh thương mại, watermark, fancam, Shorts dọc, ảnh AI giả nghệ sĩ.
- **Ảnh nghệ sĩ cung cấp**: bài về nghệ sĩ có gửi tệp ảnh (đã đồng ý quyền dùng) phải chèn thêm ảnh giữa bài — chân dung 3–5 ảnh, tin phát hành 2–3 ảnh, chú thích ghi nhiếp ảnh gia; nhiều ảnh liền nhau tự thành lưới 2 cột (PLAYBOOK §6).
- **Độ dài chuẩn quốc tế**: tin 600–900 từ · phân tích 900–1.400 · review album 900–1.300 · chuyên sâu 1.500–2.500 · bản tin 1.800–3.000.
- Mỗi ngày ≥ 1 bài Việt Nam; mỗi bài tin/phân tích/review ≥ 2 link nội bộ.

## 9. An toàn & bảo mật

- Không in, không yêu cầu dán token/secret vào chat; token đi qua Network secrets của môi trường.
- Email và thông tin cá nhân của chủ tạp chí là riêng tư — không gửi ra dịch vụ ngoài.
- Không dùng API không chính thức của YouTube; không giả User-Agent trình duyệt với Wikimedia.
- Không chi tiền quảng cáo, không mua like/follow, không spam nhóm/bình luận.
- Không chép nguyên văn nguồn.
- **Không bao giờ nhắc tới AI/quy trình tự động trong nội dung công khai** (bài, trang ban, giới thiệu, Facebook, phản hồi bạn đọc) — Chủ nhiệm quyết 28/12/2026. Tạp chí xuất hiện như tòa soạn chuyên nghiệp ký tên các ban. Đồng thời KHÔNG bịa nhà báo là người thật (tên/ảnh mặt/tiểu sử giả). Tin về AI trong ngành nhạc vẫn viết bình thường.
