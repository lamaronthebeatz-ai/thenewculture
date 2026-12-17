#!/usr/bin/env python3
"""Số liệu Google Search Console (họp tòa soạn 17/12/2026, phương án 11).
Edge Function `gsc-weekly` (Supabase) dùng khóa service account trong secret GSC_SERVICE_ACCOUNT_JSON (Chủ nhiệm đặt),
lấy 7 ngày gần nhất có dữ liệu (trễ 2 ngày) → chart_snapshots 'gsc_weekly'. Script này làm mới rồi in tóm tắt.

  python3 scripts/report/gsc.py            # tóm tắt: lượt bấm, hiển thị, CTR, vị trí, top truy vấn/trang, sitemap
  python3 scripts/report/gsc.py --json
"""
import argparse, json, os, subprocess, sys, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--json", action="store_true")
a = ap.parse_args()
try:
    r = json.load(urllib.request.urlopen(urllib.request.Request(
        "https://fbszztwnkyvvrrstpcmr.supabase.co/functions/v1/gsc-weekly", data=b"{}", method="POST"), timeout=90))
except Exception as e:  # noqa: BLE001
    r = {"ok": False, "error": str(e)}
if not r.get("ok"):
    print(f"Search Console: chưa có dữ liệu ({r.get('error')})"); sys.exit(1)
db = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "newsdesk", "db.py")
out = subprocess.run([sys.executable, db, "-q", "select rows from chart_snapshots where source='gsc_weekly' order by period_end desc limit 1"],
                     capture_output=True, text=True).stdout
rows = json.loads(next(l for l in out.splitlines() if l.startswith("{")))["rows"]
if a.json:
    print(json.dumps(rows, ensure_ascii=False, indent=1)); sys.exit()
t = rows["total"]
print(f"Search Console {rows['window'][0]}→{rows['window'][1]}: {t['clicks']} lượt bấm · {t['impressions']} hiển thị · CTR {t['ctr']}% · vị trí TB {t['position']}")
print("Top truy vấn: " + "; ".join(f"{q['keys'][0]} ({q['clicks']}/{q['impressions']})" for q in rows["queries"][:5]))
print("Top trang: " + "; ".join(f"{p['keys'][0].split('/')[-1] or '/'} ({p['clicks']})" for p in rows["pages"][:5]))
for s in rows.get("sitemaps", []):
    print(f"Sitemap {s['path']}: {s['submitted']} URL, lỗi {s['errors']}, cảnh báo {s['warnings']}")
