#!/usr/bin/env python3
"""Ngân sách token hằng tuần (docs/ops/BUDGET.md, data/budget/allocation.json).

  python3 scripts/report/budget.py --record 22 [--session 16] [--at "2026-12-15 11:39"] | python3 scripts/newsdesk/db.py -x
      → ghi 1 lần đọc mục "Giới hạn hằng tuần" (Chủ nhiệm gửi ảnh Settings › Usage)
  python3 scripts/report/budget.py --status            → JSON: tuần, % thời gian đã qua, % đã dùng (lần đọc mới nhất),
                                                          dự báo cuối tuần, trạng thái ok/canh-bao/tiet-kiem, chia phút theo khoản
  python3 scripts/report/budget.py --set-mode tiet-kiem|binh-thuong | python3 scripts/newsdesk/db.py -x
Dữ liệu: chart_snapshots source 'token_budget', period_end = ngày bắt đầu tuần (Chủ nhật).
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VN = dt.timezone(dt.timedelta(hours=7))
CFG = json.load(open(os.path.join(ROOT, "data/budget/allocation.json"), encoding="utf-8"))


def week_start(now):
    r = CFG["week_reset"]
    d = now.replace(hour=r["hour"], minute=0, second=0, microsecond=0)
    d -= dt.timedelta(days=(now.weekday() - r["weekday"]) % 7)
    if d > now:
        d -= dt.timedelta(days=7)
    return d


def db_q(sql):
    out = subprocess.run([sys.executable, "scripts/newsdesk/db.py", "-q", sql, "--max", "100000"], cwd=ROOT,
                         capture_output=True, text=True, timeout=120).stdout
    return [json.loads(l) for l in out.splitlines() if l.startswith("{")]


def upsert(ws, patch_sql_rows):
    return (f"insert into public.chart_snapshots(source, period_end, rows) values ('token_budget', '{ws.date()}', $tb${patch_sql_rows}$tb$::jsonb)\n"
            "on conflict (source, period_end) do update set rows = chart_snapshots.rows || jsonb_build_object('readings', "
            "coalesce(chart_snapshots.rows->'readings','[]'::jsonb) || coalesce(excluded.rows->'readings','[]'::jsonb)) "
            "|| (excluded.rows - 'readings'), fetched_at = now();")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", type=float)
    ap.add_argument("--session", type=float)
    ap.add_argument("--at")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--set-mode", choices=["tiet-kiem", "binh-thuong"])
    a = ap.parse_args()
    now = dt.datetime.now(VN)
    if a.at:
        now = dt.datetime.strptime(a.at, "%Y-%m-%d %H:%M").replace(tzinfo=VN)
    ws = week_start(now)
    if a.record is not None:
        rd = {"at": now.strftime("%Y-%m-%d %H:%M"), "weekly_pct": a.record}
        if a.session is not None:
            rd["session_pct"] = a.session
        print(upsert(ws, json.dumps({"readings": [rd]}, ensure_ascii=False)))
        return
    if a.set_mode:
        print(upsert(ws, json.dumps({"mode": a.set_mode, "mode_at": now.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False)))
        return
    rows = db_q(f"select rows from chart_snapshots where source='token_budget' and period_end='{ws.date()}'")
    data = rows[0]["rows"] if rows else {}
    reads = sorted(data.get("readings", []), key=lambda r: r["at"])
    last = reads[-1] if reads else None
    res = {"week_start": ws.strftime("%Y-%m-%d %H:%M"), "mode": data.get("mode", "binh-thuong")}
    if last:
        t = dt.datetime.strptime(last["at"], "%Y-%m-%d %H:%M").replace(tzinfo=VN)
        elapsed = max(0.01, (t - ws).total_seconds() / (7 * 86400))
        proj = round(last["weekly_pct"] / elapsed, 1)
        th = CFG["thresholds"]
        before_fri = t < ws + dt.timedelta(days=5)
        status = "tiet-kiem" if (last["weekly_pct"] >= th["save_mode"] or proj >= 110) else \
                 ("canh-bao" if (before_fri and last["weekly_pct"] >= th["warn_before_friday"]) or proj >= 95 else "ok")
        res.update({"last_reading": last, "time_elapsed_pct": round(elapsed * 100, 1), "projected_week_pct": proj, "status": status})
    else:
        res.update({"last_reading": None, "status": "chua-co-so-lieu"})
    # Chia chi phí tương đối giữa các khoản theo số phút ghi trong runlog (tuần này)
    runs = db_q("select x->>'job' job, nullif(x->>'minutes','')::numeric m from chart_snapshots c cross join lateral "
                f"jsonb_array_elements(c.rows->'runs') x where c.source='ops_runlog' and c.period_end >= '{ws.date()}'")
    tot = sum(float(r["m"]) for r in runs if r.get("m")) or 0
    share = []
    for k in CFG["allocation"]:
        if not k["jobs"]:
            continue
        mins = sum(float(r["m"]) for r in runs if r.get("m") and r["job"] in k["jobs"])
        nruns = sum(1 for r in runs if r["job"] in k["jobs"])
        share.append({"key": k["key"], "label": k["label"], "units": k["units"], "runs": nruns, "minutes": mins,
                      "minutes_share_pct": round(100 * mins / tot, 1) if tot else None})
    res["by_department"] = share
    res["runs_missing_minutes"] = sum(1 for r in runs if not r.get("m"))
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
