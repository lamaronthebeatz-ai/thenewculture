# TNC Insights — Nhịp thị trường (ngày 3 hằng tháng, runlog `insights`) — Trưởng ban Đánh giá & Chuyên đề

Chủ nhiệm duyệt 15/12/2026 (bản đầy đủ, 2 đơn vị token/tuần — `docs/ops/BUDGET.md`). Làm theo `docs/ops/desks/README.md` §0.
Giám đốc BXH cấp dữ liệu (bảng tuần/tháng), Marketing cấp số liệu đọc (`kpi_weekly`, `daily_metrics`). Tổng biên tập duyệt như bài chuyên sâu.

## Lượt hằng tháng: "Nhịp thị trường tháng M/YYYY"
1. Dựng lại sổ sự kiện: `python3 scripts/newsdesk/insights_index.py > data/insights/events.json` (commit cùng bài) và đọc
   `python3 scripts/newsdesk/insights_index.py --month <YYYY-MM tháng trước> --summary`. Chỉ đọc thêm `facts` của ≤ 12 bài then chốt
   (lọc bằng python, không đọc cả thân bài). Tối đa 4 WebSearch để kiểm lại số liệu quan trọng nhất.
2. Viết bài 1.500–2.500 từ (`--type chuyen-sau`, category `du-lieu-xu-huong`, series `tnc-breakdown`):
   lede (điều quan trọng nhất của tháng) · 3–4 H2 "chuyển động" (mỗi H2: dữ kiện có link bài TNC gốc + nguồn ngoài, rồi **Bài học:**) ·
   H2 "Dự đoán" (bảng: dự đoán, mức tin cậy cao/trung bình/thấp, kiểm chứng bằng gì, mốc) · H2 "Góc nhìn TNC".
   Tách rõ dữ kiện (có link) / nhận định / dự đoán. Không suy diễn quá dữ liệu, không lời khuyên đầu tư.
3. **Sổ dự đoán** `data/insights/forecasts.json`: thêm dự đoán mới (id, made, source slug, text, confidence, check_by, how, result=null).
   Dự đoán nào đến mốc → chấm `result` (`dung` | `sai` | `chua-ro`, kèm `evidence` link) và đưa vào bài tháng đó mục "Chấm điểm dự đoán".
   Không sửa nội dung dự đoán đã đăng.
4. Quý (số tháng 1, 4, 7, 10): bài mang tên "Triển vọng quý …" thay vì "Nhịp thị trường", thêm bảng chấm điểm toàn bộ dự đoán đến hạn.
5. Ảnh bìa: theo PLAYBOOK §6; bài tổng hợp nhiều chủ thể → ảnh của chủ thể nổi bật nhất tháng (MV chính thức) hoặc ảnh TNC.
6. lint → make_sql | db.py -x → verify_live → đề cử FB (prio 2) → commit `data/insights/*` (PR + squash merge) →
   runlog `--job insights --minutes <phút>`.

## Biểu đồ hoạt ảnh (từ 15/12/2026)

Bài Insights nên có 2–5 biểu đồ, mỗi biểu đồ là một đoạn riêng trong thân bài (JSON 1 dòng, không có dòng trống):

```
```chart-json
{"type":"stats|stack|bars|donut|forecasts","kicker":"…","title":"…","note":"Dữ liệu: …", ...}
```
```

- `stats`: `items:[{value,suffix,label,decimals}]` · `stack`: `segments:[{value,label,color}]` (tổng 100) ·
  `bars`: `items:[{label,value,highlight}]` · `donut`: `value,label` · `forecasts`: `items:[{text,confidence:cao|trung-binh|thap,check,status:dung|sai|mot-phan}]`.
- CHỈ dùng số đã có link nguồn trong bài; `note` ghi đơn vị công bố dữ liệu. Số bài TNC theo chủ đề phải ghi "phân loại tự động theo từ khóa".
- Lint và đếm từ bỏ qua khối biểu đồ, nên phần chữ vẫn phải đủ 1.500 từ.
- Mẫu: bài `nhac-viet-2026-sau-chuyen-dong-bay-du-doan-2027`.
