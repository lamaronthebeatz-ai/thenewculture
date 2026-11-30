-- =====================================================================
-- Rev 20 — Hệ chuyên mục 2 tầng cho tạp chí âm nhạc
-- ---------------------------------------------------------------------
-- TNC đăng mọi nội dung về âm nhạc. Giữ nguyên 8 chuyên mục gốc (slug và
-- URL category-<slug>.html không đổi) — chỉ chuẩn hoá tên/mô tả/thứ tự và
-- thêm tiểu mục qua categories.parent_id (cột có sẵn từ schema gốc).
--
-- Trục phân loại:
--   * Chuyên mục gốc = THỂ LOẠI BÀI (tin, review, phỏng vấn, phân tích...)
--   * Tiểu mục       = chủ đề cụ thể trong thể loại bài đó
--   * "Thể loại nhạc" (am-nhac) là trục dòng nhạc — dùng cho bài viết mà
--     dòng nhạc là trọng tâm (feature/giới thiệu scene). Khu vực (Việt Nam /
--     Quốc tế) và tên nghệ sĩ đi bằng TAG, không tách chuyên mục.
--
-- Idempotent: chạy lại an toàn (upsert theo slug, chỉ đụng hàng chưa xoá).
-- =====================================================================

begin;

-- 1. Chuẩn hoá 8 chuyên mục gốc (slug giữ nguyên) -----------------------
update public.categories c set
  name = v.name, description = v.description, sort_order = v.sort_order, parent_id = null
from (values
  ('tin-tuc',    'Tin tức',      'Tin âm nhạc Việt Nam và quốc tế: phát hành mới, sự kiện, lưu diễn, giải thưởng, bảng xếp hạng và chuyển động của ngành.', 1),
  ('danh-gia',   'Đánh giá',     'Review album, EP, single, MV và các đêm diễn — góc nhìn phê bình độc lập của TNC.', 2),
  ('phong-van',  'Phỏng vấn',    'Trò chuyện với nghệ sĩ, producer, songwriter và những người đứng sau âm nhạc.', 3),
  ('am-nhac',    'Thể loại nhạc','Đi sâu theo từng dòng nhạc: hip-hop, V-pop, indie, R&B, điện tử, rock, K-pop và hơn thế.', 4),
  ('nghien-cuu', 'Chuyên sâu',   'Phân tích, lịch sử âm nhạc, dữ liệu và xu hướng — các bài viết dài, có nghiên cứu.', 5),
  ('van-hoa',    'Văn hóa',      'Âm nhạc giao thoa với thời trang, điện ảnh, mạng xã hội và lối sống.', 6),
  ('hinh-anh',   'Hình ảnh',     'Phóng sự ảnh, video và nội dung trực quan từ sân khấu, hậu trường.', 7),
  ('cong-dong',  'Cộng đồng',    'Scene địa phương, nghệ sĩ độc lập mới nổi và hoạt động của cộng đồng TNC.', 8)
) as v(slug, name, description, sort_order)
where c.slug = v.slug and c.deleted_at is null;

