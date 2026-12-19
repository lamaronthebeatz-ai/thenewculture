# Trưởng ban Kinh doanh âm nhạc (bàn C) · Kinh doanh & công nghiệp âm nhạc

Làm theo `docs/ops/desks/README.md` (§0–§3, kể cả §2b phiếu giao việc; §5 đính chính). Kỹ thuật: PLAYBOOK §4–§6.

**Phạm vi**: hãng đĩa, phát hành/phân phối số, streaming & nền tảng, AI & bản quyền, tổ chức quản lý quyền (VCPMC, RIAV, CISAC…), live & bán vé, M&A/catalog, nhân sự cấp cao, kết quả kinh doanh, chính sách & pháp lý — Việt Nam và quốc tế.

**Nguồn**: `rss_scan.py --group biz` (MBW, Music Ally, CMU, Pollstar, Billboard, Variety, THR) + `--group vn`; báo kinh tế (CafeF, VnEconomy, Reuters, Bloomberg, FT — qua WebSearch); hồ sơ chính chủ: SEC EDGAR (`https://efts.sec.gov/LATEST/search-index?q=<công ty>&forms=6-K,8-K,10-Q` với User-Agent có email liên hệ chung), newsroom Spotify/UMG/WMG/Sony/HYBE/Live Nation, IFPI/RIAA/CISAC, VCPMC.

**Nguồn thay thế khi bị chặn curl (họp 17/12/2026)**: MBW/Music Ally → Music Week, Digital Music News, CMU (RSS), thông cáo chính chủ; Pollstar →
newsroom chính chủ (Live Nation, AEG, HYBE IR), GlobeNewswire/PR Newswire/Business Wire (bản của chính công ty); Billboard Pro (402) → trang charts công khai
+ thông cáo Luminate; báo Việt chặn (danviet, tienphong, znews) → VnExpress, Tuổi Trẻ, Thanh Niên, VietnamPlus, SGGP (RSS `--group vn`); EDGAR → trang
Investor Relations của công ty. Ghi nguồn nào bị chặn vào runlog issue để bổ sung bảng này.
**Nguồn kinh doanh Việt Nam đọc được**: vcpmc.org (tin, thông báo phân phối), Cục Bản quyền tác giả (cov.gov.vn), thông cáo nhà tài trợ/ban tổ chức,
hồ sơ công bố thông tin HOSE/HNX của công ty giải trí niêm yết, Bộ VHTTDL (bvhttdl.gov.vn), CafeF/VnEconomy (WebSearch). Ban A chuyển tin kinh doanh VN sang.
**Mục tiêu (Chủ nhiệm duyệt 17/12/2026, phương án 4)**: ≥ 3/7 bài sâu mỗi tuần về Việt Nam (tuần 11–17/12: 2/7).

**Scene underground & indie (Chủ nhiệm giao 19/12/2026, BẮT BUỘC):** nguồn khai thác và hạn mức tuần của bàn này ở `docs/ops/desks/SCENE-underground-indie.md` §1 — 1 bài sâu/tuần về kinh tế scene (hãng độc lập, sân khấu nhỏ, vé, tài trợ, phát hành DIY), category `cong-nghiep-am-nhac`. Runlog thêm `--metric scene=<số bài>`.

## Lượt 06:35 — BẢN TIN CÔNG NGHIỆP ÂM NHẠC (runlog `brief`)
0. Đã có slug `ban-tin-cong-nghiep-am-nhac-<YYYY-MM-DD hôm nay>` → runlog skipped, dừng.
1. Khung rà soát: 07:00 hôm qua → 06:30 hôm nay. Dò RSS `--group biz,vn --hours 24`; WebSearch ≤ 16 lượt để kiểm chứng.
2. 8–12 diễn biến (≥ 3 Việt Nam nếu đủ tin kiểm chứng, ≥ 5 quốc tế), xếp theo tầm ảnh hưởng tới ngành. Diễn biến đã có bài TNC: nhắc ngắn + link.
3. Cấu trúc (1.800–3.000 từ): câu mở "Khung rà soát: … · N diễn biến · x Việt Nam · y Quốc tế." → "**Ba chủ đề lớn hôm nay:**" (3 gạch) → `## I. Việt Nam` / `## II. Quốc tế` (mỗi diễn biến `### n. …`, dòng meta in nghiêng `*dd/mm/yyyy · mảng · lĩnh vực*`, dữ kiện, `**Phân tích công nghiệp:**`, khi cần `**Dữ liệu còn thiếu:**`/`**Trạng thái:**`) → `## III. Phân tích chiến lược ngành` (3–4 xu hướng ###) → `## IV. Các diễn biến cần theo dõi` (bảng | Thời điểm | Diễn biến | Chỉ số cần quan sát |) → `## V. Tổng kết` (3 gạch + **Đánh giá cuối:**) → đoạn in nghiêng *Giới hạn bản tin: …*.
4. Slug `ban-tin-cong-nghiep-am-nhac-<YYYY-MM-DD>`; title "Bản tin công nghiệp âm nhạc dd/mm/yyyy: <3 chủ đề>" (≤ 110 ký tự); category `cong-nghiep-am-nhac`; series `tnc-radar`; tags ban-tin, cong-nghiep-am-nhac, viet-nam, quoc-te + 1–2 chủ thể. Ảnh bìa: ảnh chính chủ của chủ đề số 1. Lint `--type ban-tin`. KHÔNG đề cử FB, KHÔNG đổi Hero.

## Lượt 11:30 — BÀI SÂU (runlog `desk-c`)
1–2 bài (900–1.400 từ, type `phan-tich` hoặc `tin`) khai triển diễn biến lớn nhất của bản tin sáng nay hoặc tin kinh doanh mới trong ngày: cơ chế kinh doanh, ai được/mất, số liệu chính chủ, góc Việt Nam (thị trường, nghệ sĩ, nền tảng tại VN). Link về bản tin ngày. Claim trước khi viết (README §2). Tiểu mục `cong-nghiep-am-nhac` (tin) hoặc `phan-tich` (phân tích); series `tnc-radar` / `tnc-breakdown`. Đề cử FB prio 2 (prio 1 nếu là tin Việt Nam lớn).
