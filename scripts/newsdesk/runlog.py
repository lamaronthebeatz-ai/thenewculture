#!/usr/bin/env python3
"""Sinh SQL ghi 1 lượt chạy tự động vào nhật ký vận hành (chart_snapshots,
source='ops_runlog', period_end = ngày VN, rows.runs = mảng các lượt).

Dùng:
  python3 scripts/newsdesk/runlog.py --job news-sang --status ok \
      --published slug1,slug2 --metric words=2410 --metric lint_warn=3 \
      --issue "Wikimedia 429 khi tìm ảnh" --lesson "…" --minutes 38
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
ap.add_argument("--minutes", type=float)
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
if a.minutes is not None:
    run["minutes"] = a.minutes
else:
    import sys
    print("CẢNH BÁO: thiếu --minutes (bắt buộc cho ngân sách token, docs/ops/BUDGET.md)", file=sys.stderr)
payload = json.dumps({"runs": [run]}, ensure_ascii=False).replace("$rl$", "")
print(f"""insert into public.chart_snapshots(source, period_end, rows) values ('ops_runlog', '{now.date()}', $rl${payload}$rl$::jsonb)
on conflict (source, period_end) do update set rows = jsonb_set(chart_snapshots.rows, '{{runs}}',
  coalesce(chart_snapshots.rows->'runs','[]'::jsonb) || (excluded.rows->'runs')), fetched_at = now();""")
