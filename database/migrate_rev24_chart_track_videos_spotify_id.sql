-- Rev 24 — chart_track_videos: thêm spotify_track_id (ghép bài Spotify ↔ video YouTube
-- cho 3 bảng TNC Selects) và published_at (ngày đăng video, để loại bài quá 52 tuần).
alter table public.chart_track_videos add column if not exists spotify_track_id text;
alter table public.chart_track_videos add column if not exists published_at timestamptz;
create index if not exists chart_track_videos_spotify_idx on public.chart_track_videos (spotify_track_id);
