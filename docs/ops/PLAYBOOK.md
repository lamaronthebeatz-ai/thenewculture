# TNC — Sổ tay vận hành tòa soạn tự động

> Mọi lượt tự động (bản tin, tin tức, BXH tuần/tháng, báo cáo, rà soát tuần) **đọc file này trước**.
> Đây là nguồn sự thật duy nhất; prompt của từng lịch chỉ mô tả phần riêng của lịch đó.
> Khi quy tắc ở đây mâu thuẫn với trí nhớ/thói quen → theo file này. Khi người dùng ra lệnh mới → theo người dùng, rồi cập nhật file này.

## 0. Tôn chỉ (từ 06/12/2026)

TNC là **tạp chí về âm nhạc Việt Nam** — mọi dòng nhạc, từ underground đến mainstream (trước đây: riêng hip-hop underground). Giọng văn, chuẩn xác minh, chuẩn ảnh giữ nguyên; chỉ quy mô mở rộng. Tin quốc tế vẫn đăng khi có ý nghĩa với ngành/khán giả Việt, gắn tag `quoc-te`. **Dashboard là trung tâm biên tập**: chuyên mục, series, menu, mô tả site, footer đều nằm trong bảng mà Dashboard quản lý — không viết cứng vào code (chi tiết: `CLAUDE.md`).

## 1. Thứ tự ưu tiên

1. **Chính xác** — không bịa, không đoán số liệu/ngày/tiểu sử. Thiếu xác minh → bỏ hoặc nói rõ "chưa xác nhận".
2. **Không gây hại** — ảnh đúng giấy phép, không đạo văn, không phá cấu trúc site, không đụng `hero_slots`, không chi tiền quảng cáo.
3. **Đúng quy trình** — lint trước khi đăng, kiểm trang sau khi đăng, ghi nhật ký.
4. **Đúng giờ, đủ lượng** — chỉ sau 3 điều trên. Thiếu tin chất lượng → đăng ít hơn, ghi lý do.

## 2. Hằng số hệ thống

| Mục | Giá trị |
|---|---|
| Site | https://thenewculture.net (từ 12/12/2026; thenewculture.pages.dev và www tự chuyển 301 về đây) — trang bài `article-<slug>.html` |
| Supabase | project `fbszztwnkyvvrrstpcmr`; ghi qua MCP `execute_sql`; đọc công khai REST với publishable key (bảng `articles`) — bảng `chart_*` bị RLS chặn REST |
| Repo | `lamaronthebeatz-ai/thenewculture`, nhánh làm việc `claude/new-culture-homepage-hhwbgh`; chỉ `gh api` REST (GraphQL/porcelain bị chặn). Luồng: commit → PR → squash merge → `git reset --hard origin/main` → `git push --force-with-lease` |
| Build | `scripts/build.py` cần **python3.12**; dispatch `gh api -X POST repos/…/actions/workflows/main.yml/dispatches -f ref=main`; UPDATE DB không tự build |
| Tác giả | `tnc-editorial` (không dùng tên người thật) |
| Chuyên mục | xem §2b (cây mới 06/12/2026) |
| Series | tin `tnc-radar` · review `tnc-reviews` · phân tích `tnc-breakdown` · lịch sử `tnc-origins` · nghệ sĩ mới `tnc-discovery` · BXH `tnc-selects` |
| Facebook | Page 1069205212951720; `scripts/social/fb_post.py` (`--check`, `--stats`, `--at HH:MM`, `--images`) |
| Báo cáo | `scripts/report/daily_metrics.py` + `data/report/config.json` (Cloudflare account/site tag) |

### 2b. Cây chuyên mục (bảng `categories`, sửa trong Dashboard › Categories)

Trục chuyên mục = **LOẠI BÀI**; khu vực (`viet-nam`/`quoc-te`), dòng nhạc, nghệ sĩ đi bằng **TAG**. Gán bài vào TIỂU MỤC cụ thể nhất (make_sql nhận slug). Slug cũ giữ nguyên để không gãy link.

| Mục (slug) | Tiểu mục (slug) |
|---|---|
| Tin tức (`tin-tuc`) | Phát hành mới `phat-hanh-moi` · Concert & Sự kiện `su-kien-luu-dien` · Giải thưởng `giai-thuong` · Bảng xếp hạng `bang-xep-hang` · Công nghiệp âm nhạc `cong-nghiep-am-nhac` |
| Đánh giá (`danh-gia`) | Album & EP `danh-gia-album` · Single & MV `danh-gia-single-mv` · Concert & Live `danh-gia-live` |
| Nghệ sĩ (`phong-van`) | Phỏng vấn `phong-van-nghe-si` (chỉ khi có phỏng vấn thật) · Chân dung `chan-dung` · Nghệ sĩ mới `nghe-si-moi` · Người làm nghề `phong-van-hau-truong` |
| Dòng nhạc (`am-nhac`) | Rap / Hip-hop `hip-hop-rap` · V-pop `v-pop` · Indie `indie-alternative` · R&B / Soul `rnb-soul` · Rock / Metal `rock-metal` · Điện tử `dien-tu-edm` · Dân gian đương đại `dan-gian-duong-dai` · Bolero & Trữ tình `bolero-tru-tinh` · K-pop & Châu Á `k-pop-chau-a` — chỉ cho feature mà DÒNG NHẠC là trọng tâm |
| Chuyên sâu (`nghien-cuu`) | Phân tích `phan-tich` · Lịch sử nhạc Việt `lich-su-am-nhac` · Dữ liệu & Xu hướng `du-lieu-xu-huong` · Kiến thức âm nhạc `kien-thuc-am-nhac` · Kinh doanh âm nhạc `kinh-doanh-am-nhac` (từ 10/12/2026, bàn D) · Góc nhìn `goc-nhin` (quan điểm ban biên tập, series `tnc-editorial`) |
| Văn hóa (`van-hoa`) | Thời trang & Phong cách `thoi-trang-phong-cach` · Nhạc phim & Truyền hình `nhac-phim-giai-tri` · Mạng xã hội & Trend `mang-xa-hoi-trend` |
| Cộng đồng (`cong-dong`) | Scene địa phương `scene-dia-phuong` · Sự kiện TNC `su-kien-tnc` |
| Hình ảnh (`hinh-anh`) | Phóng sự ảnh `phong-su-anh` · Video `video` |

