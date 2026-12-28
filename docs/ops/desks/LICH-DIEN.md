# Lịch diễn — quy trình cập nhật (Chủ nhiệm duyệt 28/12/2026)

Site: khối trang chủ **Lịch diễn trong tuần** (`events_week`), trang `lich-dien.html`, trang `su-kien-<slug>.html`.
Dữ liệu: bảng `events` — Dashboard › **Lịch diễn**. Ký tên: TNC Newsdesk. Ngân sách ~0,8 đơn vị/tuần.

## Ai làm, khi nào
- **Bàn A (và B với sự kiện quốc tế diễn ở Việt Nam/châu Á có khán giả Việt)**: mỗi khi viết tin concert, lễ hội,
  lễ trao giải, đêm nhạc đã chốt ngày + địa điểm → thêm/cập nhật buổi diễn, gắn `"article"` là slug bài vừa đăng.
  Bài lịch tháng (vd "Lịch concert tháng 1") → thêm đủ từng buổi.
- **Bàn A lượt 07:40 thứ Hai — rà Lịch diễn** (≤ 10 phút): mở các link vé của buổi diễn 14 ngày tới; cập nhật giờ (bỏ
  `time_tbc` khi đã công bố), đội hình, giá, poster mới, tình trạng (`sold_out` / `postponed` / `cancelled`); thêm buổi
  mới thấy trên Ticketbox/1Zone/Vticket/fanpage ban tổ chức cho 4 tuần tới (ưu tiên Hà Nội, TP.HCM, Đà Nẵng; mọi dòng
  nhạc, cả underground/indie). Runlog `desk-a` thêm `--metric events=<số buổi thêm/sửa>`.

## Cách ghi
```
python3 scripts/newsdesk/event_sql.py ev.json > /tmp/ev.sql && python3 scripts/newsdesk/db.py -x -f /tmp/ev.sql
```
Mẫu JSON và trường: docstring `event_sql.py`. Chạy lại cùng `slug` = **ghi đè toàn bộ** → luôn gửi đủ trường.

## Chuẩn
1. Chỉ dữ kiện có trên **kênh chính thức** (trang bán vé, fanpage/website ban tổ chức, thông báo cơ quan tổ chức).
   Không đoán giờ: chưa công bố → `"time_tbc": true`. Không ghi đội hình "dự kiến" chưa công bố.
2. Link vé: chỉ kênh ban tổ chức công bố (Ticketbox, 1Zone, Vticket, trang chính chủ). Không link chợ vé bán lại.
3. **Poster**: `"poster": "auto"` lấy ảnh og:image của trang bán vé (poster chính thức) — kiểm bằng mắt đúng chương
   trình; ghi `"poster_credit": "Poster: <ban tổ chức> (<kênh>)"`. Không có poster chính thức → để trống (giao diện tự
   hiển thị kiểu chữ). Không dùng ảnh báo khác, fancam, ảnh AI.
4. Chưa có bài TNC → bắt buộc `"description"` 2–4 đoạn (thời gian, địa điểm, đội hình, vé, lưu ý di chuyển) theo giọng
   TNC Newsdesk (`GIONG-VAN.md`); có bài → `summary` 1–2 câu là đủ.
5. Buổi diễn đổi ngày/hủy: sửa `status`, không xoá. Ẩn buổi nhập sai: Dashboard › Lịch diễn › Ẩn.
6. Không nhắc AI/quy trình tự động trong nội dung công khai (CLAUDE.md §9).
