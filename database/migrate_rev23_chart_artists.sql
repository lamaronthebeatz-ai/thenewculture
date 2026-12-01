-- =====================================================================
-- Rev 23 — 3 bảng xếp hạng TNC Selects: Nhạc Việt · Hip-hop Underground · Indie
-- ---------------------------------------------------------------------
-- chart_artists: danh sách nghệ sĩ do ban biên tập quản lý (Dashboard →
-- "Nghệ sĩ BXH"), quyết định bài nào vào nhóm ứng viên của bảng nào.
-- Phân loại theo NGHỆ SĨ CHÍNH của bài (người đứng tên đầu tiên):
--   is_vietnamese          → bảng Nhạc Việt (tổng)
--   is_underground_hiphop  → bảng Hip-hop Underground
--                            (định nghĩa: rapper/nghệ sĩ hip-hop Việt độc lập,
--                             không thuộc hãng lớn, không đi lên từ show
--                             truyền hình lớn)
--   is_indie               → bảng Indie
-- spotify_artist_id dùng để đọc tổng lượt nghe từng bài (kworb artist
-- _songs page) → lượt nghe tuần = chênh lệch giữa 2 lần lấy số.
-- RLS: ban biên tập (is_active_editor + articles.edit) đọc/ghi; công khai
-- không đọc được. Idempotent.
-- =====================================================================

create table if not exists public.chart_artists (
  id                     uuid primary key default gen_random_uuid(),
  name                   text not null,
  spotify_artist_id      text,
  is_vietnamese          boolean not null default true,
  is_underground_hiphop  boolean not null default false,
  is_indie               boolean not null default false,
  active                 boolean not null default true,
  note                   text,
  created_at             timestamptz not null default now(),
  updated_at             timestamptz not null default now()
);
create unique index if not exists chart_artists_name_key on public.chart_artists (lower(name));
create index if not exists chart_artists_spotify_idx on public.chart_artists (spotify_artist_id);
alter table public.chart_artists enable row level security;

drop policy if exists "Editors can view chart_artists" on public.chart_artists;
create policy "Editors can view chart_artists" on public.chart_artists
  for select to authenticated using (public.is_active_editor() and public.has_permission('articles.view'));
drop policy if exists "Editors can insert chart_artists" on public.chart_artists;
create policy "Editors can insert chart_artists" on public.chart_artists
  for insert to authenticated with check (public.is_active_editor() and public.has_permission('articles.edit'));
drop policy if exists "Editors can update chart_artists" on public.chart_artists;
create policy "Editors can update chart_artists" on public.chart_artists
  for update to authenticated using (public.is_active_editor() and public.has_permission('articles.edit'))
  with check (public.is_active_editor() and public.has_permission('articles.edit'));
drop policy if exists "Editors can delete chart_artists" on public.chart_artists;
create policy "Editors can delete chart_artists" on public.chart_artists
  for delete to authenticated using (public.is_active_editor() and public.has_permission('articles.edit'));

create or replace function public.chart_artists_touch() returns trigger language plpgsql as $$
begin new.updated_at := now(); return new; end $$;
drop trigger if exists trg_chart_artists_updated_at on public.chart_artists;
create trigger trg_chart_artists_updated_at before update on public.chart_artists
  for each row execute function public.chart_artists_touch();