- Trang tiểu mục **Dòng nhạc** tự gom thêm bài có tag trùng slug tiểu mục hoặc bí danh (`CATEGORY_TAG_ALIASES` trong build.py: hip-hop, rap-viet, v-pop, indie, k-pop…) → luôn gắn tag dòng nhạc chuẩn cho mỗi bài.
- Series đã GỘP vào chuyên mục (06/12/2026, xem CLAUDE.md §4): site chỉ hiện chuyên mục; series vẫn gán khi đăng để thống kê. Giữ riêng: TNC Premium, Inside The Culture.
- Menu đầu trang (Dashboard › Menu Builder, key `header_primary`) có 2 cấp; mục/tiểu mục chưa có bài tự ẩn trên site.
- Tạo tiểu mục mới chỉ khi chủ đề sẽ lặp lại; KHÔNG tạo mục gốc mới khi chưa hỏi người dùng. Thêm tiểu mục → thêm luôn mục tương ứng trong Menu Builder.

### Lịch (giờ VN) — từ 11/12/2026 chạy theo BÀN BIÊN TẬP, mỗi lượt một phiên mới
Chi tiết từng bàn: `docs/ops/desks/` (README = quy tắc chung: khởi động, tiết kiệm hạn mức, chống trùng `desk_claims`, hàng đợi Facebook `fb_queue`).

| Giờ | Lịch | job (runlog) |
|---|---|---|
| 06:35 | Bàn C — bản tin công nghiệp âm nhạc | `brief` |
| 07:40 · 14:40 | Bàn A — tin Việt Nam | `desk-a` |
| 08:20 · 16:20 | Bàn B — quốc tế & châu Á | `desk-b` |
| 09:30 · 17:30 | Tổng biên tập — Hero/Cover, xếp lịch Facebook | `tbt` |
| T2, T4, T6 10:00 | Bàn D — kiến thức kinh doanh âm nhạc | `desk-d` |
| 11:30 | Bàn C — bài sâu kinh doanh/công nghiệp | `desk-c` |
| T3, T5, T7 13:00 | Bàn E — phân tích dữ liệu & chuyên sâu | `desk-e` |
| 15:10 hằng ngày | Bàn R — phê bình (Reviews, 8 định dạng, chấm điểm) | `desk-r` |
| 10:40 T3, T5, T7 | Ban Classic Culture — cổ điển & hàn lâm (thử 29/12/2026–25/1/2027) | `desk-cc` |
| 19:50 · 20:50 | Bình luận link Facebook | `fb_link_comments` |
| 21:23 | Báo cáo ngày | `report` |
| Thứ Bảy 09:43 | 3 BXH tuần | `bxh-tuan` |
| Ngày 1, 10:17 | 3 BXH tháng | `bxh-thang` |
| Chủ nhật 10:37 | Rà soát chất lượng tuần | `review-tuan` |

## 3. Quy trình chuẩn mỗi lượt (bắt buộc theo thứ tự)

