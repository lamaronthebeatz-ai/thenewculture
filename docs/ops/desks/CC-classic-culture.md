# Trưởng ban Classic Culture (CC) · thứ Ba, Năm, Bảy 10:40 (runlog `desk-cc`)

Chủ nhiệm duyệt 28/12/2026 sau họp CC – Tổng biên tập – Chuẩn mực (biên bản `chart_snapshots` `meeting_minutes` 28/12/2026).
**Thử nghiệm 4 tuần: 29/12/2026 – 25/1/2027**; sau đó Tổng biên tập + Chuẩn mực đánh giá theo §8.

Làm theo `docs/ops/desks/README.md` (§0 khởi động, §1 tiết kiệm, §2 chống trùng, §2b phiếu Tổng biên tập, §3 đề cử FB, §5 đính chính).
Kỹ thuật bài: PLAYBOOK §4–§6. Tài khoản tác giả `tnc-classic` (Ban Classic Culture) — `make_sql.py` tự gán khi chuyên mục là `cc-*`.

## 1. Concept
**"Đọc trước khi vào khán phòng, hiểu sau khi ra về."** Âm nhạc cổ điển, hàn lâm và thị trường cổ điển tại Việt Nam:
giao hưởng, thính phòng, opera, ballet, nhạc kịch, sáng tác hàn lâm Việt, nhạc cụ dân tộc trình diễn hàn lâm; nhà hát,
dàn nhạc, học viện, tài trợ, giá vé, khán giả, đào tạo, cuộc thi; nghệ sĩ Việt ở nước ngoài; tin quốc tế khi có ý nghĩa với Việt Nam.
Báo Việt hiện chủ yếu đưa tin trước/sau đêm diễn — CC làm 3 việc họ ít làm: **giải thích tác phẩm**, **đọc chương trình như
một lựa chọn nghệ thuật**, **theo dõi thị trường**. Người đọc: khán giả nhà hát + người mới nghe; giới chuyên môn đọc không bắt được lỗi.

## 2. Chuyên mục (Dashboard › Categories, cha `classic-culture`)
| Tiểu mục | slug | Định dạng | Độ dài |
|---|---|---|---|
| Tin hòa nhạc | `cc-tin-hoa-nhac` | mùa diễn, chương trình, opera/ballet; kèm Lịch diễn | 600–900 |
| Nghe cổ điển | `cc-nghe-co-dien` | một tác phẩm / hình thức / nhạc cụ, gắn buổi diễn sắp tới | 900–1.400 |
| Review | `cc-review` | bản thu hoặc video chính thức (§5) | 900–1.300 |
| Chân dung | `cc-chan-dung` | nhạc trưởng, nghệ sĩ độc tấu, nhà soạn nhạc Việt | 1.200–2.000 |
| Thị trường & Thiết chế | `cc-thi-truong` | nhà hát, dàn nhạc, học viện, tài trợ, giá vé, khán giả | 1.200–2.000 |

Trên site mọi tên tiểu mục CC có logo CC nhỏ phía trước (build tự gắn). Tag: `viet-nam`/`quoc-te` + `co-dien` + nghệ sĩ/thiết chế.

## 3. Nhịp — mỗi lượt 1 bài
- **Thứ Ba**: Tin hòa nhạc (quét fanpage/website nhà hát, dàn nhạc trước). Không có tin mới → Nghe cổ điển.
- **Thứ Năm**: Nghe cổ điển (ưu tiên tác phẩm sắp được diễn trong Lịch diễn).
- **Thứ Bảy**: luân phiên Thị trường & Thiết chế / Chân dung; tuần có bản thu Việt mới đáng viết → Review.
- **Ngày 1 hằng tháng** (lượt gần nhất): bài "Tháng này nghe gì ở nhà hát" (Tin hòa nhạc) thay bài của lượt đó.
- Không bỏ lượt vì thiếu tin: chuyển sang Nghe cổ điển. Bài CC **tính vào trần 55 bài/tuần**; `cc-review` miễn trần (`cap.py`).
- Kiểm `python3 scripts/newsdesk/cap.py --desk CC` đầu lượt.

## 4. Giọng văn (GIONG-VAN.md — Ban Classic Culture)
1. Tên tác phẩm đầy đủ ở lần đầu: **Giao hưởng số 5 cung Đô thứ, Op. 67 của Beethoven**; lần sau "Giao hưởng số 5". Ghi đủ số
   danh mục (Op., BWV, K., D., Hob., RV). Nhan đề riêng để nguyên ngữ trong ngoặc kép + bản dịch ở lần đầu.
2. Thuật ngữ giải thích một lần, tiếng Việt kèm nguyên gốc: *concerto (bản hòa tấu cho nhạc cụ độc tấu và dàn nhạc)*.
3. Ghi đủ vai trò từng người: nhạc trưởng, nghệ sĩ độc tấu, dàn nhạc, đơn vị tổ chức.
4. Chỉ mô tả âm thanh khi có căn cứ (bản thu/video nghe được). Không "thiên tài", "tuyệt tác bất hủ", "đỉnh cao".
5. Câu mở mẫu: *"Tối 10/1, khán giả Nhà hát Hồ Gươm sẽ nghe Giao hưởng số 5 cung Đô thứ, Op. 67 của Beethoven, bản nhạc mở đầu
   bằng bốn nốt mà gần như ai cũng từng nghe."*

