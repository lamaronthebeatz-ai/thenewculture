-- =====================================================================
-- Rev 21 — Dữ liệu cho bảng xếp hạng TNC Selects TUẦN / THÁNG
-- ---------------------------------------------------------------------
-- chart_snapshots     : ảnh chụp nguyên bảng xếp hạng nguồn mỗi tuần
--                       (Spotify VN weekly, YouTube trending VN...) để
--                       bảng THÁNG cộng dồn lượt nghe thật của cả tháng.
-- chart_track_genres  : phân loại thể loại theo từng bài (rap/hip-hop hay
--                       không) — quyết định biên tập được lưu lại để các
--                       tuần sau xếp hạng NHẤT QUÁN (lên/xuống hạng có nghĩa).
-- Lên/xuống hạng, đỉnh, số tuần của bảng TNC được lưu ngay trong
-- articles.ranking (các khóa tùy chọn last_week/peak/weeks/status).
--
-- Chỉ dùng nội bộ (routine tự động qua quyền postgres) — bật RLS, KHÔNG
-- tạo policy cho anon/authenticated, nên site công khai không đọc được.
-- Idempotent.
-- =====================================================================

create table if not exists public.chart_snapshots (
  id          uuid primary key default gen_random_uuid(),
  source      text not null,                 -- 'spotify_vn_weekly' | 'youtube_trending_vn' ...
  period_end  date not null,                 -- ngày chốt sổ của bảng nguồn
  fetched_at  timestamptz not null default now(),
  rows        jsonb not null,                -- [{pos, artist, title, streams, weeks, peak, video_id, ...}]
  constraint chart_snapshots_source_period_key unique (source, period_end)
);
create index if not exists chart_snapshots_period_idx on public.chart_snapshots (period_end desc);
alter table public.chart_snapshots enable row level security;

create table if not exists public.chart_track_genres (
  track_key   text primary key,              -- lower("Nghệ sĩ chính - Tên bài")
  is_hiphop   boolean not null,
  note        text,
  decided_at  timestamptz not null default now()
);
alter table public.chart_track_genres enable row level security;