1. **Ngữ cảnh** — `git fetch origin main` + reset nhánh; đọc file này; truy vấn DB các bài gần nhất (tránh trùng).
2. **Tìm & xác minh** — xem §4. Ghi lại cho mỗi dữ kiện: nguồn (URL), bậc nguồn, loại khẳng định.
3. **Viết** ra file `.md` trong scratchpad (không viết thẳng trong SQL). **Link nội bộ** (từ 06/12): bài tin/phân tích/review/chuyên sâu cần ≥ 2 link tới bài TNC, trang nghệ sĩ hoặc trang BXH — `python3 scripts/newsdesk/suggest_links.py --file bai.md --tags <tag,…> [--category <tiểu mục>]` gợi ý sẵn cú pháp markdown; chỉ chèn link thật sự liên quan, đặt trong câu hoặc mục Góc nhìn TNC.
4. **Lint** — `python3 scripts/newsdesk/lint_article.py bai.md --type <loại> --title … --dek … --slug …`. ERROR → sửa đến khi hết. WARN → đọc từng cái, sửa nếu đúng.
5. **Ảnh** — `python3 scripts/newsdesk/commons_image.py "File:…" [--illustration --context "…"]`; chỉ dùng khi `ok: true`.
6. **SQL** — viết spec JSON rồi `python3 scripts/newsdesk/make_sql.py spec.json > pub.sql` (tự lint lại, kiểm slug, chặn `$tnc$`). Dán vào `execute_sql`; mỗi lần < 30KB.
7. **Build & kiểm trang** — `python3 scripts/newsdesk/verify_live.py --dispatch [--expect "chuỗi mới"] <slug> …` (chờ build, lặp tới khi 200, bắt markdown thô/JSON-LD lỗi/thiếu ảnh). Khi SỬA bài/ảnh đã có, BẮT BUỘC `--expect` một chuỗi chỉ có trong bản mới (Cloudflare có thể trả bản cũ vài phút sau build). Lỗi → sửa ngay rồi chạy lại.
8. **Nhật ký** — `python3 scripts/newsdesk/runlog.py --job … --status … --minutes <phút> --tier <A,B> --image <bậc ảnh> --published … --metric … --issue … --lesson …` | db.py -x (`--minutes` bắt buộc). Ghi cả lượt bị bỏ qua (`skipped`) và thất bại (`failed`).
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
- Ưu tiên tin Việt Nam (tôn chỉ §0): mỗi ngày ≥ 1 bài Việt Nam, đợt CHIỀU ưu tiên Việt Nam; tin quốc tế chỉ chọn khi có ý nghĩa với ngành/khán giả Việt.
- Mỗi ngày ≥ 1 bài Việt Nam. Không bịa trích dẫn/phỏng vấn. Không review khi chưa đủ thông tin về tác phẩm.

## 6. Chuẩn ảnh — LIÊN QUAN TRỰC TIẾP tới bài (quyết định của người dùng, 05/12/2026)

> **Độ phân giải (Chủ nhiệm 27/12/2026):** ảnh bìa phải nét, độ phân giải cao — ngang ≥ 1280 px, ưu tiên ≥ 1920; kiểm bằng `python3 scripts/newsdesk/image_quality.py --url <ảnh>` (bìa thường: nét ≥ 600; Hero/Cover: nét ≥ 1000 với `--strict-hero`). Khung video YouTube mờ/vỡ hạt → thử `maxres1/2/3.jpg` cùng video, ảnh poster/ảnh chính chủ, hoặc bậc tiếp theo trong thang dưới.

**Căn cứ**: điểm đ khoản 1 Điều 25 Luật SHTT (sửa đổi 2022) — trích dẫn hợp lý tác phẩm, không làm sai ý tác giả, để bình luận, giới thiệu, minh họa, **viết báo, dùng trong ấn phẩm định kỳ**; không phải xin phép, không trả tiền nhưng **phải ghi tên tác giả và nguồn gốc, xuất xứ**; + Điều 28 Nghị định 17/2023/NĐ-CP (điều kiện trích dẫn hợp lý). TNC là tạp chí nhỏ, mới → làm đúng các điều kiện dưới đây cho mọi ảnh.

**Điều kiện bắt buộc với mọi ảnh trích dẫn**
1. Ảnh minh họa/giới thiệu **đúng chủ thể của bài** (nghệ sĩ, bài hát, album, sự kiện được viết đến) — không dùng cho bài không liên quan, không dùng để quảng cáo/bán hàng.
2. Ảnh chỉ để minh họa — nội dung chính là bài viết của TNC.
3. **Ghi tên tác giả/chủ sở hữu + nguồn** trong `cover_credit` (công cụ tự sinh).
4. Không cắt ghép, chỉnh sửa làm sai lệch, không thêm chữ/logo đè lên ảnh, không ghép mặt, không dùng ảnh AI giả nghệ sĩ.
5. Chủ sở hữu yêu cầu gỡ → gỡ/thay ngay, ghi vào runlog.

**KHÔNG BAO GIỜ BỎ BÀI VÌ ẢNH (Chủ nhiệm, họp 17/12/2026).** Đi hết thang dưới đây; bậc 7 luôn có. Bỏ bài/bỏ lượt vì
ảnh là vi phạm kỷ luật (QA mã Q3). Ghi bậc ảnh đã dùng vào runlog `--image mv|chinh-chu|openverse|commons|minh-hoa|do-hoa`.
Bắt đầu tìm ảnh NGAY sau khi chọn chủ đề (song song với kiểm chứng), không để cuối lượt.

**Thang nguồn ảnh (hợp pháp theo Điều 25 Luật SHTT + Điều 28 NĐ 17/2023, hoặc giấy phép mở)**
1. **Khung hình MV/video chính thức** trên kênh YouTube chính thức của nghệ sĩ/hãng/chương trình/ban tổ chức/đài phát
   sóng chính thức của chương trình (ảnh maxres 1280×720): `python3 scripts/newsdesk/official_image.py --youtube <id> --expect-channel "<tên kênh>"`.
   Tin về bài hát/MV → đúng MV đó; tin nghệ sĩ → MV mới/nổi bật nhất; sự kiện/chương trình → trailer, teaser, họp báo, tập phát sóng
   trên kênh chính chủ (danh sách kênh đã xác minh: `data/sources/vn_youtube.json`); BXH → MV bài số 1; nếu MV đó đã làm bìa trong 14 ngày (bảng tuần trước cùng số 1) hoặc bảng khác cùng tuần đã dùng → MV bài số 2, rồi số 3 (QA Q5, 19/12/2026); vẫn vướng thì đi tiếp xuống bảng tới MV đầu tiên chưa làm bìa trong 14 ngày (kiểm bằng `cover_image_url` các bài 14 ngày). **BXH không dùng `allow_dup_cover`** (26/12/2026, phiếu 1226-R-7564).
