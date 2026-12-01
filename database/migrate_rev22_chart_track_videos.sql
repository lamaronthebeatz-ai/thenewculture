-- =====================================================================
-- Rev 22 — Bảng xếp hạng TNC Selects tính trên TỔNG Spotify + YouTube
-- ---------------------------------------------------------------------
-- chart_track_videos: ánh xạ 1 bài (track_key) -> video YouTube CHÍNH THỨC
-- đã xác minh (oEmbed: đúng tên bài, đúng kênh nghệ sĩ/hãng/chương trình).
-- Dùng để lấy lượt xem tuần của đúng video đó, nhất quán qua các tuần.
--
-- Các nguồn số liệu khác dùng lại chart_snapshots (Rev 21) với source mới:
--   'youtube_views'      rows = {"videos": {"<video_id>": <tổng lượt xem>, ...}}
--                        (period_end = ngày lấy số; lượt xem tuần = chênh lệch
--                        giữa 2 lần lấy, quy về 7 ngày)
--   'tnc_scores_weekly'  rows = {"pool": [{key, song, artist, video_id,
--                        spotify, youtube, points}, ...]} — kết quả tính điểm
--                        của cả nhóm ứng viên mỗi tuần (bảng THÁNG cộng dồn).
-- Nội bộ: bật RLS, không có policy công khai. Idempotent.
-- =====================================================================

create table if not exists public.chart_track_videos (
  track_key      text primary key,
  video_id       text not null,
  verified_title text,
  channel        text,
  verified_at    timestamptz not null default now()
);
create index if not exists chart_track_videos_video_idx on public.chart_track_videos (video_id);
alter table public.chart_track_videos enable row level security;
