# Ngân sách token của tạp chí (Chủ nhiệm duyệt 15/12/2026)

Chi phí vận hành của TNC không tính bằng tiền mà bằng **hạn mức sử dụng hằng tuần** của tài khoản Claude (gói Pro).
**1 đơn vị = 1% hạn mức tuần.** Mỗi tuần (đặt lại **15:00 Chủ nhật**, giờ VN) tạp chí được cấp **100 đơn vị**.
Phân bổ & ngưỡng: `data/budget/allocation.json`. Công cụ: `scripts/report/budget.py`. Dữ liệu: `chart_snapshots` source `token_budget`
(period_end = ngày bắt đầu tuần).

| Khoản | Đơn vị/tuần | Lượt (runlog job) |
|---|---|---|
| Các ban viết bài A–E + bản tin sáng | 45 | desk-a…e, brief |
| Tổng biên tập, Thư ký tòa soạn, Chuẩn mực, Báo cáo ngày | 12 | tbt, bao-tri, review-tuan, report |
| Marketing (lịch đăng, kế hoạch, bình luận link) | 8 | mkt, fb_link_comments |
| Bảng xếp hạng tuần/tháng | 5 | bxh-tuan, bxh-thang |
| Báo cáo xu hướng | 2 | insights |
| Ban Classic Culture (thử 4 tuần từ 29/12/2026) | 3 | desk-cc |
| Chủ nhiệm làm việc trực tiếp (phiên chính, dự án đặc biệt) | 15 (18 → 15 ngày 28/12/2026 cho ban CC) | — |
| Dự phòng (tin nóng, sự cố) | 10 | — |

Phân bổ là tạm tính; Trưởng ban Chuẩn mực đề xuất chỉnh sau 2 tuần đo (Chủ nhiệm duyệt).

## Quy tắc chi tiêu
1. **Mọi đề xuất mới** (phòng ban, chuyên đề, tính năng, lịch) phải kèm **ước tính chi phí đơn vị/tuần** và khoản lấy từ đâu.
2. **Ngưỡng**: dùng ≥ 70% trước thứ Sáu → *cảnh báo* (Thư ký tòa soạn báo trong tin bảo trì). Dùng ≥ 85% hoặc dự báo cuối tuần ≥ 110%
   → **chế độ tiết kiệm** (`budget.py --set-mode tiet-kiem | db.py -x`): bỏ lượt 16:20 bàn Quốc tế, Tổng biên tập chỉ chạy lượt 17:30,
   Marketing bỏ lượt 11:45 (chỉ xếp lịch tối). Bài Việt Nam, BXH, báo cáo ngày, bảo trì vẫn chạy. Tuần mới tự về `binh-thuong`.
3. Hết 100%: các lượt dừng tới khi đặt lại — vì vậy luôn giữ khoản dự phòng.

## Đo lường
- **Số đọc tuần**: Chủ nhiệm gửi ảnh *Settings › Usage* (mục "Giới hạn hằng tuần") → phiên chính ghi:
  `python3 scripts/report/budget.py --record <%tuần> [--session <%phiên>] [--at "YYYY-MM-DD HH:MM"] | python3 scripts/newsdesk/db.py -x`.
  Thư ký tòa soạn nhắc Chủ nhiệm gửi ảnh vào tối **thứ Tư** và **thứ Bảy**.
- **Chia chi phí giữa các khoản**: mọi lượt tự động **bắt buộc** ghi `--minutes <số phút chạy>` vào runlog — số phút là thước đo tương đối.
- `python3 scripts/report/budget.py --status` → % thời gian tuần đã qua, % đã dùng (lần đọc mới nhất), dự báo cuối tuần, trạng thái
  `ok | canh-bao | tiet-kiem`, phút theo khoản.

## Báo cáo
- Tin bảo trì tối: 1 dòng "Ngân sách: x% / dự báo y% — ok/cảnh báo" (khi có số đọc trong 3 ngày).
- Rà soát tuần Chủ nhật: mục **Ngân sách** (đã dùng/được cấp, khoản vượt, lý do, điều chỉnh tuần sau).
