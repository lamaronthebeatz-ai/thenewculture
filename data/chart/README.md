# Dữ liệu BXH TNC Selects

`spotify_track_totals/<YYYY-MM-DD>.json` — tổng lượt nghe Spotify từng bài (nguồn: kworb artist `_songs`), do routine bảng tuần lấy bằng `scripts/chart/kworb_spotify_totals.py`.

Lượt nghe Spotify trong tuần của một bài (S):
1. Nếu nghệ sĩ có trang kworb cập nhật ở cả hai lần lấy: S = (tổng mới − tổng cũ) × 7 / số ngày giữa hai ngày cập nhật.
2. Nếu bài mới xuất hiện hoặc chưa có lần lấy trước: S = lượt nghe ngày gần nhất × 7.
3. Nếu trang kworb không cập nhật trong 7 ngày, nghệ sĩ đã rời mọi bảng Spotify: S = 0 (dưới ngưỡng thống kê công khai).

Lượt xem YouTube dùng YouTube Data API và được lưu ở Supabase (`chart_snapshots`, source `youtube_views`).
