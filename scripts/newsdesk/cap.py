#!/usr/bin/env python3
"""Trần 55 bài/tuần (Chủ nhiệm nâng 45 → 55 ngày 28/12/2026) — MỘT cách đếm cho mọi bàn (rà soát tuần 20/12/2026: các bàn tự đếm lệch 45–54).

  python3 scripts/newsdesk/cap.py            # in JSON: n, trần, đạt trần?, hôm nay đã có bài Việt Nam?, việc được làm
  python3 scripts/newsdesk/cap.py --desk A   # thêm dòng quyết định cho bàn (D, E, R, BXH, brief, insights: miễn trần)

Đếm: bài published, chưa xoá, published_at trong 7 ngày (cửa sổ trượt), KHÔNG tính chuyên mục Reviews (`danh-gia%`) và review Classic Culture (`cc-review`).
Miễn trần bài scene (Chủ nhiệm duyệt 20/12/2026): bài gắn tag `underground` hoặc `indie` được trừ khỏi n, TỐI ĐA 5 bài/7 ngày.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db import run  # noqa: E402

CAP = 55
EXEMPT = {"D", "E", "R", "BXH", "BRIEF", "INSIGHTS"}
ap = argparse.ArgumentParser()
ap.add_argument("--desk", default="")
a = ap.parse_args()
q = """select json_build_object(
 'n', (select count(*) from articles a left join categories c on c.id=a.category_id
       where a.deleted_at is null and a.status='published' and a.published_at > now() - interval '7 days'
       and coalesce(c.slug,'') not like 'danh-gia%' and coalesce(c.slug,'')<>'cc-review'),
 'scene', (select count(distinct a.id) from articles a left join categories c on c.id=a.category_id
       join article_tags at on at.article_id=a.id join tags t on t.id=at.tag_id
       where t.slug in ('underground','indie') and a.deleted_at is null and a.status='published'
       and a.published_at > now() - interval '7 days' and coalesce(c.slug,'') not like 'danh-gia%' and coalesce(c.slug,'')<>'cc-review'),
 'vn_today', (select count(*) from articles a join article_tags at on at.article_id=a.id join tags t on t.id=at.tag_id
       where t.slug='viet-nam' and a.deleted_at is null and a.status='published'
       and (a.published_at at time zone 'Asia/Ho_Chi_Minh')::date = (now() at time zone 'Asia/Ho_Chi_Minh')::date)) x"""
r = run(q, True)
row = r[0] if isinstance(r, list) else r
row = row.get("x", row) if isinstance(row, dict) else row
SCENE_MAX = 5
raw, vn = int(row["n"]), int(row["vn_today"])
scene_exempt = min(SCENE_MAX, int(row["scene"]))
n = raw - scene_exempt
out = {"n": n, "raw": raw, "scene_exempt": scene_exempt, "cap": CAP, "at_cap": n >= CAP, "vn_today": vn}
d = a.desk.upper()
if d:
    if d in EXEMPT:
        out["decision"] = "miễn trần — làm bình thường"
    elif n < CAP:
        out["decision"] = f"dưới trần ({n}/{CAP}) — làm bình thường"
    else:
        out["decision"] = ("đạt trần — CHỈ làm phiếu Tổng biên tập (§2b)"
                           + ("" if vn else " + tối đa 1 bài Việt Nam (hôm nay chưa có)")
                           + f'; không có phiếu → runlog skipped --issue "đạt trần {CAP} bài/tuần (n={n}, cap.py)"')
print(json.dumps(out, ensure_ascii=False))