2. **Ảnh truyền thông do chính chủ công bố**: website/fanpage chính thức của nghệ sĩ, hãng, ban tổ chức, nhà tài trợ, địa điểm;
   poster/key visual sự kiện; ảnh bìa album/single chính thức (khi viết về đúng tác phẩm); thông cáo báo chí do chính công ty phát
   (newsroom, PR Newswire/GlobeNewswire/Business Wire — bản của chính chủ); press kit:
   `official_image.py --url <ảnh> --source-page <trang đăng> --owner "<chủ thể>"`.
3. **Ảnh giấy phép mở qua Openverse** (gom Commons, Flickr CC… — KHÔNG gọi API Commons nên không dính 429):
   `python3 scripts/newsdesk/openverse_image.py "<tên chủ thể>"` → chỉ CC BY / CC BY-SA / CC0 / PDM; người viết PHẢI tự xác nhận
   ảnh đúng chủ thể (tên trùng ≠ đúng người).
4. **Wikimedia Commons trực tiếp**: `commons_image.py "File:…"` (tự thử lại khi 429, rồi chuyển bậc khác — không chờ lâu).
5. **Ảnh đúng chủ thể ở bối cảnh rộng hơn** (giấy phép mở hoặc chính chủ): địa điểm diễn ra sự kiện (sân vận động, nhà hát), logo/trụ sở
   chính thức của công ty/nền tảng/tổ chức được viết, nhạc cụ/thể loại nhạc truyền thống được viết — ghi "Ảnh: <bối cảnh>".
6. **Ảnh minh họa chung** (giấy phép mở: Openverse/Commons; ảnh tự do giấy phép Unsplash/Pexels ghi tác giả) — khi bài không có chủ thể
   cụ thể hoặc bậc 1–5 không có; ghi rõ "Ảnh minh họa".
7. **Thư viện ảnh bối cảnh TNC** (luôn có — ẢNH THẬT giấy phép mở, dựng sẵn, không gọi API nên không dính 429):
   `python3 scripts/newsdesk/library_image.py <chủ đề> [--context "<mô tả>"]` (`--list` xem chủ đề: concert, studio, vinyl, headphones,
   cai-luong, nhac-cu-dan-toc, business…) → in cover_image_url + cover_credit "Ảnh minh họa…". Bổ sung thư viện: lượt Bảo trì 21:53 mỗi tối `build_cover_library.py --auto 2` → ảnh vào hàng chờ, duyệt bằng `--sheet`/`--approve`/`--reject` rồi mới dùng (Chủ nhiệm duyệt 18/12/2026, ~0,3 đơn vị/tuần trong phần Thư ký tòa soạn).
   **CẤM thẻ chữ nền đen** (`cover_card.py` đã khóa — Chủ nhiệm 18/12/2026: "tao muốn có hình ảnh, không phải nền đen"). QA bắt lỗi Q4.
Không trùng ảnh bìa trong 14 ngày (công cụ tự kiểm 60 bài gần nhất) trừ bài tiếp nối cùng sự kiện.

**Không lấy**
- Ảnh của **báo/trang tin khác** (Tuổi Trẻ, VnExpress, Kenh14, Billboard, Rolling Stone…) — đó là sản phẩm báo chí của họ; lấy lại làm bìa ảnh hưởng khai thác bình thường, không phải trích dẫn hợp lý. `official_image.py` tự chặn.
- Kho ảnh thương mại (Getty, Shutterstock, Reuters/AP/AFP), ảnh có watermark, Pinterest.
- Ảnh từ tài khoản cá nhân không phải chính chủ, fancam, ảnh paparazzi/đời tư, ảnh người không liên quan.
- Video không chính thức (fancam, cover, reaction, lyrics video do fan làm) — `official_image.py` chặn theo tiêu đề; LUÔN dùng `--expect-channel` và nhìn tên kênh (vd "SOOBIN Official" ≠ "HYBE LABELS 수빈" của TXT).

**Ảnh nghệ sĩ cung cấp (yêu cầu chủ tạp chí 07/12/2026)**: khi nghệ sĩ/ê-kíp gửi tệp ảnh và đồng ý cho TNC dùng, bài về nghệ sĩ đó PHẢI chèn thêm ảnh giữa bài (bài chân dung/giới thiệu: 3–5 ảnh; tin phát hành: 2–3 ảnh), ngoài ảnh bìa. Cách làm: tải ảnh gốc, chọn ảnh khác nhau (cận mặt, toàn thân, concept), thu về rộng 1200px (JPEG ~80%), lưu `public/uploads/<nghe-si>/<ten>.jpg` (commit qua PR); ảnh bìa cắt khổ ngang 1920×1080 từ ảnh gốc (không méo, không chữ đè). Trong body: 1 ảnh đứng riêng `![Chú thích. Ảnh: <nhiếp ảnh gia>](/uploads/...)`; 2 ảnh trở lên viết liền nhau mỗi dòng 1 ảnh trong cùng đoạn → site tự xếp lưới 2 cột. Đặt ảnh sau các H2, không đặt 2 khối ảnh liền nhau. Chú thích luôn ghi tên nhiếp ảnh gia.

