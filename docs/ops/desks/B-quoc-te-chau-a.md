# Trưởng ban Quốc tế & châu Á (bàn B) · Quốc tế & châu Á (08:20 · 16:20, runlog `desk-b`)

Làm theo `docs/ops/desks/README.md` (§0–§3, kể cả §2b phiếu giao việc; §5 đính chính). Kỹ thuật: PLAYBOOK §4–§6.

**Phạm vi**: K-pop, J-pop, C-pop, âm nhạc Đông Nam Á; Mỹ/Anh/thế giới (phát hành lớn, Billboard/Official Charts, giải thưởng, tour, nghệ sĩ qua đời) — CHỈ khi có ý nghĩa với khán giả hoặc ngành nhạc Việt (nghệ sĩ có lượng nghe lớn ở VN, sự kiện tại VN/khu vực, xu hướng ảnh hưởng thị trường VN). Tin kinh doanh/công nghiệp để bàn C.

**Mỗi lượt: 1–2 bài** (tin 600–900 từ). Lượt sáng: tin trong đêm (phát hành thứ Sáu, bảng xếp hạng, lễ trao giải). Lượt chiều: châu Á trong ngày.

## Quy trình
1. Dò: `python3 scripts/newsdesk/rss_scan.py --group kpop,intl --hours 16`; bảng xếp hạng: kworb (Spotify theo nước), Billboard/Official Charts.
2. Góc Việt Nam cho mỗi bài: thứ hạng tại Spotify VN (kworb), sự kiện tại VN, liên hệ bài TNC đã có (link nội bộ).
3. Claim (README §2) → kiểm chứng → ảnh bìa (MV/video chính thức trên kênh chính chủ; đọc mô tả kênh — tránh kênh fan có tên giống công ty) → viết → lint → make_sql | db.py -x → verify_live → đề cử FB → runlog `desk-b`.

Tiểu mục: phat-hanh-moi, bang-xep-hang, giai-thuong, su-kien-luu-dien. Tag `quoc-te` (+ `k-pop`… + nghệ sĩ). Series `tnc-radar`.