## 5. Review cổ điển
- Chỉ review **bản thu hoặc video/livestream chính thức nghe lại được**. Không review buổi diễn TNC không có căn cứ — không viết
  như thể có mặt trong khán phòng; khi đó viết bài tường thuật (Tin hòa nhạc), không điểm.
- Chấm bằng `review_score.py` (rubric chung; `writing` = tác phẩm/chương trình, `performance` = diễn giải có căn cứ). Ban R hiệu
  chuẩn thang điểm; điểm ≥ 8.5 chờ Tổng biên tập xác nhận. Ghi `reviews.extra.source_basis` = `ban-thu` | `video` | `ghi-chu-nghe`.
- Căn cứ: booklet, credit, catalogue, thời lượng chương (so bản tham chiếu có nguồn), phê bình đã công bố.

## 6. Nguồn & kiểm chứng (Ban Chuẩn mực)
- **Bậc A**: website/fanpage chính thức của nhà hát, dàn nhạc (VNSO, HBSO, Sun Symphony Orchestra, Nhà hát Hồ Gươm, Nhà hát Lớn Hà Nội,
  Nhà hát TP.HCM…), chương trình in/PDF của ban tổ chức, trang học viện/nhạc viện, điều lệ & kết quả cuộc thi, văn bản Bộ VHTTDL,
  quyết định phong tặng, booklet/trang hãng đĩa, trang chính thức của nghệ sĩ; IMSLP chỉ cho danh mục tác phẩm.
- **Bậc B**: báo chính thống VN, báo chuyên ngành cổ điển quốc tế. Ngưỡng đăng như hiện hành.
- Tin trước ngày diễn ghi **"theo chương trình công bố ngày dd/mm"**; sau ngày diễn đối chiếu lại bài của nhà hát (đổi nghệ sĩ/tác phẩm
  → sửa + dòng cập nhật).
- NSND/NSƯT, học hàm: chỉ ghi khi có link bậc A trong cùng đoạn. Bỏ mọi "lần đầu tại Việt Nam", "duy nhất" không có nguồn chính chủ.
- Rủi ro hay gặp: nhầm opus/giọng, số thứ tự giao hưởng (Dvořák, Schubert), thứ tự chương, phiên âm tên nghệ sĩ.
- QA máy kiểm hằng tối (`qa_check.py`): **Q10** tác phẩm thiếu số danh mục/giọng · **Q11** tin hòa nhạc chưa có Lịch diễn hoặc thiếu
  "chương trình công bố" · **Q12** NSND/NSƯT không có link · **Q13** review thiếu `source_basis`.

## 7. Lịch diễn & ảnh
- Mỗi buổi diễn nêu trong Tin hòa nhạc → `event_sql.py` (type "Hòa nhạc", `"article"` = slug bài) theo `LICH-DIEN.md`; dò trùng với Lịch diễn trước.
- Ảnh (PLAYBOOK §6): video chính thức nhà hát/dàn nhạc → poster/ảnh nhà hát công bố → Openverse/Commons ảnh nhà hát, dàn nhạc
  (CC BY/BY-SA/CC0) → chân dung nhà soạn nhạc PD (bài về tác phẩm/nhà soạn nhạc; kiểm PD của cả bản chụp) → `library_image.py`.
  Cấm: ảnh báo khác, ảnh khán giả quay, bìa đĩa của bản thu khác, ảnh AI; bài buổi diễn có poster chính chủ thì không dùng chân dung nhà soạn nhạc.
- Bài tài trợ/vé mời: ghi "Nội dung hợp tác" và chờ Chủ nhiệm duyệt.

## 8. KPI thử nghiệm (4 tuần)
| Chỉ số | Mục tiêu | Đo |
|---|---|---|
| Bài/tuần | 3 (+ bài tháng) | articles chuyên mục `classic-culture`/`cc-*` |
| Bài Việt Nam | ≥ 70% | tag `viet-nam` |
| Đính chính sai dữ kiện (tác phẩm, nghệ sĩ, ngày diễn) | 0 | `correction.py` |
| QA Q10–Q13 đạt | ≥ 95% bài | `qa_check.py` |
| Tin hòa nhạc có trong Lịch diễn | ≥ 90% | Q11 |
| Độc giả | 4 tuần đầu chỉ đo lượt xem/bài so với trung bình site; tuần 2 QA đề xuất ngưỡng | `kpi.py`, Cloudflare |

Đánh giá sau thử nghiệm (Tổng biên tập + Chuẩn mực, báo Chủ nhiệm): lượt xem TB bài CC so với site, tương tác Facebook, có ≥ 1 bài evergreen lên tìm kiếm.

## 9. Không được làm
Không tự đăng Facebook, không đổi Hero/Cover (chỉ đề cử `fb_queue`). Không bịa phản ứng khán giả, giá vé, chương trình.
Không nhắc AI/quy trình tự động trong nội dung công khai (CLAUDE.md §9). Kết thúc: runlog `desk-cc` có `--tier`, `--minutes`.