**Kỹ thuật**: ảnh ngang ≥ 960px, hoặc **ảnh dọc ≥ 1080px rộng** (từ 28/12/2026 trang bài hiện ảnh bìa theo tỉ lệ gốc, ảnh dọc cao trọn màn hình; thẻ trang chủ/Hero vẫn cắt 16:9 ở giữa nên chủ thể phải nằm giữa ảnh; Hero vẫn ưu tiên ảnh ngang); build tự lưu mọi ảnh bìa ngoài về `img/covers/` (trừ ảnh ban biên tập tải lên Supabase Storage). Không trùng ảnh 15 bài gần nhất trừ bài tiếp nối cùng sự kiện. Mẫu credit:
- `Ảnh: khung hình MV "<tên>" — kênh YouTube chính thức <kênh> (<link video>)`
- `Ảnh: <bối cảnh — ><tác giả/chủ thể>, nguồn: <chủ thể> (<trang nguồn>)`
- `Ảnh: <tác giả>, Wikimedia Commons, <giấy phép> (<link File:>)` · ảnh minh họa chung thêm tiền tố "Ảnh minh họa".

## 7. Trang chủ

- HERO = 3 bài `hero_priority`, ≤ 72 giờ, ≥ 1 bài Việt Nam nếu đủ tầm, không 2 bài cùng sự kiện. Bản tin ngành không lên Hero.
- COVER STORY = 1 bài `featured`, ưu tiên phân tích/feature dài, giữ tối đa 3–4 ngày.
- Mọi UPDATE trang chủ → dispatch build.

## 7b. Facebook Page — định dạng post (CHÍNH THỨC từ 13/12/2026, Chủ nhiệm duyệt; thử nghiệm 06/12 → 13/12)

> **Thẻ tin TNC (23/12/2026, Chủ nhiệm duyệt mẫu A):** post ảnh một bài dùng `scripts/social/news_card.js` (ảnh bìa đã mirror + logo `scripts/social/assets/tnc-logo.png` + chuyên mục + tiêu đề IN HOA, cụm tô đỏ + credit ảnh nhỏ trên thẻ). Tiêu đề lấy từ bài, chỉ rút gọn khi tràn — không giật tít, không viết kiểu né kiểm duyệt ("GI.À"). Không dùng ảnh báo khác. Album BXH vẫn dùng `chart_cards.js`.

> Từ 13/12/2026: **Phòng Marketing & Tăng trưởng** xếp lịch và viết chữ post (`docs/ops/desks/MKT-marketing.md`); Tổng biên tập duyệt/phủ quyết từng mục `fb_queue`.

- Mọi post bài lẻ dùng `fb_post.py --slug <slug> --message-file <f> --at <HH:MM> --format auto`: script tự đăng NGƯỢC định dạng post gần nhất (ảnh bìa ↔ link), để 2 dạng có số mẫu ngang nhau.
- Dạng ảnh (yêu cầu chủ tạp chí 06/12): chữ post **không có link, không có credit ảnh** (tạp chí đã ghi credit trên site). Kết message bằng "Đọc bài đầy đủ ở bình luận 👇". **Link bài nằm ở bình luận đầu tiên**: post hẹn giờ → ngay sau khi tạo post, ghi `{post_id, slug, at}` vào `chart_snapshots` source `fb_link_comments`, period_end = ngày đăng (append vào `rows.pending`); lịch "TNC FB link comments" (19:50 và 20:50) đọc danh sách, với post đã lên sóng chạy `fb_post.py --comment <post_id> --slug <slug>` rồi đánh dấu done.
- Dạng link: giữ như cũ (Facebook hiện thẻ link), kết "Đọc trên TNC 👇".
- Album BXH thứ Bảy giữ dạng album 3 ảnh, nhưng 3 link bảng xếp hạng cũng đưa vào **bình luận đầu tiên** (ghi `fb_link_comments` với `slug` = slug bài Nhạc Việt và `extra_links` = 3 trang bxh), chữ post kết "Xem đủ 3 bảng ở bình luận 👇".
- Lịch chính thức (Chủ nhiệm duyệt 17/12/2026, họp tòa soạn — phương án 8, 9): **19:15** và **20:15** là khung chính;
  **12:15 chỉ đăng tin nóng** (tin Việt Nam lớn/đang lên trong ngày) — không có thì bỏ trống; **bỏ khung 21:15**. Album BXH thứ Bảy 19:30.
  Tỷ lệ: **≥ 50% post dạng ảnh/album** (link bài ở bình luận đầu tiên); dạng link chỉ khi bài không có ảnh đẹp đúng chủ thể.
  Mỗi tuần 1 post "đọc lại" bài kiến thức/evergreen (bàn D, chuyên sâu) dạng ảnh.
