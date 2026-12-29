#!/usr/bin/env python3
"""Phiếu giao việc của Tổng biên tập (chart_snapshots source='desk_assignments',
period_end = ngày VN, rows.items = mảng phiếu). In ra SQL để pipe vào db.py.

Tổng biên tập giao:
  python3 scripts/newsdesk/assign.py add --desk A --topic "…" --angle "…" --why "…" \
      --source https://… --prio 1 --slot 14:40 | python3 scripts/newsdesk/db.py -x
Ban xem phiếu của mình (phiếu mở, 2 ngày gần nhất):
  python3 scripts/newsdesk/assign.py list --desk A   (in câu SELECT → db.py -q "$(…)")
Ban nhận / xong / trả phiếu:
  python3 scripts/newsdesk/assign.py take --id <id> --slug <slug> | python3 scripts/newsdesk/db.py -x
  python3 scripts/newsdesk/assign.py done --id <id> --slug <slug> | …
  python3 scripts/newsdesk/assign.py drop --id <id> --reason "không đủ nguồn" | …
desk: A | B | C | D | E | BXH.  prio: 1 = phải làm, 2 = nên làm, 3 = nếu còn thời gian.

Hạn phiếu (họp 17/12/2026): mỗi phiếu có hạn 72 giờ (`due`, đổi bằng --hours). Tin chưa có nguồn chính chủ:
  python3 scripts/newsdesk/assign.py wait --id <id> --reason "chờ BTC công bố ngày" | db.py -x   → "chờ nguồn", vẫn tính hạn
Tổng biên tập mỗi lượt xem phiếu quá hạn và PHẢI đóng (drop) hoặc giao lại (add mới):
  python3 scripts/newsdesk/db.py -q "$(python3 scripts/newsdesk/assign.py list --overdue)"
`add` tự dò trùng đề tài 30 ngày (--subject "<tên nghệ sĩ/sự kiện>", mặc định = topic): trùng → không tạo phiếu,
in slug bài đã có (thêm --force nếu chắc chắn có diễn biến mới, ghi góc mới trong --angle).

Phòng Marketing ĐỀ XUẤT đề tài (chưa thành phiếu, các ban không thấy):
  python3 scripts/newsdesk/assign.py add --propose --by mkt --desk A --topic "…" --why "<số liệu tìm kiếm/xu hướng>" … | db.py -x
Tổng biên tập xem & quyết:
  python3 scripts/newsdesk/db.py -q "$(python3 scripts/newsdesk/assign.py list --proposed)"
  python3 scripts/newsdesk/assign.py approve --id <id> [--prio 1|2|3] | db.py -x   → thành phiếu "open"
  python3 scripts/newsdesk/assign.py reject --id <id> --reason "…" | db.py -x
"""
import argparse
import datetime as dt
import json
import secrets

vn = dt.timezone(dt.timedelta(hours=7))
now = dt.datetime.now(vn)

ap = argparse.ArgumentParser()
sub = ap.add_subparsers(dest="cmd", required=True)
p = sub.add_parser("add")
p.add_argument("--desk", required=True, choices=["A", "B", "C", "D", "E", "R", "CC", "BXH", "TBT"])
p.add_argument("--topic", required=True)
p.add_argument("--angle", default="")
p.add_argument("--why", default="")
p.add_argument("--source", action="append", default=[])
p.add_argument("--prio", type=int, default=2, choices=[1, 2, 3])
p.add_argument("--slot", default="", help="lượt nên làm, vd 14:40 hoặc T3")
p.add_argument("--propose", action="store_true", help="đề xuất (status proposed) — chờ Tổng biên tập duyệt")
p.add_argument("--by", default="tbt")
p.add_argument("--hours", type=int, default=72, help="hạn phiếu (giờ)")
p.add_argument("--subject", default="", help="chủ thể để dò trùng (mặc định: topic)")
p.add_argument("--force", action="store_true", help="bỏ qua dò trùng (có diễn biến mới)")
p = sub.add_parser("list")
p.add_argument("--desk", default="")
p.add_argument("--all", action="store_true", help="kể cả phiếu đã xong/trả")
p.add_argument("--proposed", action="store_true", help="chỉ các đề xuất chờ duyệt")
p.add_argument("--overdue", action="store_true", help="phiếu open/taken/waiting đã quá hạn (TBT xử lý)")
for name in ("take", "done", "drop", "approve", "reject", "wait"):
    p = sub.add_parser(name)
    p.add_argument("--id", required=True)
    p.add_argument("--slug", default="")
    p.add_argument("--reason", default="")
    p.add_argument("--prio", type=int, choices=[1, 2, 3])
