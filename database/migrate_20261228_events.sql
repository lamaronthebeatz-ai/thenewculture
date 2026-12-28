-- 28/12/2026 — Lịch diễn (bản xem trước chờ Chủ nhiệm duyệt). Dashboard quản lý ở màn hình "Lịch diễn".
create table if not exists public.events (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique,
  title text not null,
  event_type text not null default 'Concert',          -- Concert, Lễ hội, Countdown, Lễ trao giải, Hòa nhạc, Live show…
  artists text[] not null default '{}',
  venue text,
  city text,
  starts_at timestamptz not null,
  ends_at timestamptz,
  time_tbc boolean not null default false,              -- chưa công bố giờ
  summary text,                                         -- 1–2 câu, hiện ở danh sách
  description text,                                     -- markdown, trang sự kiện
  price_text text,                                      -- "Từ 800.000 đồng" / "Miễn phí"
  ticket_links jsonb not null default '[]'::jsonb,      -- [{"vendor":"Ticketbox","url":"https://…"}]
  article_id uuid references public.articles(id) on delete set null,
  cover_image_url text,
  cover_credit text,
  source_url text,
  status text not null default 'scheduled' check (status in ('scheduled','postponed','cancelled','sold_out')),
  is_published boolean not null default true,
  featured boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz,
  constraint events_ticket_links_array check (jsonb_typeof(ticket_links)='array')
);
create index if not exists events_starts_at_idx on public.events(starts_at) where deleted_at is null;
alter table public.events enable row level security;
drop policy if exists "Public read published events" on public.events;
create policy "Public read published events" on public.events for select to public using (is_published and deleted_at is null);
drop policy if exists "Editors view events" on public.events;
create policy "Editors view events" on public.events for select to authenticated using (is_active_editor() and has_permission('articles.view'));
drop policy if exists "Editors insert events" on public.events;
create policy "Editors insert events" on public.events for insert to authenticated with check (is_active_editor() and has_permission('articles.edit'));
drop policy if exists "Editors update events" on public.events;
create policy "Editors update events" on public.events for update to authenticated using (is_active_editor() and has_permission('articles.edit')) with check (is_active_editor() and has_permission('articles.edit'));
drop policy if exists "Editors delete events" on public.events;
create policy "Editors delete events" on public.events for delete to authenticated using (is_active_editor() and has_permission('articles.edit'));
grant select on public.events to anon, authenticated;
grant insert, update, delete on public.events to authenticated;
alter table public.events add column if not exists poster_url text;
alter table public.events add column if not exists poster_credit text;
