# Trưởng ban Tin tức Việt Nam (bàn A) · Tin Việt Nam (07:40 · 14:40, runlog `desk-a`)

Làm theo `docs/ops/desks/README.md` (§0 khởi động, §1 tiết kiệm, §2 chống trùng, §2b phiếu giao việc của Tổng biên tập, §3 đề cử FB, §5 đính chính). Kỹ thuật chi tiết: PLAYBOOK §4–§6.

**Phạm vi**: mọi tin âm nhạc Việt Nam — V-pop, rap/hip-hop, indie, R&B, rock, EDM, bolero, dân gian đương đại, nhạc truyền thống (chèo, cải lương, quan họ…), concert & lưu diễn, giải thưởng/cuộc thi trong nước, show truyền hình âm nhạc, nghệ sĩ Việt ở nước ngoài, chính sách/bản quyền trong nước (phần kinh doanh sâu để bàn C).

**Mỗi lượt: 2–3 bài** (tin 600–900 từ; feature 900–1.400 khi đủ tư liệu). Lượt sáng thứ Hai: cập nhật thêm bài sống Mai Vàng theo PLAYBOOK §7c (tới 7/1/2027).

**Lịch diễn (Chủ nhiệm duyệt 28/12/2026, BẮT BUỘC):** tin concert/lễ hội/lễ trao giải đã chốt ngày → thêm buổi diễn vào Lịch diễn; lượt 07:40 thứ Hai rà toàn bộ lịch 14 ngày tới + thêm buổi 4 tuần tới. Quy trình: `docs/ops/desks/LICH-DIEN.md`.

**Scene underground & indie (Chủ nhiệm giao 19/12/2026, BẮT BUỘC):** nguồn khai thác và hạn mức tuần của bàn này ở `docs/ops/desks/SCENE-underground-indie.md` §1 — ≥ 2 bài/tuần (1 tin phát hành/sự kiện scene + 1 bài Nghệ sĩ mới `nghe-si-moi`); dò thêm nguồn §5–§7 mỗi lượt sáng. Runlog thêm `--metric scene=<số bài>`.

## Quy trình
1. Dò: `python3 scripts/newsdesk/rss_scan.py --group vn,vnyt --hours 18 --dupes` (sáng) / `--hours 10` (chiều). `vnyt` = kênh YouTube CHÍNH CHỦ
   Việt Nam (`data/sources/vn_youtube.json` — Vie Channel, YeaH1, Làn Sóng Xanh, SpaceSpeakers, 1989s, nghệ sĩ lớn…; gặp kênh chính chủ mới đáng theo dõi
   → kiểm bằng YouTube API channels.list rồi thêm vào file qua runlog lesson). Thêm: fanpage/website ban tổ chức, VCPMC, Cục Bản quyền.
   Tin kinh doanh/bản quyền Việt Nam → chuyển ban C (ghi `desk_claims` với desk "C" và note "chuyển C") thay vì bỏ qua.
2. Nếu RSS mỏng: số liệu TNC tự có — `kworb.net/spotify/country/vn_daily.html` (bài mới vào bảng, tăng mạnh, ngôi đầu đổi chủ), lượt xem MV mới qua YouTube API, bảng TNC Selects. Bài dữ liệu phải ghi rõ ngày của bảng.
3. Chọn chủ đề → `dupe_check.py` → **tìm ảnh NGAY (bước 4) song song** → claim (README §2) → kiểm chứng (≥ 1 nguồn bậc A hoặc ≥ 2 bậc B; báo Việt đọc bằng curl).
4. Ảnh bìa theo thang PLAYBOOK §6 (MV/video chính chủ → ảnh chính chủ/poster → Openverse → Commons → bối cảnh → minh họa → **thư viện ảnh bối cảnh
   `library_image.py`**; CẤM thẻ chữ nền đen). **Không bao giờ bỏ bài vì ảnh** (Chủ nhiệm 17/12/2026); không dùng ảnh báo khác.
5. Ưu tiên đăng 1–2 tin Việt Nam **trước 18:00** mỗi ngày (cho khung Facebook 19:15). Viết → lint → make_sql (gộp các bài) | db.py -x → verify_live (1 lần) → đề cử FB (README §3) → runlog `desk-a`.

Tiểu mục thường dùng: phat-hanh-moi, su-kien-luu-dien, giai-thuong, bang-xep-hang, nhac-phim-giai-tri, chan-dung, nghe-si-moi. Tag khu vực `viet-nam` + dòng nhạc + nghệ sĩ. Series `tnc-radar`.
