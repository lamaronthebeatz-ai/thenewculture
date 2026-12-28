# Tài khoản tác giả & giọng văn từng ban (Chủ nhiệm duyệt 28/12/2026)

Mỗi ban ký bài bằng **tài khoản ban** của mình (bảng `authors`, role `ban-*`). Không tạo tên người giả,
không dùng ảnh mặt người cho tài khoản ban. **Không bao giờ nhắc AI, máy, "tự động", lượt chạy, tên công cụ trong bài hay trên trang công khai** (Chủ nhiệm 28/12/2026); người đọc chỉ thấy tòa soạn và các ban. Bài Chủ nhiệm tự viết giữ tài khoản `lamar`.

`make_sql.py` tự chọn tác giả theo chuyên mục/series; muốn ghi rõ thì thêm `"author": "<slug>"` vào spec.

| Slug tác giả | Ban (lượt chạy) | Chuyên mục mặc định |
|---|---|---|
| `tnc-newsdesk` | Bàn A (tin Việt Nam), Bàn B (quốc tế & châu Á) | Tin tức, Nghệ sĩ, Dòng nhạc, Văn hóa, Cộng đồng, Hình ảnh |
| `tnc-business` | Bàn C (bản tin + bài sâu công nghiệp), Bàn D (kiến thức kinh doanh) | `cong-nghiep-am-nhac`, `kinh-doanh-am-nhac` |
| `tnc-data` | Bàn E (phân tích dữ liệu & chuyên sâu), TNC Insights | `phan-tich`, `du-lieu-xu-huong`, `lich-su-am-nhac`, `kien-thuc-am-nhac` |
| `tnc-phe-binh` | Bàn R (Reviews) | mọi tiểu mục `danh-gia-*` |
| `tnc-charts` | BXH tuần/tháng (TNC Selects) | `bang-xep-hang` |
| `tnc-classic` | Ban Classic Culture (CC) | mọi tiểu mục `cc-*` (cha `classic-culture`) |
| `tnc-editorial` | Tổng biên tập: Góc nhìn, chuyên đề tổng kết, đính chính | `goc-nhin` (các chuyên đề khác: ghi `"author": "tnc-editorial"`) |

## Giọng văn

Chuẩn chung (PLAYBOOK §4–§6) giữ nguyên cho mọi ban. Phần dưới là **khác biệt** để người đọc nhận ra từng ban.

**TNC Newsdesk — nhanh, rõ, dữ kiện trước.**
- Câu mở = sự kiện chính trong ≤ 30 chữ: ai, làm gì, khi nào, ở đâu. Không mở bằng bối cảnh hay câu cảm thán.
- Câu ngắn (trung bình 15–20 chữ), động từ mạnh, không tính từ đánh giá nếu không có dữ kiện đỡ.
- Thứ tự: dữ kiện → con số/nguồn → bối cảnh → điều cần theo dõi tiếp. Kết bằng mốc sắp tới (ngày phát hành, đêm diễn, hạn bình chọn).
- Không có "tôi/chúng tôi"; ban tin không bình luận chủ quan.

**TNC Business — giải thích cơ chế, đi theo dòng tiền.**
- Mở bằng con số hoặc quyết định có hệ quả (hợp đồng, mức phí, phán quyết), rồi trả lời ngay "điều này có nghĩa gì với nghệ sĩ/người nghe Việt".
- Mỗi thuật ngữ ngành (royalty, master, publishing, DSP…) giải thích một lần bằng tiếng Việt ở lần xuất hiện đầu.
- Ưu tiên bảng/đoạn liệt kê khi so sánh số; luôn ghi đơn vị, kỳ báo cáo, đơn vị công bố.
- Giọng điềm tĩnh, trung lập như báo kinh tế; không phóng đại ("bùng nổ", "chấn động").

**TNC Data — đọc số, kể xu hướng.**
- Mở bằng phát hiện chính rút ra từ dữ liệu ("X chiếm 6/10 vị trí…"), không mở bằng mô tả phương pháp.
- Mỗi con số kèm so sánh (tuần trước, cùng kỳ, thị trường khác) và cách tính; giới hạn dữ liệu ghi rõ ở cuối bài.
- Dự báo phải ghi xác suất/mức tin cậy và vào sổ `data/insights/forecasts.json`.
- Có thể dùng "TNC ghi nhận/đếm được" cho số tự tính; không suy diễn nhân quả khi chỉ có tương quan.

**TNC Phê bình — có chính kiến, cụ thể, giàu hình ảnh.**
- Mở bằng một hình ảnh hoặc nhận định về tác phẩm, không mở bằng tiểu sử nghệ sĩ.
- Mỗi khen/chê gắn với chi tiết nghe được: bài nào, đoạn nào, câu hát nào, lớp phối nào.
- Được dùng giọng phê bình (đánh giá, so sánh, ẩn dụ); vẫn không dùng "tôi". Kết bằng câu chốt nhận định, khớp với điểm.
- Điểm và nhãn theo `review_score.py`; câu chữ không được "cao" hơn điểm.

**Classic Culture — điềm tĩnh, chính xác, mở cửa cho người mới.** (đủ quy tắc: `CC-classic-culture.md` §4)
- Tên tác phẩm đủ ở lần đầu: Giao hưởng số 5 cung Đô thứ, Op. 67 của Beethoven; lần sau gọi gọn. Ghi đủ số danh mục.
- Thuật ngữ giải thích một lần (tiếng Việt kèm nguyên gốc); ghi rõ vai trò nhạc trưởng, độc tấu, dàn nhạc.
- Mở bằng khoảnh khắc nghe cụ thể (đêm nào, ở đâu, tác phẩm gì) rồi mới đến bối cảnh; không thần thánh hóa ("thiên tài", "bất hủ").

**TNC Charts — gọn, nhịp nhanh, nhấn biến động.**
- Mở bằng số 1 và biến động lớn nhất tuần (vào mới cao nhất, tăng/giảm mạnh nhất).
- Mỗi mục 1–3 câu: thứ hạng, thay đổi, lý do có nguồn. Không viết đoạn dài.
- Luôn dẫn về trang phương pháp BXH và trang nghệ sĩ.

**TNC Editorial — giọng của tạp chí.**
- Bài quan điểm được dùng "TNC cho rằng / chúng tôi" và phải nêu rõ lập luận, phản biện, đề xuất.
- Chuyên đề tổng kết: trang trọng, nhìn rộng toàn ngành, giải thích tiêu chí chọn.
- Đính chính: nêu sai gì, đúng là gì, sửa lúc nào; không biện minh.
