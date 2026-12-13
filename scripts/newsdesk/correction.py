#!/usr/bin/env python3
"""Ghi đính chính công khai cho 1 bài: thêm dòng in nghiêng cuối bài và ghi sổ
đính chính (chart_snapshots source='corrections_log', period_end = ngày VN).
Phần sửa nội dung sai trong thân bài làm TRƯỚC (UPDATE articles … replace(body, …)).

  python3 scripts/newsdesk/correction.py --slug <slug> --note "tên album là X, không phải Y" \
      --severity minor|major [--by tbt] [--kind dinh-chinh|cap-nhat] | python3 scripts/newsdesk/db.py -x

kind dinh-chinh (mặc định) = sửa sai sự thật → "*Đính chính dd/mm/yyyy: …*".
kind cap-nhat = bổ sung diễn biến mới, không phải lỗi → "*Cập nhật dd/mm/yyyy: …*" (vẫn ghi sổ).
severity major = sai người, sai tin qua đời, cáo buộc sai, sai số liệu ở tít → phải báo
Chủ nhiệm ngay và đính chính cả trên Facebook nếu bài đã lên Facebook.
"""
import argparse
import datetime as dt
import json

ap = argparse.ArgumentParser()
ap.add_argument("--slug", required=True)
ap.add_argument("--note", required=True)
ap.add_argument("--severity", default="minor", choices=["minor", "major"])
ap.add_argument("--kind", default="dinh-chinh", choices=["dinh-chinh", "cap-nhat"])
ap.add_argument("--by", default="tbt")
ap.add_argument("--late", action="store_true", help="đính chính sau hơn 24 giờ kể từ khi phát hiện (KPI late_corrections)")
a = ap.parse_args()

vn = dt.timezone(dt.timedelta(hours=7))
now = dt.datetime.now(vn)
label = "Đính chính" if a.kind == "dinh-chinh" else "Cập nhật"
line = f"*{label} {now.strftime('%d/%m/%Y')}: {a.note.strip().rstrip('.')}.*"
slug = a.slug.replace("'", "''")
entry = {"slug": a.slug, "at": now.strftime("%Y-%m-%dT%H:%M%z"), "kind": a.kind,
         "severity": a.severity, "note": a.note, "by": a.by, "late": a.late}
payload = json.dumps({"items": [entry]}, ensure_ascii=False).replace("$cr$", "")
body_line = line.replace("$cr$", "")
print(f"""update public.articles set body = rtrim(body) || E'\\n\\n' || $cr${body_line}$cr$, updated_at = now()
where slug = '{slug}' and deleted_at is null and position($cr${body_line}$cr$ in body) = 0;
insert into public.chart_snapshots(source, period_end, rows) values ('corrections_log', '{now.date()}', $cr${payload}$cr$::jsonb)
on conflict (source, period_end) do update set rows = jsonb_set(chart_snapshots.rows, '{{items}}',
  coalesce(chart_snapshots.rows->'items','[]'::jsonb) || (excluded.rows->'items')), fetched_at = now();""")
