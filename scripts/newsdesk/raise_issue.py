#!/usr/bin/env python3
"""BÁO BẤT CẬP / ĐỀ XUẤT HỌP lên Chủ nhiệm (Chủ nhiệm cho phép 17/12/2026: "các ban có quyền raise và đề xuất
cuộc họp tại phiên chính"). Mọi ban, mọi lượt đều được dùng — khi quy tắc/công cụ/lịch cản trở công việc,
khi bị giao việc trái chuẩn, hoặc khi vấn đề vượt quyền của ban.

  python3 scripts/newsdesk/raise_issue.py --desk A --issue "<bất cập, có bằng chứng: runlog/ngày/số liệu>" \
      --proposal "<phương án, ai làm, chi phí đơn vị/tuần>" [--meeting] [--urgent] | python3 scripts/newsdesk/db.py -x
--meeting = đề xuất Chủ nhiệm triệu tập họp toà soạn (docs/ops/HOP-toa-soan.md). --urgent = cần Chủ nhiệm biết trong ngày.
Lưu chart_snapshots source 'raised_issues' (rows.items). Thư ký tòa soạn (bảo trì 21:53, phiên chính) chuyển cho Chủ nhiệm
mỗi tối; mục --urgent: nếu phiên có công cụ fire_trigger thì gọi thêm trigger "TNC · Báo Chủ nhiệm" (docs/ops/desks/README.md §6).
Không dùng để than phiền chung chung: phải có bằng chứng + phương án.
"""
import argparse, datetime as dt, json, secrets
ap = argparse.ArgumentParser()
ap.add_argument("--desk", required=True)
ap.add_argument("--issue", required=True)
ap.add_argument("--proposal", required=True)
ap.add_argument("--meeting", action="store_true")
ap.add_argument("--urgent", action="store_true")
a = ap.parse_args()
now = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
item = {"id": now.strftime("%m%d") + "-R-" + secrets.token_hex(2), "desk": a.desk, "issue": a.issue, "proposal": a.proposal,
        "meeting": a.meeting, "urgent": a.urgent, "status": "open", "at": now.strftime("%Y-%m-%d %H:%M")}
p = json.dumps({"items": [item]}, ensure_ascii=False).replace("$ri$", "")
print(f"""insert into public.chart_snapshots(source, period_end, rows) values ('raised_issues', '{now.date()}', $ri${p}$ri$::jsonb)
on conflict (source, period_end) do update set rows = jsonb_set(chart_snapshots.rows, '{{items}}',
  coalesce(chart_snapshots.rows->'items','[]'::jsonb) || (excluded.rows->'items')), fetched_at = now();""")