- Đo: `fb_post.py --stats` có trường `format`; báo cáo tối vẫn so views/reach/clicks 2 dạng để theo dõi.

## 7c. Bài sống: Theo dõi Mai Vàng 2026 (`mai-vang-2026-theo-doi-binh-chon`)

- Đợt tin SÁNG mỗi thứ Hai (07/12, 14/12, 21/12, 28/12/2026, 04/01/2027) và lần chốt sau 07/01/2027: tìm bảng xếp hạng tuần mới nhất của vòng BẦU CHỌN do ban tổ chức (Báo Người Lao Động) công bố, kiểm chéo ≥ 2 nguồn.
- Cập nhật bằng UPDATE body (giữ slug): thêm khối **Cập nhật dd/mm/yyyy** mới lên ĐẦU mục "Bảng theo dõi theo tuần" (giữ các khối cũ bên dưới), kèm link nguồn; sửa câu "mỗi sáng thứ Hai…" nếu vòng bầu chọn đã đóng. Chưa có bảng mới → ghi rõ "ban tổ chức chưa công bố", không suy đoán.
- Lint lại body mới (`--type tin`), `verify_live --expect "<slug>::Cập nhật dd/mm"`. Không đăng Facebook cho mỗi lần cập nhật; chỉ post khi có biến động lớn (đổi ngôi đầu) hoặc kết quả chung cuộc.

## 8. Sự cố đã biết → cách xử lý

| Sự cố | Xử lý |
|---|---|
| QA Q8 báo đổi Hero/Cover "người đổi: unknown" (27/12/2026: phiên chính đổi Hero theo lệnh Chủ nhiệm nhưng không khai người đổi) | MỌI phiên (kể cả phiên chính) khi đổi `hero_priority`/`featured` phải chạy chung lệnh: `select set_config('tnc.actor','claude-newsroom',true); update articles …` và ghi `activity_log` kèm `approved`. |
| curl tải báo Việt ra trang rỗng hoặc 404 (Tiền Phong, Tin tức, Znews, VietnamPlus, VnExpress) | `curl -sL --compressed -A "TNC-newsroom" <url>`; chỉ coi là link chết khi vẫn lỗi sau cách này (27/12/2026). |
| Post Facebook tự động chỉ chủ Page thấy (reach 1, người ngoài "không xem được") | App Meta "The New Culture" (id 1601497768672929) phải ở trạng thái đã Xuất bản/Live (10/12/2026 đã xuất bản; Privacy URL = /chinh-sach-bao-mat). Kiểm hiển thị công khai: tải `https://www.facebook.com/plugins/post.php?href=<permalink>` không đăng nhập — phải thấy chữ của post |
| Prompt lịch cũ còn ghi link `thenewculture.pages.dev` (từ 12/12/2026 tên miền chính là thenewculture.net) | Luôn viết link `https://thenewculture.net/...` (bài FB, bình luận link, ảnh BXH); link pages.dev cũ vẫn chạy nhờ chuyển 301 |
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
| Ảnh dọc/nhỏ lọt làm bìa | luôn qua `official_image.py` / `commons_image.py` |
| Ảnh từ YouTube Shorts (khung dọc kéo giãn) | `official_image.py` chặn; chọn video ngang hoặc Commons |
| Canonical/sitemap trỏ URL `.html` bị 308 (tín hiệu mâu thuẫn với Google) | đã sửa Rev 26: build bỏ đuôi .html ở mọi URL tuyệt đối; link tương đối giữ nguyên |
| `curl` trang `.html` trả 308 (Pages bỏ đuôi .html) | dùng `curl -L` hoặc `verify_live.py` |
| `verify_live --expect` báo lỗi giả ở trang khác | gắn chuỗi theo trang: `--expect "<slug>::chuỗi"` |
| Kết quả tìm YouTube trùng tên nghệ sĩ khác (SOOBIN vs Soobin TXT) | `--expect-channel` + đọc tên kênh |
| Bộ lọc CSS `[class*=sticky]` ẩn cả `<body>` khi chụp màn hình | chỉ ẩn `.promo-banner` |

- **Đếm trần lệch giữa các bàn** (20/12/2026): bàn tự viết SQL đếm (có/không tính Reviews, giờ khác nhau) → dùng `cap.py`; thấy runlog ghi n khác cap.py → Thư ký tòa soạn sửa hướng dẫn bàn đó.
- **Bài SỬA không lên web** (22/12/2026): webhook `on-article-published` chỉ build khi bài mới đăng/gỡ; sửa bài đã đăng phải chờ cron 15 phút, mà GitHub thực tế chỉ chạy cron vài lần/ngày → bàn E sửa 3 bài 12:56 kẹt tới 14:17. Đã sửa (edge function bản 6): bài đang live đổi title/dek/body/ảnh bìa/chuyên mục/featured/hero_priority… là tự build. Bàn chỉ cần sửa DB rồi chờ `verify_live.py` (≈ 2–3 phút). Đổi `hero_slots` (GIF hero) vẫn theo cron — cần gấp thì báo `raise_issue.py`.

