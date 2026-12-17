# Dữ liệu BXH TNC Selects

`spotify_track_totals/<YYYY-MM-DD>.json` — tổng lượt nghe Spotify từng bài (nguồn: kworb artist `_songs`), do routine bảng tuần lấy bằng `scripts/chart/kworb_spotify_totals.py`.
Mỗi bài: `track_id -> [title, total_streams, daily_streams, featured]`. `featured = 1` nghĩa là nghệ sĩ của trang chỉ là khách mời (dấu `*` trên kworb), nên **không** dùng trang đó để xác định nghệ sĩ chính. File cũ (1/12/2026) chưa có cột này.

Lượt nghe Spotify trong tuần của một bài (S):
1. Nếu bài nằm trong top 200 [Spotify Việt Nam tuần](https://kworb.net/spotify/country/vn_weekly.html): S = lượt nghe tuần tại Việt Nam. Đây là số chính xác của đúng tuần, tính người nghe Việt Nam, và không thiên vị nghệ sĩ có nhiều người nghe ở nước ngoài.
2. Nếu bài ngoài top 200 và trang kworb của nghệ sĩ được cập nhật ở cả hai lần lấy: S = (tổng mới − tổng cũ) × 7 / số ngày giữa hai ngày cập nhật.
3. Nếu chưa có mốc trước: S = lượt nghe ngày gần nhất × 7.
4. Nếu trang kworb không cập nhật trong 14 ngày, nghệ sĩ đã rời mọi bảng Spotify: S = 0. (Trang nghệ sĩ kworb cập nhật thất thường, nhiều nghệ sĩ còn trên bảng nhưng trang trễ 8–12 ngày, nên ngưỡng nới từ 7 lên 14 ngày từ kỳ 4/12/2026.)
5. Nếu bảng tuần Việt Nam chưa cập nhật lúc chốt số liệu (thứ Sáu tối giờ VN thường chưa có), dùng cột 7Day của https://kworb.net/spotify/country/vn_daily.html (lượt nghe 7 ngày tại Việt Nam đến ngày gần nhất).

Lượt xem YouTube dùng YouTube Data API và được lưu ở Supabase (`chart_snapshots`, source `youtube_views`).
Bài và video được ghép trong `chart_track_videos` (spotify_track_id, published_at).
Điểm mỗi tuần lưu ở `tnc_scores_weekly_<viet|underground|indie>`.

Spotify Web API (app ở chế độ development):
- `tracks?ids=` / `artists?ids=` trả **403**. Chỉ gọi được từng mục một.
- Gọi dồn vài trăm lần sẽ bị **khoá khoảng 22 giờ** (429, Retry-After ~78.000 giây).
- Chỉ dùng để tra vài ID nghệ sĩ mỗi lần chạy, tối đa 20 lượt.


## Link nội bộ trong bài BXH tuần/tháng (họp tòa soạn 17/12/2026)
Ngoài link sang 2 bảng còn lại và trang nghệ sĩ số 1: trong "Những chuyển động đáng chú ý", gắn link bài TNC đã viết về bài hát/nghệ sĩ được nhắc
(`python3 scripts/newsdesk/suggest_links.py` hoặc `dupe_check.py "<nghệ sĩ>"`), **≥ 3 link nội bộ mỗi bài**, và link trang nghệ sĩ (nghe-si-<slug>.html)
cho mỗi nghệ sĩ vào top 5. Mục tiêu: trang/lượt ≥ 1,6, trang BXH ≥ 80 lượt/tuần.
