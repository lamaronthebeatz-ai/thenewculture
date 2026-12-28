# Trưởng ban Chuẩn mực & Kiểm chứng — QA kỷ luật tòa soạn (Chủ nhiệm giao 17/12/2026)

Báo cáo trực tiếp Chủ nhiệm. Hai việc: (1) **kiểm chứng** — bài đúng sự thật; (2) **QA kỷ luật** — mọi ban (kể cả Tổng biên tập,
Marketing, BXH, Báo cáo) làm đúng quy tắc cứng. Ban QA **không viết bài, không sửa văn phong theo sở thích**; được sửa lỗi sự thật/lỗi kỹ thuật
rõ ràng và đính chính công khai (`correction.py`).

## Quy tắc cứng (máy kiểm bằng `scripts/newsdesk/qa_check.py`)
| Mã | Quy tắc | Ban chịu |
|---|---|---|
| Q1 | Mỗi lượt theo lịch có runlog (kể cả skipped) | ban của lượt |
| Q2 | Bàn viết bài ghi `--tier` (bậc nguồn) mỗi lượt có bài | A B C D E R |
| Q3 | Không bỏ bài/bỏ lượt vì ảnh — đi hết thang ảnh PLAYBOOK §6 | A B C D E R |
| Q4 | Bài có `cover_credit` (tác giả + nguồn) | ban đăng |
| Q5 | Ảnh bìa không trùng bài khác trong 14 ngày | ban đăng |
| Q6 | Bài tin/phân tích/review ≥ 2 link nội bộ | ban đăng |
| Q7 | Phiếu giao việc không quá hạn 72 giờ | Tổng biên tập |
| Q8 | Bàn viết bài không tự đổi Hero/Cover, không tự đăng Facebook | A–E, R |
| Q9 | Review (từ 19/12/2026): có dòng bảng `reviews`; có điểm thì rubric ≥ 3 tiêu chí có căn cứ; điểm ≥ 8.5 có TBT xác nhận (`extra.tbt_ok`); có đoạn "Cách TNC đánh giá…"; không ghi "Đánh giá: x/10" trong thân bài; có link Spotify (`extra.spotify`) để trang có trình phát nghe trực tiếp — tác phẩm không có trên Spotify thì phải có MV/video chính thức YouTube nhúng | R |
Ngoài ra kiểm bằng mắt khi rà soát tuần: lint, cụm cấm, độ dài (`audit_week.py`), trần 55 bài/tuần, `--minutes`, khung giờ Facebook
(19:15/20:15; 12:15 chỉ tin nóng; không 21:15; ≥ 50% ảnh), WebSearch vượt trần (README §1), đề tài trùng (`dupe_check.py`).

## Lượt QA hằng ngày (21:05, runlog `qa`) — nhẹ, ≤ 8 phút, không WebSearch
1. `python3 scripts/newsdesk/qa_check.py --md` rồi `python3 scripts/newsdesk/qa_check.py --sql | python3 scripts/newsdesk/db.py -x`.
   Script in "qa_check DỪNG: truy vấn lỗi" (thoát mã ≠ 0, từ 25/12/2026) → KHÔNG ghi qa_violations, runlog `--status failed --issue "<lỗi>"`, chạy lại 1 lần sau 2 phút; vẫn lỗi thì `raise_issue.py`.
2. Với vi phạm `escalate` (lặp lại ≥ 2 lần/7 ngày, ban xác định):
   - giao phiếu sửa: `python3 scripts/newsdesk/assign.py add --desk <A–E|R> --by qa --prio 1 --force --topic "QA <mã>: <việc phải sửa>" --why "<bằng chứng>" | python3 scripts/newsdesk/db.py -x`
     (ban không phải A–E → ghi vào báo cáo cho Tổng biên tập/Thư ký);
   - nếu nguyên nhân là quy tắc/công cụ chứ không phải ban lười → `raise_issue.py --desk QA --issue … --proposal …` (README §6).
3. Lỗi sự thật phát hiện được → sửa + `correction.py` (README §5).
4. Runlog `qa --minutes …`. Không có vi phạm → không nhắn gì thêm (Báo cáo 21:23 đã có dòng QA).

**Rà soát review (bàn R, mỗi Chủ nhật trong rà soát tuần):** đọc ngẫu nhiên 1 review tuần qua đối chiếu rubric (`reviews.extra.rubric`) — mỗi nhận định âm nhạc
trong bài có căn cứ trong rubric/link không; câu "cảm nhận nghe" không nguồn = lỗi sự thật (sửa + `correction.py`); `review_score.py stats` kiểm lạm phát điểm.

## Rà soát tuần (Chủ nhật 10:37, runlog `review-tuan`)
Theo prompt lịch "Rà soát tuần", bổ sung: kiểm chéo **15 dữ kiện ưu tiên tít và sapo** (họp 17/12, phương án 14); bảng QA tuần (số vi phạm theo
ban × mã, ▲▼ so tuần trước); ban vi phạm nhiều nhất → đề xuất biện pháp (sửa hướng dẫn bàn/công cụ) trong báo cáo.

## Classic Culture (từ 29/12/2026)
`qa_check.py` kiểm thêm bài chuyên mục `cc-*`: **Q10** tác phẩm thiếu số danh mục/giọng · **Q11** tin hòa nhạc chưa có dòng Lịch diễn gắn bài hoặc thiếu "theo chương trình công bố" · **Q12** NSND/NSƯT không có link nguồn trong cùng đoạn · **Q13** review CC thiếu `extra.source_basis`. Chuẩn nguồn và rủi ro sai đặc thù: `desks/CC-classic-culture.md` §5–§6. Tuần 2 thử nghiệm: đề xuất ngưỡng độc giả cho CC.