## 9. Chỉ số chất lượng (rà soát tuần chấm)

> **QA kỷ luật (từ 17/12/2026 — Ban Chuẩn mực kiêm QA)**: rà soát tuần ĐỌC `docs/ops/desks/QA-chuan-muc.md` và làm thêm phần "Rà soát tuần" trong đó:
> bảng vi phạm tuần theo ban × mã (`qa_violations` 7 ngày), kiểm chéo 15 dữ kiện ƯU TIÊN TÍT VÀ SAPO, biện pháp cho ban vi phạm nhiều nhất.
> Runlog `review-tuan` bắt buộc `--minutes`.

> **Ngân sách token** (Chủ nhiệm duyệt 15/12/2026): `docs/ops/BUDGET.md` — báo cáo tuần có mục Ngân sách (`python3 scripts/report/budget.py --status`).
> **KPI toàn tạp chí** (Chủ nhiệm duyệt 13/12/2026): `docs/ops/KPI.md` — rà soát tuần chạy `python3 scripts/report/kpi.py --sql | python3 scripts/newsdesk/db.py -x` và đưa bảng KPI (giá trị, mục tiêu, ▲▼) vào báo cáo tuần.
> Từ 13/12/2026 chấm thêm (Trưởng ban Chuẩn mực & Kiểm chứng): sổ đính chính `corrections_log` 7 ngày (số đính chính, major, đính chính chậm > 24 giờ = 0), phiếu giao việc `desk_assignments` (tỷ lệ prio 1–2 được làm ≥ 70%), tít lỗi = 0. Sơ đồ tòa soạn: `docs/ops/MASTHEAD.md`.

| Chỉ số | Mục tiêu |
|---|---|
| Bài lint ERROR sau khi đăng | 0 |
| Cụm văn phong cấm | 0 |
| Bài có ảnh bìa hợp lệ, LIÊN QUAN TRỰC TIẾP (không phải ảnh minh họa chung) | ≥ 90% |
| Bài đạt khung độ dài | ≥ 90% |
| Link nguồn ngoài / bài (trừ BXH) | ≥ 4 |
| Bài có ≥ 1 link nội bộ (lint bắt ≥ 2 với bài mới từ 06/12) | ≥ 80% |
| Trang lỗi (≠ 200, markdown thô) | 0 |
| Lượt chạy `failed` | 0; `partial` có lý do |
| Bài Việt Nam / ngày | ≥ 1 |
| Đính chính sau đăng | ghi lại 100% |

## 10. Bài học (rà soát tuần cập nhật — mới nhất ở trên)

- **27/12/2026** Tải báo Việt bằng curl: luôn `curl -sL --compressed` (Tiền Phong, Tin tức, Znews, VietnamPlus trả gzip/br — 4 lượt tuần này ghi lại cùng lỗi). VnExpress trả 404 với User-Agent mặc định của curl: thêm `-A "TNC-newsroom"` (tên client chung, không giả trình duyệt) trước khi kết luận link chết.
- **27/12/2026** Ảnh bìa thư viện chung 6/59 bài (cover_ok 90% — sát mục tiêu, tuần trước 94%); 5/6 là bài kinh doanh/pháp lý (`kinh-doanh-am-nhac`, `cong-nghiep-am-nhac`). Trước khi xuống bậc `library_image.py`, thử ảnh chính chủ của sự kiện/cơ quan/nghệ sĩ được nêu trong bài (hội thảo, buổi công bố, trang cơ quan dùng giấy phép mở).
- **27/12/2026** Bìa BXH tuần: số 1 giữ ngôi nhiều tuần làm MV số 2–4 đều đã dùng → đi tiếp xuống bảng tới MV chưa dùng 14 ngày; BXH không dùng `allow_dup_cover` (§6, phiếu QA 1226-R-7564).
- **27/12/2026** Facebook 20–26/12: ảnh 14 post, 19,1 lượt xem/post, 14 lượt bấm; link 4 post, 7,8 lượt xem/post, 0 bấm — tuần thứ ba liên tiếp ảnh hơn link, giữ tỉ lệ ảnh cao.
- **27/12/2026** Kiểm định 15+ khẳng định (Hò Dô 2026, đề cử Làn Sóng Xanh, số liệu concert của Bộ VHTTDL, phép tính tương tác YouTube): 0 sai.
- **20/12/2026** Trần 45 bài/tuần: chỉ đếm bằng `scripts/newsdesk/cap.py` — tuần 13–19/12 các bàn tự viết câu đếm, ra 45 đến 54, có lượt bỏ sai.
- **20/12/2026** Tít ≤ 110 ký tự: 6 bài tuần này vượt (bản tin, tin số liệu Spotify). Viết tít 1 ý chính, đưa vế phụ xuống sapo.
- **20/12/2026** Lượt bỏ/thiếu bài vì ảnh hoặc nguồn = 16 (KPI ≤ 4): ảnh không còn là lý do bỏ (thang §6 tới `library_image.py`); thiếu nguồn B thứ hai → tìm nguồn chính chủ (Ticketbox/Vticket JSON-LD, kênh YouTube chính thức) trước khi bỏ.
- **20/12/2026** Scene underground/indie: kiểm hiện trạng ban/crew trước khi viết (vd Ngọt ngừng 2024); kênh YouTube "nhào nặn"/AI và kênh tổng hợp không tính là nghệ sĩ (`desks/SCENE-underground-indie.md`).
- **20/12/2026** Post Facebook dạng link 15 bài: 0 lượt bấm, 1 tương tác; dạng ảnh 11 bài: 14 tương tác, 6 lượt bấm — giữ ≥ 50% ảnh, ưu tiên ảnh cho bài muốn kéo truy cập.

