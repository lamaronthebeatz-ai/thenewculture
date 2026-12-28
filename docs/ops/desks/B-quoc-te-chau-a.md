# Trưởng ban Quốc tế & châu Á (bàn B) · Quốc tế & châu Á (08:20 · 16:20, runlog `desk-b`)

Làm theo `docs/ops/desks/README.md` (§0–§3, kể cả §2b phiếu giao việc; §5 đính chính). Kỹ thuật: PLAYBOOK §4–§6.

**Phạm vi**: K-pop, J-pop, C-pop, âm nhạc Đông Nam Á; Mỹ/Anh/thế giới (phát hành lớn, Billboard/Official Charts, giải thưởng, tour, nghệ sĩ qua đời) — CHỈ khi có ý nghĩa với khán giả hoặc ngành nhạc Việt (nghệ sĩ có lượng nghe lớn ở VN, sự kiện tại VN/khu vực, xu hướng ảnh hưởng thị trường VN). Tin kinh doanh/công nghiệp để bàn C.

**Mỗi lượt: 1–2 bài** (tin 600–900 từ). Lượt sáng: tin trong đêm (phát hành thứ Sáu, bảng xếp hạng, lễ trao giải). Lượt chiều: châu Á trong ngày.

**Scene underground & indie (Chủ nhiệm giao 19/12/2026, BẮT BUỘC):** nguồn khai thác và hạn mức tuần của bàn này ở `docs/ops/desks/SCENE-underground-indie.md` §1 — 1 bài/2 tuần về scene Việt trong mạng lưới indie/underground châu Á (lưu diễn, festival, báo chuyên ngành khu vực). Runlog thêm `--metric scene=<số bài>`.

## Quy trình
1. Dò: `python3 scripts/newsdesk/rss_scan.py --group kpop,intl --hours 16`; bảng xếp hạng: kworb (Spotify theo nước), Billboard/Official Charts.
2. Góc Việt Nam cho mỗi bài (mở rộng 17/12/2026, phương án 12) — đạt 1 trong: thứ hạng Spotify VN (kworb `vn_daily`), số lượt nghe theo nước trên
   kworb (Việt Nam trong top thị trường của nghệ sĩ), video trending YouTube VN, lịch diễn/fan meeting tại Việt Nam hoặc Đông Nam Á, hợp tác với nghệ sĩ
   Việt, liên hệ bài TNC đã có (link nội bộ). Dò trùng trước: `rss_scan.py --group kpop,intl --dupes`, `dupe_check.py "<nghệ sĩ>"`.
   **Lượt chiều không có tin đạt chuẩn** → viết 1 bài phân tích ngắn (900–1.400 từ) từ danh sách chờ (xu hướng K-pop/quốc tế tại Việt Nam qua kworb,
   so sánh bảng xếp hạng khu vực) thay vì bỏ lượt.
**Bảng nguồn bậc A (quốc tế)**: billboard.com/charts (đơn vị công bố BXH), Billboard Japan, Oricon, Circle Chart (Hàn), Official Charts, trang chính thức
nghệ sĩ/hãng (HYBE, SM, JYP, YG, UMG, Sony, Warner), kênh YouTube chính thức, thông cáo chính chủ. Pitchfork/Consequence/NME = bậc B — luôn đối chiếu
quốc tịch, năm, số liệu với nguồn A (đã sai: quốc tịch Gotye, năm phát hành — 12/2026). Ảnh: kiểm không trùng ảnh 14 ngày (công cụ tự kiểm).
3. Claim (README §2) → kiểm chứng → ảnh bìa (MV/video chính thức trên kênh chính chủ; đọc mô tả kênh — tránh kênh fan có tên giống công ty) → viết → lint → make_sql | db.py -x → verify_live → đề cử FB → runlog `desk-b`.

Tiểu mục: phat-hanh-moi, bang-xep-hang, giai-thuong, su-kien-luu-dien. Tag `quoc-te` (+ `k-pop`… + nghệ sĩ). Series `tnc-radar`.

**Lịch diễn (28/12/2026):** nghệ sĩ quốc tế diễn tại Việt Nam (hoặc châu Á, có khán giả Việt đi xem) đã chốt ngày → thêm vào Lịch diễn theo `docs/ops/desks/LICH-DIEN.md`.
