-- 28/12/2026 (Chủ nhiệm duyệt): thêm role tài khoản BAN cho bảng authors
alter table public.authors drop constraint if exists authors_role_check;
alter table public.authors add constraint authors_role_check check (role = any (array[
 'editor-in-chief','deputy-editor','managing-editor','senior-editor','editor','contributor','guest',
 'tong-bien-tap','pho-tong-bien-tap','thu-ky-toa-soan','truong-ban-bien-tap','bien-tap-vien-cao-cap','bien-tap-vien',
 'thuc-tap-bien-tap','bien-tap-vien-am-nhac','bien-tap-vien-van-hoa','bien-tap-vien-tin-tuc','bien-tap-vien-danh-gia',
 'bien-tap-vien-phong-van','bien-tap-vien-nghien-cuu','giam-doc-sang-tao','bien-tap-vien-hinh-anh','cong-tac-vien',
 'ban-tin-tuc','ban-kinh-doanh','ban-du-lieu','ban-phe-binh','ban-bxh','ban-bien-tap']::text[]));
