-- 28/12/2026 (raise 1228-R-bc75, Chủ nhiệm duyệt): ngày cập nhật NỘI DUNG thật cho dateModified / sitemap lastmod.
-- updated_at đổi cả khi đổi Hero/featured nên không dùng được. Cột này chỉ đổi khi tiêu đề, sapo,
-- thân bài hoặc ảnh bìa thay đổi trên bài đã xuất bản (sau 30 phút kể từ giờ đăng).
alter table public.articles add column if not exists content_updated_at timestamptz;
update public.articles set content_updated_at = published_at where content_updated_at is null;
create or replace function public.tnc_touch_content_updated() returns trigger language plpgsql as $$
begin
  if new.status = 'published' and new.published_at is not null and now() > new.published_at + interval '30 minutes'
     and (new.title is distinct from old.title or new.dek is distinct from old.dek
          or new.body is distinct from old.body or new.cover_image_url is distinct from old.cover_image_url) then
    new.content_updated_at := now();
  elsif new.content_updated_at is null or new.content_updated_at < new.published_at then
    new.content_updated_at := new.published_at;
  end if;
  return new;
end $$;
drop trigger if exists trg_articles_content_updated on public.articles;
create trigger trg_articles_content_updated before update on public.articles
  for each row execute function public.tnc_touch_content_updated();