a = ap.parse_args()


def q(s):
    return s.replace("'", "''")


if a.cmd == "add":
    if not a.force and not a.propose:
        import os, sys
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import common  # noqa: E402
        try:
            d = common.find_dupes(a.subject or a.topic, 30)
        except Exception:  # noqa: BLE001
            d = []
        if d:
            sys.exit("TRÙNG ĐỀ TÀI (30 ngày): " + ", ".join(f"{s} [{n}]" for n, s in d)
                     + " — không tạo phiếu. Có diễn biến mới → thêm --force và ghi góc mới trong --angle.")
    item = {"id": now.strftime("%m%d") + "-" + a.desk + "-" + secrets.token_hex(2),
            "desk": a.desk, "topic": a.topic, "angle": a.angle, "why": a.why,
            "sources": a.source, "prio": a.prio, "slot": a.slot, "status": "proposed" if a.propose else "open",
            "by": a.by, "at": now.strftime("%H:%M"),
            "due": (now + dt.timedelta(hours=a.hours)).strftime("%Y-%m-%d %H:%M")}
    payload = json.dumps({"items": [item]}, ensure_ascii=False).replace("$as$", "")
    print(f"""insert into public.chart_snapshots(source, period_end, rows) values ('desk_assignments', '{now.date()}', $as${payload}$as$::jsonb)
on conflict (source, period_end) do update set rows = jsonb_set(chart_snapshots.rows, '{{items}}',
  coalesce(chart_snapshots.rows->'items','[]'::jsonb) || (excluded.rows->'items')), fetched_at = now();""")
elif a.cmd == "list":
    cond = " and e->>'status' = 'proposed'" if a.proposed else ("" if a.all else " and e->>'status' in ('open','taken','waiting')")
    if a.overdue:
        cond = (" and e->>'status' in ('open','taken','waiting') and coalesce(e->>'due', to_char(c.period_end + 3, 'YYYY-MM-DD')||' 23:59')"
                " < to_char(now() at time zone 'Asia/Ho_Chi_Minh', 'YYYY-MM-DD HH24:MI')")
    if a.desk:
        cond += f" and e->>'desk' = '{q(a.desk)}'"
    print("select c.period_end, e->>'id' id, e->>'desk' desk, e->>'prio' prio, e->>'slot' slot, e->>'status' status, "
          "e->>'due' due, e->>'topic' topic, e->>'angle' angle, e->>'why' why, e->'sources' sources, e->>'slug' slug "
          "from chart_snapshots c cross join lateral jsonb_array_elements(c.rows->'items') e "
          f"where c.source='desk_assignments' and c.period_end >= current_date - {14 if a.overdue else 3}{cond} "
          "order by c.period_end, (e->>'prio')::int")
else:
    status = {"take": "taken", "done": "done", "drop": "dropped", "approve": "open", "reject": "rejected",
              "wait": "waiting"}[a.cmd]
    patch = {"status": status, "updated": now.strftime("%Y-%m-%d %H:%M")}
    if a.cmd == "approve":
        patch["approved_by"] = "tbt"
    if a.prio:
        patch["prio"] = a.prio
    if a.slug:
        patch["slug"] = a.slug
    if a.reason:
        patch["reason"] = a.reason
    pj = json.dumps(patch, ensure_ascii=False).replace("$as$", "")
    print(f"""update public.chart_snapshots c set rows = jsonb_set(c.rows, '{{items}}',
  (select jsonb_agg(case when e->>'id' = '{q(a.id)}' then e || $as${pj}$as$::jsonb else e end)
   from jsonb_array_elements(c.rows->'items') e)), fetched_at = now()
where c.source = 'desk_assignments' and c.period_end >= current_date - 14
  and c.rows->'items' @> '[{{"id":"{q(a.id)}"}}]';""")
