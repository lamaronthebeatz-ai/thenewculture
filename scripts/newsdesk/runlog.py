#!/usr/bin/env python3
"""Sinh SQL ghi 1 lượt chạy tự động vào nhật ký vận hành (chart_snapshots,
source='ops_runlog', period_end = ngày VN, rows.runs = mảng các lượt).

Dùng:
  python3 scripts/newsdesk/runlog.py --job news-sang --status ok \
      --published slug1,slug2 --metric words=2410 --metric lint_warn=3 \
      --issue "Wikimedia 429 khi tìm ảnh" --lesson "…" --minutes 38 --tier A,B --image mv --image do-hoa
→ in 1 câu SQL (dán vào execute_sql). job: brief | news-sang | news-chieu | bxh-tuan |
  bxh-thang | report | review-tuan.  status: ok | partial | skipped | failed.
'issue' = sự cố gặp phải; 'lesson' = điều nên làm khác lần sau (rà soát tuần sẽ
tổng hợp và đưa vào docs/ops/PLAYBOOK.md).
"""
import argparse
import datetime as dt
import json

ap = argparse.ArgumentParser()
ap.add_argument("--job", required=True)
ap.add_argument("--status", required=True, choices=["ok", "partial", "skipped", "failed"])
ap.add_argument("--published", default="")
ap.add_argument("--metric", action="append", default=[])
ap.add_argument("--issue", action="append", default=[])
ap.add_argument("--lesson", action="append", default=[])
ap.add_argument("--minutes", type=float, required=True,
                help="BẮT BUỘC (họp 17/12/2026): số phút từ lúc bắt đầu lượt — thiếu thì không ghi được runlog")
ap.add_argument("--tier", default="", help="bậc nguồn chính của bài đã đăng, vd 'A' hoặc 'A,B,B' (bàn viết bài bắt buộc)")
ap.add_argument("--image", action="append", default=[],
                help="bậc ảnh bìa đã dùng: mv|chinh-chu|openverse|commons|minh-hoa|do-hoa (mỗi bài 1 lần)")
a = ap.parse_args()

vn = dt.timezone(dt.timedelta(hours=7))
now = dt.datetime.now(vn)
metrics = {}
for m in a.metric:
    k, _, v = m.partition("=")
    try:
        v = float(v) if "." in v else int(v)
    except ValueError:
        pass
    metrics[k] = v
run = {"job": a.job, "status": a.status, "at": now.strftime("%Y-%m-%dT%H:%M%z"),
       "published": [s for s in a.published.split(",") if s], "metrics": metrics,
       "issues": a.issue, "lessons": a.lesson}
run["minutes"] = a.minutes
if a.tier:
    run["tier"] = a.tier
if a.image:
    run["image"] = a.image
WRITING = ("desk-a", "desk-b", "desk-c", "desk-d", "desk-e", "desk-r", "brief", "insights")
if a.job in WRITING and run["published"] and not a.tier:
    import sys
    print("CẢNH BÁO QA: bàn viết bài phải ghi --tier (bậc nguồn A/B/C) — Ban Chuẩn mực sẽ ghi vi phạm", file=sys.stderr)
payload = json.dumps({"runs": [run]}, ensure_ascii=False).replace("$rl$", "")
print(f"""insert into public.chart_snapshots(source, period_end, rows) values ('ops_runlog', '{now.date()}', $rl${payload}$rl$::jsonb)
on conflict (source, period_end) do update set rows = jsonb_set(chart_snapshots.rows, '{{runs}}',
  coalesce(chart_snapshots.rows->'runs','[]'::jsonb) || (excluded.rows->'runs')), fetched_at = now();""")
