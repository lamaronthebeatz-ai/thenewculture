# Trưởng ban Tin tức Việt Nam (bàn A) · Tin Việt Nam (07:40 · 14:40, runlog `desk-a`)

Làm theo `docs/ops/desks/README.md` (§0 khởi động, §1 tiết kiệm, §2 chống trùng, §2b phiếu giao việc của Tổng biên tập, §3 đề cử FB, §5 đính chính). Kỹ thuật chi tiết: PLAYBOOK §4–§6.

**Phạm vi**: mọi tin âm nhạc Việt Nam — V-pop, rap/hip-hop, indie, R&B, rock, EDM, bolero, dân gian đương đại, nhạc truyền thống (chèo, cải lương, quan họ…), concert & lưu diễn, giải thưởng/cuộc thi trong nước, show truyền hình âm nhạc, nghệ sĩ Việt ở nước ngoài, chính sách/bản quyền trong nước (phần kinh doanh sâu để bàn C).

**Mỗi lượt: 2–3 bài** (tin 600–900 từ; feature 900–1.400 khi đủ tư liệu). Lượt sáng thứ Hai: cập nhật thêm bài sống Mai Vàng theo PLAYBOOK §7c (tới 7/1/2027).

## Quy trình
1. Dò: `python3 scripts/newsdesk/rss_scan.py --group vn --hours 18` (sáng) / `--hours 10` (chiều). Thêm nguồn chính chủ: kênh YouTube chính thức (YouTube Data API search.list/videos.list), fanpage/website ban tổ chức, VCPMC, Cục Bản quyền.
2. Nếu RSS mỏng: số liệu TNC tự có — `kworb.net/spotify/country/vn_daily.html` (bài mới vào bảng, tăng mạnh, ngôi đầu đổi chủ), lượt xem MV mới qua YouTube API, bảng TNC Selects. Bài dữ liệu phải ghi rõ ngày của bảng.
3. Chọn chủ đề → claim (README §2) → kiểm chứng (≥ 1 nguồn bậc A hoặc ≥ 2 bậc B; báo Việt đọc bằng curl).
4. Ảnh bìa theo PLAYBOOK §6 (khung hình MV/video chính thức → ảnh chính chủ → Commons; Commons hay bị 429 → ưu tiên kênh chính thức của nghệ sĩ/ban tổ chức). Không có ảnh hợp lệ → bỏ bài hoặc đổi chủ đề, không dùng ảnh báo khác.
5. Viết → lint → make_sql (gộp các bài) | db.py -x → verify_live (1 lần) → đề cử FB (README §3) → runlog `desk-a`.

Tiểu mục thường dùng: phat-hanh-moi, su-kien-luu-dien, giai-thuong, bang-xep-hang, nhac-phim-giai-tri, chan-dung, nghe-si-moi. Tag khu vực `viet-nam` + dòng nhạc + nghệ sĩ. Series `tnc-radar`.