-- 2. Tiểu mục ----------------------------------------------------------
with sub(parent_slug, slug, name, description, sort_order) as (values
  -- Tin tức
  ('tin-tuc', 'phat-hanh-moi',       'Phát hành mới',        'Album, EP, single và MV vừa ra mắt.', 101),
  ('tin-tuc', 'su-kien-luu-dien',    'Sự kiện & Lưu diễn',   'Concert, festival, tour và lịch diễn.', 102),
  ('tin-tuc', 'giai-thuong',         'Giải thưởng',          'Grammy, Làn Sóng Xanh, Cống Hiến, MAMA và các giải thưởng âm nhạc.', 103),
  ('tin-tuc', 'bang-xep-hang',       'Bảng xếp hạng',        'Billboard, Spotify, Apple Music, Zing và các bảng xếp hạng khác.', 104),
  ('tin-tuc', 'cong-nghiep-am-nhac', 'Ngành công nghiệp',    'Hãng đĩa, streaming, bản quyền, hợp đồng và kinh doanh âm nhạc.', 105),
  -- Đánh giá
  ('danh-gia', 'danh-gia-album',     'Album & EP',           'Review album và EP.', 201),
  ('danh-gia', 'danh-gia-single-mv', 'Single & MV',          'Review single và music video.', 202),
  ('danh-gia', 'danh-gia-live',      'Live & Concert',       'Review các đêm diễn, festival và tour.', 203),
  -- Phỏng vấn
  ('phong-van', 'phong-van-nghe-si',    'Nghệ sĩ',              'Phỏng vấn ca sĩ, rapper, ban nhạc.', 301),
  ('phong-van', 'phong-van-hau-truong', 'Producer & Hậu trường','Producer, songwriter, kỹ sư âm thanh, đạo diễn MV, người làm nghề.', 302),
  -- Thể loại nhạc
  ('am-nhac', 'hip-hop-rap',       'Hip-hop & Rap',        'Hip-hop, rap, trap, drill — Việt Nam và thế giới.', 401),
  ('am-nhac', 'v-pop',             'V-pop',                'Nhạc pop Việt Nam.', 402),
  ('am-nhac', 'pop-quoc-te',       'Pop quốc tế',          'Pop US-UK và thị trường quốc tế.', 403),
  ('am-nhac', 'k-pop-chau-a',      'K-pop & Châu Á',       'K-pop, J-pop, C-pop và âm nhạc châu Á.', 404),
  ('am-nhac', 'rnb-soul',          'R&B & Soul',           'R&B, soul, neo-soul.', 405),
  ('am-nhac', 'indie-alternative', 'Indie & Alternative',  'Indie, alternative, nhạc độc lập.', 406),
  ('am-nhac', 'dien-tu-edm',       'Điện tử & EDM',        'Electronic, house, techno, EDM.', 407),
  ('am-nhac', 'rock-metal',        'Rock & Metal',         'Rock, punk, metal.', 408),
  -- Chuyên sâu
  ('nghien-cuu', 'phan-tich',         'Phân tích',          'Bóc tách tác phẩm, hiện tượng và chiến lược âm nhạc.', 501),
  ('nghien-cuu', 'lich-su-am-nhac',   'Lịch sử âm nhạc',    'Nhìn lại các cột mốc, album kinh điển và di sản.', 502),
  ('nghien-cuu', 'du-lieu-xu-huong',  'Dữ liệu & Xu hướng', 'Số liệu streaming, thị trường và xu hướng nghe nhạc.', 503),
  -- Văn hóa
  ('van-hoa', 'thoi-trang-phong-cach', 'Thời trang & Phong cách', 'Âm nhạc và thời trang, hình ảnh nghệ sĩ.', 601),
  ('van-hoa', 'nhac-phim-giai-tri',    'Nhạc phim & Giải trí',    'Nhạc phim, show truyền hình, game và giải trí.', 602),
  ('van-hoa', 'mang-xa-hoi-trend',     'Mạng xã hội & Trend',     'TikTok, viral, meme và văn hóa fan.', 603),
  -- Hình ảnh
  ('hinh-anh', 'phong-su-anh', 'Phóng sự ảnh', 'Photo essay từ sân khấu và hậu trường.', 701),
  ('hinh-anh', 'video',        'Video',        'Video, live session và phim tài liệu ngắn.', 702),
  -- Cộng đồng
  ('cong-dong', 'scene-dia-phuong', 'Scene địa phương', 'Scene âm nhạc tại Sài Gòn, Hà Nội và các địa phương.', 801),
  ('cong-dong', 'nghe-si-moi',      'Nghệ sĩ mới',      'Gương mặt mới, nghệ sĩ độc lập đáng chú ý.', 802),
  ('cong-dong', 'su-kien-tnc',      'Sự kiện TNC',      'Hoạt động và sự kiện của The New Culture.', 803)
),
resolved as (
  select s.*, p.id as parent_id
  from sub s
  join public.categories p on p.slug = s.parent_slug and p.deleted_at is null
),
upd as (
  update public.categories c set
    parent_id = r.parent_id, name = r.name, description = r.description, sort_order = r.sort_order
  from resolved r
  where c.slug = r.slug and c.deleted_at is null
  returning c.slug
)
insert into public.categories (parent_id, slug, name, description, sort_order)
select r.parent_id, r.slug, r.name, r.description, r.sort_order
from resolved r
where not exists (
  select 1 from public.categories c where c.slug = r.slug and c.deleted_at is null
);

commit;
