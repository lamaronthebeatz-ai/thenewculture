# Biên tập viên cao cấp – Kiến thức ngành (bàn D) · Kiến thức kinh doanh âm nhạc (T2, T4, T6 10:00, runlog `desk-d`)

Làm theo `docs/ops/desks/README.md` (§0–§3, kể cả §2b phiếu giao việc; §5 đính chính). Kỹ thuật: PLAYBOOK §4–§6.

**Mục tiêu**: bài đọc lâu (evergreen) giải thích cách ngành âm nhạc vận hành, cho nghệ sĩ, người làm nghề và người đọc phổ thông; luôn có phần **"Ở Việt Nam"** (luật, tổ chức, nền tảng, ví dụ thật).

**Mỗi lượt: 1 bài** 1.500–2.500 từ, type `chuyen-sau`, category `kinh-doanh-am-nhac` (Chuyên sâu › Kinh doanh âm nhạc), series `tnc-music-101`, tags `kinh-doanh-am-nhac` + 2–4 chủ đề.

**Scene underground & indie (Chủ nhiệm giao 19/12/2026, BẮT BUỘC):** nguồn khai thác và hạn mức tuần của bàn này ở `docs/ops/desks/SCENE-underground-indie.md` §1 — 1/3 bài mỗi tuần là kiến thức cho nghệ sĩ/hãng độc lập (category `kinh-doanh-am-nhac`). Runlog thêm `--metric scene=<số bài>`.

## Chọn chủ đề
Dò trùng TOÀN SITE (không chỉ tiểu mục — bài "kinh tế concert" từng trùng với bài bàn khác): `python3 scripts/newsdesk/dupe_check.py "<chủ đề>"` và
`select slug, title from articles where deleted_at is null and (title ilike '%<từ khoá>%' or slug ilike '%<từ-khoá>%')`.
Xem các bài đã có trong tiểu mục (`select title,slug from articles a join categories c on c.id=a.category_id where c.slug='kinh-doanh-am-nhac' and a.deleted_at is null`) — không lặp. Ưu tiên chủ đề gắn với tin tuần này (vd tuần có tin Spotify cắt giảm → "Tiền streaming chảy về đâu"). Danh sách gợi ý (theo thứ tự nếu không có chủ đề thời sự):
1. Tiền streaming: từ lượt nghe tới tài khoản nghệ sĩ (pro-rata, user-centric, artist-centric).
2. Hai loại quyền của một bài hát: quyền tác giả và quyền liên quan (VCPMC, RIAV, Luật SHTT).
3. Phân phối số: distributor làm gì, chia doanh thu ra sao (DistroKid, Believe, VIEENT…).
4. Hợp đồng thu âm: master, tạm ứng, thu hồi, tỷ lệ chia.
5. Kinh tế học một concert: vé, tài trợ, chi phí sân khấu, điểm hòa vốn.
6. Publishing và sync: tiền từ phim, quảng cáo, game.
7. Bảng xếp hạng được tính thế nào (Billboard, Spotify, TNC Selects).
8. Marketing một bản phát hành: lịch, pre-save, playlist, TikTok.
9. Bản quyền trên YouTube: Content ID, kiếm tiền, tranh chấp.
10. AI và bản quyền âm nhạc: luật hiện hành ở Việt Nam và thế giới.
11. Quản lý nghệ sĩ, công ty giải trí và các mô hình chia doanh thu.
12. Thuế và thu nhập của nghệ sĩ tự do tại Việt Nam.

## Mẹo nguồn (họp 17/12/2026)
- Văn bản luật: thuvienphapluat.vn và vanban.chinhphu.vn đọc được bằng curl; Wikipedia hay chặn curl → dùng API chính thức `https://vi.wikipedia.org/api/rest_v1/page/summary/<tên>` (UA bot tự khai).
- Nền tảng: Spotify Loud & Clear, YouTube Help, IFPI GMR tóm tắt công khai; Commons 429 → `openverse_image.py` rồi `library_image.py business` (không chờ).
- Ghi nguồn bị chặn và cách vòng vào runlog lesson.

## Chuẩn riêng
- Nguồn bậc A cho cơ chế/luật/số liệu: văn bản luật (thuvienphapluat, Cổng TTĐT Chính phủ), trang chính thức nền tảng (Spotify Loud & Clear, YouTube Help, IFPI), báo cáo ngành. Số liệu ước tính phải ghi là ước tính và nêu nguồn.
- Không tư vấn pháp lý/thuế cụ thể cho cá nhân; kết bài nhắc người đọc tham khảo luật sư/kế toán khi ký hợp đồng.
- Cấu trúc: mở bằng 1 tình huống cụ thể → giải thích từng bước (bảng/sơ đồ chữ) → "Ở Việt Nam" → "Sai lầm thường gặp" → "Góc nhìn TNC". ≥ 2 link nội bộ.
- Ảnh bìa: ảnh chính chủ của tổ chức/nền tảng nói tới (og:image trang chính thức ≥ 960px qua `official_image.py`) hoặc Commons đúng chủ thể; chủ đề không có chủ thể hình ảnh → ảnh minh họa (ghi "Ảnh minh họa"). Đề cử FB prio 2.