- 2026-12-13 — Thiếu ảnh hợp lệ là lý do bỏ bài Việt Nam lặp lại nhiều nhất tuần (ví giặm Nghệ Tĩnh 3 lượt, Ivors, Giọng hát trẻ toàn quốc). Thứ tự tìm ảnh cho tin Việt Nam: kênh YouTube chính thức của chương trình/ban tổ chức/đài sản xuất (VTV, HTV…, video ngang) → fanpage/website ban tổ chức (`official_image.py --url`) → Commons; Commons trả 429 thì bỏ Commons ngay, không thử lại cả lượt.
- 2026-12-13 — Facebook tuần 6–12/12: post dạng ảnh 22,4 lượt xem/post, 23 tương tác (10 post) so với dạng link 12,9 lượt xem/post, 1 tương tác (14 post). Chữ post viết như câu chuyện (bối cảnh + con số) kéo xem tốt hơn tin thuần.
- 2026-12-13 — Kiểm định 15 khẳng định (Spotify cắt 400 việc làm, top 10 tour K-pop Billboard, "APT." 2,8 tỷ): 0 sai. Bài tự tính (tỷ lệ 51%, 786 ngày) đều khớp khi tính lại — giữ cách ghi "theo phép tính của TNC" kèm dữ liệu gốc.
- 2026-12-13 — Trang kworb nghệ sĩ không cập nhật > 14 ngày (Machiot, MAYDAYs) làm S = 0 dù bài vẫn có người nghe; ghi rõ trong mục "Cách tính" khi nghệ sĩ có bài trong top bị ảnh hưởng.

- 2026-12-06 — Kiểm định ngẫu nhiên: "Choosin' Texas 29 tuần số 1 trong kỳ theo dõi Year-End" sai mốc (29 tuần là tính đến bảng 28/11; kỳ Year-End kết thúc 17/10). Với bảng tổng kết năm, luôn tách *kỳ theo dõi* và *số tuần tính đến hiện tại*.
- 2026-12-06 — Kiểm định: thứ hạng Spotify Wrapped năm trước (2025) được viết như sự thật nhưng không có nguồn. Thứ hạng/so sánh với năm trước phải có link riêng; không suy từ tiêu đề báo.
- 2026-12-06 — `verify_live --expect` áp cho MỌI trang → báo lỗi giả. Dùng `--expect "index.html::chuỗi"` / `--expect "<slug>::chuỗi"` để gắn chuỗi vào đúng trang.
- 2026-12-06 — Đọc trạng thái hero/featured luôn lọc `deleted_at is null` (bản xoá mềm cùng slug từng gây hiểu nhầm).

- 2026-12-05 — Kênh chính thức chỉ có Shorts dọc (VTV) → ảnh maxres là khung dọc kéo giãn có chữ đè; `official_image.py` nay chặn video ≤ 3 phút không phải MV/#shorts. Khi đó dùng ảnh Commons đúng địa điểm/sự kiện, ghi rõ năm chụp.
- 2026-12-05 — Phát hiện bài vừa Hero vừa Cover (Mai Vàng) → mỗi lượt UPDATE trang chủ phải kiểm featured ∉ hero.

- 2026-12-05 — Người dùng: ảnh minh họa chung (phố đi bộ, sân khấu chung) làm bài kém hấp dẫn → chuyển sang ảnh liên quan trực tiếp theo Điều 25 Luật SHTT + Điều 28 NĐ 17/2023; đã thay 15 bìa bằng khung hình MV chính thức.

- 2026-12-05 — Sửa ảnh bìa xong, build success, trang 200 nhưng vẫn là bản cũ → kiểm tra "đã lên" phải dựa trên nội dung mới (`--expect`), không chỉ mã HTTP.

- 2026-12-05 — Ảnh bìa bài nhạc mới 4/12 là ảnh dọc 500px: đã thêm `commons_image.py` chặn ảnh dọc/nhỏ/trùng.
- 2026-12-05 — Tuổi Trẻ đọc được bằng curl → dùng để đối chiếu danh sách đề cử; ghi chú cũ "nhóm hát 7 ứng viên" sai (thực tế 3) → luôn đối chiếu danh sách với bài gốc trước khi đăng.
- 2026-12-05 — Khẳng định "X xuất hiện ở nhiều hạng mục nhất" sai lúc nháp (Hoàng Dũng 4 > Phương Mỹ Chi 3) → mọi so sánh "nhiều nhất/duy nhất" phải đếm bằng script.
- 2026-12-04 — Bảng kworb tuần chưa cập nhật tối thứ Sáu → dời BXH tuần sang sáng thứ Bảy + chặn chạy trùng.
