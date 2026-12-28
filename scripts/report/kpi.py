#!/usr/bin/env python3
"""Đo bộ KPI toàn tạp chí (data/kpi/targets.json, định nghĩa: docs/ops/KPI.md).

  python3 scripts/report/kpi.py                 → JSON {period, phase, kpis:[{key,label,value,target,ok,owner}]}
  python3 scripts/report/kpi.py --md            → bảng markdown gọn (dán vào báo cáo)
  python3 scripts/report/kpi.py --sql | python3 scripts/newsdesk/db.py -x
                                                → lưu chart_snapshots source 'kpi_weekly', period_end = hôm nay
  --no-fb / --no-cf : bỏ phần Facebook / Cloudflare (thiếu token hoặc bị giới hạn tốc độ)

Cửa sổ đo: 7 ngày gần nhất (giờ VN). Không đoán: thiếu dữ liệu → value null, ok null.
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VN = dt.timezone(dt.timedelta(hours=7))
DESK_JOBS = ("desk-", "news-", "brief")


def run(cmd, timeout=600):
    try:
        out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout).stdout
        return out
    except Exception:
        return ""


def db_rows(sql):
    out = run([sys.executable, "scripts/newsdesk/db.py", "-q", sql, "--max", "100000"], 120)
    return [json.loads(l) for l in out.splitlines() if l.startswith("{")]


def cloudflare(days=7):
    cfg = json.load(open(os.path.join(ROOT, "data/report/config.json")))
    end = dt.datetime.utcnow().date()
    start = end - dt.timedelta(days=days - 1)
    flt = {"AND": [{"date_geq": str(start)}, {"date_leq": str(end)}, {"siteTag": cfg["cloudflare_site_tag"]}]}
    q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
      total: rumPageloadEventsAdaptiveGroups(filter:$f,limit:1){count sum{visits}}
      pages: rumPageloadEventsAdaptiveGroups(filter:$f,limit:500,orderBy:[count_DESC]){count dimensions{requestPath}}
      refs: rumPageloadEventsAdaptiveGroups(filter:$f,limit:50,orderBy:[count_DESC]){count sum{visits} dimensions{refererHost}}
      countries: rumPageloadEventsAdaptiveGroups(filter:$f,limit:30,orderBy:[count_DESC]){count sum{visits} dimensions{countryName}}
      refcountry: rumPageloadEventsAdaptiveGroups(filter:$f,limit:200,orderBy:[count_DESC]){count sum{visits} dimensions{refererHost countryName}}
    }}}"""
    body = json.dumps({"query": q, "variables": {"a": cfg["cloudflare_account_id"], "f": flt}}).encode()
    for attempt in range(4):
        req = urllib.request.Request("https://api.cloudflare.com/client/v4/graphql", data=body,
                                     headers={"Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:  # noqa: BLE001
            r = {"errors": [{"message": str(e)}]}
        if not r.get("errors"):
            return r["data"]["viewer"]["accounts"][0]
        if "971" in json.dumps(r["errors"]) and attempt < 3:
            time.sleep(25)
            continue
        return {"error": r["errors"]}
    return {"error": "throttled"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", action="store_true")
    ap.add_argument("--sql", action="store_true")
    ap.add_argument("--no-fb", action="store_true")
    ap.add_argument("--no-cf", action="store_true")
    a = ap.parse_args()

    T = json.load(open(os.path.join(ROOT, "data/kpi/targets.json")))
    today = dt.datetime.now(VN).date()
    phase = "target_m1" if today <= dt.date.fromisoformat(T["phases"]["thang-1"]) else "target_q1"
    v, notes = {}, []

    # Sản lượng — audit_week (không kiểm trang thật cho nhanh)
    try:
        au = json.loads(run([sys.executable, "scripts/newsdesk/audit_week.py", "--days", "7", "--no-live"], 900))
        sc = au["score"]
        v["articles_week"] = sc["articles"]
        v["vn_share_pct"] = sc.get("vn_share_pct")
        bt = sc.get("by_type", {})
        v["deep_week"] = sum(n for t, n in bt.items() if t in ("phan-tich", "chuyen-sau") or t.startswith("review"))
    except Exception as e:  # noqa: BLE001
        notes.append(f"audit_week lỗi: {e}")

    # Chất lượng — sổ đính chính + runlog
    rows = db_rows("select e from chart_snapshots c cross join lateral jsonb_array_elements(c.rows->'items') e "
                   "where c.source='corrections_log' and c.period_end > current_date - 7")
    v["late_corrections"] = sum(1 for r in rows if (r.get("e") or {}).get("late"))
    rows = db_rows("select x->>'job' job, x->>'status' st from chart_snapshots c cross join lateral "
                   "jsonb_array_elements(c.rows->'runs') x where c.source='ops_runlog' and c.period_end > current_date - 7")
    v["dropped_runs_week"] = sum(1 for r in rows if (r.get("job") or "").startswith(DESK_JOBS)
                                 and r.get("st") in ("partial", "skipped", "failed"))

    # Phê bình (bàn R, 19/12/2026) — bảng reviews
    rv = db_rows("select json_build_object('score', r.score, 'used', jsonb_array_length(coalesce(r.extra->'rubric_used','[]'::jsonb)), "
                 "'vn', exists(select 1 from article_tags at join tags t on t.id=at.tag_id where at.article_id=a.id and t.slug='quoc-te'), "
                 "'d', extract(epoch from now()-a.published_at)/86400, 'new', a.published_at >= '2026-12-18 17:00+00', 'cat', (select slug from categories where id=a.category_id)) x from reviews r join articles a on a.id=r.article_id "
                 "where a.status='published' and a.deleted_at is null and a.published_at > now() - interval '30 days'")
    rv = [r.get("x") or r for r in rv]
    wk = [r for r in rv if (r.get("d") or 99) <= 7]
    v["reviews_week"] = len(wk)
    v["reviews_formats_30d"] = len({r.get("cat") for r in rv if (r.get("cat") or "").startswith("danh-gia-") and r.get("cat") != "danh-gia-dac-biet"})
    wk_new = [r for r in wk if r.get("new")]  # review trước khi có bàn R (19/12/2026) không tính rubric
    wk_new = [r for r in wk_new if r.get("score") is not None or (r.get("used") or 0) > 0]  # định dạng không chấm điểm không tính
    v["reviews_rubric_pct"] = round(100 * sum(1 for r in wk_new if (r.get("used") or 0) >= 3) / len(wk_new)) if wk_new else None
    v["reviews_vn_pct"] = round(100 * sum(1 for r in rv if not r.get("vn")) / len(rv)) if rv else None
    _sc = sorted(float(r["score"]) for r in rv if r.get("score") is not None)
    v["reviews_median"] = (_sc[len(_sc) // 2] if len(_sc) % 2 else round((_sc[len(_sc) // 2 - 1] + _sc[len(_sc) // 2]) / 2, 2)) if _sc else None
    q9 = db_rows("select x from chart_snapshots c cross join lateral jsonb_array_elements(c.rows->'violations') x "
                 "where c.source='qa_violations' and c.period_end > current_date - 7 and x->>'code'='Q9'")
    v["reviews_qa_week"] = len(q9)

    # Độc giả web — Cloudflare Web Analytics 7 ngày
    if not a.no_cf:
        cf = cloudflare()
        if "error" in cf:
            notes.append(f"Cloudflare: {json.dumps(cf['error'], ensure_ascii=False)[:160]}")
        else:
            tot = (cf.get("total") or [{}])[0]
            visits = (tot.get("sum") or {}).get("visits") or 0
            pv = tot.get("count") or 0
            v["visits_day_avg7"] = round(visits / 7, 1)
            v["pages_per_visit"] = round(pv / visits, 2) if visits else None
            # Tách lượt Việt Nam / nước ngoài (họp 17/12/2026: 40–55% lượt từ US/SE/IE nghi là máy quét của Meta).
            vn_visits = sum((r.get("sum") or {}).get("visits") or r["count"] for r in cf.get("countries", [])
                            if (r["dimensions"]["countryName"] or "") in ("VN", "Vietnam", "Viet Nam"))
            if cf.get("countries"):
                v["visits_vn_day_avg7"] = round(vn_visits / 7, 1)
                v["foreign_share_pct"] = round(100 * (visits - vn_visits) / visits) if visits else None
                notes.append(f"Lượt truy cập Việt Nam TB/ngày: {v['visits_vn_day_avg7']} · nước ngoài {v['foreign_share_pct']}% "
                             "(đánh giá tăng trưởng thật bằng lượt Việt Nam)")
            v["google_visits_week"] = sum((r.get("sum") or {}).get("visits") or r["count"] for r in cf.get("refs", [])
                                          if "google." in (r["dimensions"]["refererHost"] or ""))
            # Lượt bấm link về site từ Facebook = lượt truy cập có referer *facebook.com (Cloudflare) —
            # chính xác hơn post_clicks của Graph API (luôn trả 0 với post dạng link, kiểm 14/12/2026).
            v["fb_clicks_week"] = sum((r.get("sum") or {}).get("visits") or r["count"] for r in cf.get("refs", [])
                                      if "facebook." in (r["dimensions"]["refererHost"] or ""))
            # 28/12/2026 (raise 1228-R-bc75): lượt Facebook từ Việt Nam — số tổng lẫn máy quét US/SE/IE của Meta.
            if cf.get("refcountry"):
                v["fb_clicks_vn_week"] = sum((r.get("sum") or {}).get("visits") or r["count"] for r in cf["refcountry"]
                                             if "facebook." in (r["dimensions"]["refererHost"] or "")
                                             and (r["dimensions"]["countryName"] or "") in ("VN", "Vietnam", "Viet Nam"))
                notes.append(f"Lượt Facebook về site: {v['fb_clicks_week']} tổng · {v['fb_clicks_vn_week']} từ Việt Nam "
                             "(đánh giá thật bằng số Việt Nam)")
            v["bxh_views_week"] = sum(r["count"] for r in cf.get("pages", [])
                                      if "bxh" in r["dimensions"]["requestPath"]
                                      or "tnc-selects" in r["dimensions"]["requestPath"])

    # Facebook — fb_post.py --stats (token do proxy gắn)
    if not a.no_fb:
        try:
            st = json.loads(run([sys.executable, "scripts/social/fb_post.py", "--stats", "--days", "7"], 300))
            posts = st.get("posts") or []
            v["fb_followers"] = st.get("followers")
            if posts:
                v["fb_views_per_post"] = round(sum(p.get("views") or 0 for p in posts) / len(posts), 1)
                v.setdefault("fb_clicks_week", sum(p.get("clicks") or 0 for p in posts))
        except Exception as e:  # noqa: BLE001
            notes.append(f"Facebook: {e}")

    out = []
    for k in T["kpis"]:
        val, tgt = v.get(k["key"]), k[phase]
        ok = None
        if val is not None:
            if k["dir"] == "range":
                ok = tgt[0] <= val <= tgt[1]
            elif k["dir"] == "min":
                ok = val >= tgt
            else:
                ok = val <= tgt
        out.append({"key": k["key"], "group": k["group"], "label": k["label"], "value": val, "target": tgt,
                    "baseline": k["baseline"], "ok": ok, "owner": k["owner"]})
    res = {"period_end": str(today), "phase": "tháng 1" if phase == "target_m1" else "quý I",
           "met": sum(1 for o in out if o["ok"]), "measured": sum(1 for o in out if o["ok"] is not None),
           "kpis": out, "notes": notes}

    if a.sql:
        payload = json.dumps(res, ensure_ascii=False).replace("$kp$", "")
        print(f"insert into public.chart_snapshots(source, period_end, rows) values ('kpi_weekly', '{today}', $kp${payload}$kp$::jsonb)\n"
              "on conflict (source, period_end) do update set rows = excluded.rows, fetched_at = now();")
    elif a.md:
        print(f"KPI {res['phase']} — đạt {res['met']}/{res['measured']} (7 ngày đến {today})")
        print("| Chỉ số | Hiện tại | Mục tiêu | |")
        print("|---|---|---|---|")
        for o in out:
            t = f"{o['target'][0]}–{o['target'][1]}" if isinstance(o["target"], list) else o["target"]
            mark = "—" if o["ok"] is None else ("✅" if o["ok"] else "⚠️")
            print(f"| {o['label']} | {'chưa có dữ liệu' if o['value'] is None else o['value']} | {t} | {mark} |")
        for n in notes:
            print(f"- {n}")
    else:
        print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
