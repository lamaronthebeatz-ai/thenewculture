#!/usr/bin/env python3
"""Sinh câu SQL đăng bài từ 1 file spec JSON — thay cho việc tự ghép SQL mỗi lượt.

Dùng:
  python3 scripts/newsdesk/make_sql.py spec.json [spec2.json ...] > pub.sql
spec.json:
  {"slug": "...", "title": "...", "dek": "...", "body_file": "bai.md",  # "allow_dup_cover": true khi cố ý dùng lại ảnh bìa (mặc định chặn trùng 14 ngày)
   "type": "tin",                       # khung độ dài cho lint (common.LENGTH)
   "cover_image_url": "...", "cover_credit": "...",
   "category": "phat-hanh-moi", "series": "tnc-radar",
   "author": "tnc-newsdesk",            # tùy chọn — mặc định suy từ chuyên mục (xem DESK_AUTHORS)
   "tags": [["quoc-te","Quốc tế"], ["slayyyter","Slayyyter"]],
   "published_offset_minutes": 0,       # now() - N phút (để sắp thứ tự)
   "ranking_file": "ranking.json"}      # tùy chọn (bảng xếp hạng)
Trước khi in SQL: chạy lint_article (ERROR → dừng, mã 1), kiểm slug chưa tồn tại,
body/title/dek không chứa '$tnc$'. In ra stderr số từ, read_time, cảnh báo.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from lint_article import lint  # noqa: E402

# 28/12/2026 (Chủ nhiệm duyệt): mỗi ban một tài khoản tác giả. Spec có thể ghi "author": "<slug>";
# không ghi thì suy từ chuyên mục/series theo bảng dưới (docs/ops/desks/GIONG-VAN.md).
DESK_AUTHORS = ("tnc-newsdesk", "tnc-business", "tnc-data", "tnc-phe-binh", "tnc-charts", "tnc-editorial", "tnc-classic", "lamar")
CAT_AUTHOR = {
    "danh-gia": "tnc-phe-binh",
    "bang-xep-hang": "tnc-charts",
    "cong-nghiep-am-nhac": "tnc-business", "kinh-doanh-am-nhac": "tnc-business",
    "phan-tich": "tnc-data", "du-lieu-xu-huong": "tnc-data", "lich-su-am-nhac": "tnc-data",
    "kien-thuc-am-nhac": "tnc-data", "nghien-cuu": "tnc-data",
    "goc-nhin": "tnc-editorial",
}
SERIES_AUTHOR = {"tnc-reviews": "tnc-phe-binh", "tnc-records": "tnc-phe-binh", "tnc-tracks": "tnc-phe-binh",
                 "tnc-selects": "tnc-charts", "tnc-breakdown": "tnc-data", "tnc-editorial": "tnc-editorial"}


def pick_author(sp):
    a = sp.get("author")
    if a:
        if a not in DESK_AUTHORS:
            raise SystemExit(f"author '{a}' không hợp lệ — chọn 1 trong {DESK_AUTHORS}")
        return a
    cat = sp.get("category", "")
    if cat in CAT_AUTHOR:
        return CAT_AUTHOR[cat]
    if cat.startswith("danh-gia"):
        return "tnc-phe-binh"
    if cat == "classic-culture" or cat.startswith("cc-"):  # Ban Classic Culture (28/12/2026)
        return "tnc-classic"
    return SERIES_AUTHOR.get(sp.get("series", ""), "tnc-newsdesk")


def author_sql(slug):
    return f"(select id from public.authors where slug='{slug}' and deleted_at is null limit 1)"
D = "$tnc$"


def q(s):
    s = s or ""
    if D in s:
        raise SystemExit("chuỗi chứa $tnc$")
    return f"{D}{s}{D}"


def one(spec_path, existing):
    base = os.path.dirname(os.path.abspath(spec_path))
    sp = json.load(open(spec_path, encoding="utf-8"))
    body = open(os.path.join(base, sp["body_file"]), encoding="utf-8").read().strip() + "\n"
    slug = sp["slug"]
    if slug != common.slugify(slug) and not slug.startswith("tnc-selects"):
        print(f"[{slug}] CẢNH BÁO slug không chuẩn hoá (gợi ý: {common.slugify(slug)})", file=sys.stderr)
    if slug in existing:
        raise SystemExit(f"[{slug}] slug đã tồn tại")
    r = lint(body, sp.get("type", "tin"), sp["title"], sp.get("dek", ""), slug)
    print(f"[{slug}] {r['info']}", file=sys.stderr)
    for w in r["warnings"]:
        print(f"[{slug}]   WARN  {w}", file=sys.stderr)
    if not r["ok"]:
        for e in r["errors"]:
            print(f"[{slug}]   ERROR {e}", file=sys.stderr)
        raise SystemExit(f"[{slug}] lint lỗi — không sinh SQL")
    if not sp.get("cover_image_url") or not sp.get("cover_credit"):
        print(f"[{slug}]   WARN  thiếu ảnh bìa/credit", file=sys.stderr)
    else:  # QA Q5 (bảo trì 21/12/2026): chặn trùng ảnh bìa với bài 14 ngày gần nhất ngay khi đăng
        import datetime as _dt
        cu = sp["cover_image_url"].split("?")[0]
        since = (_dt.datetime.utcnow() - _dt.timedelta(days=14)).strftime("%Y-%m-%dT%H:%M:%S")
        try:
            dup = [r["slug"] for r in common.rest("articles", "select=slug,cover_image_url&deleted_at=is.null"
                   f"&published_at=gte.{since}&limit=300") if (r.get("cover_image_url") or "").split("?")[0] == cu]
        except Exception:  # noqa: BLE001
            dup = []
        if dup and not sp.get("allow_dup_cover"):
            raise SystemExit(f"[{slug}] ảnh bìa trùng {dup[0]} (14 ngày, QA Q5) — đổi ảnh (MV số 2/3, ảnh khác) "
                             "hoặc thêm \"allow_dup_cover\": true nếu có lý do biên tập")
    tags = sp.get("tags", [])
    if not 3 <= len(tags) <= 6:
        print(f"[{slug}]   WARN  {len(tags)} tag (chuẩn 3–6)", file=sys.stderr)
    au = pick_author(sp)
    print(f"[{slug}]   tác giả: {au}", file=sys.stderr)
    cat = f"(select id from public.categories where slug='{sp['category']}' and deleted_at is null limit 1)"
    ser = f"(select id from public.series where slug='{sp.get('series', 'tnc-radar')}' limit 1)"
    off = int(sp.get("published_offset_minutes", 0))
    pub = f"now() - interval '{off} minutes'" if off else "now()"
    cols = "slug,title,dek,body,cover_image_url,cover_credit,author_id,category_id,series_id,read_time_minutes,status,published_at"
    vals = (f"'{slug}',{q(sp['title'])},{q(sp.get('dek', ''))},{q(body)},"
            f"{q(sp.get('cover_image_url')) if sp.get('cover_image_url') else 'null'},"
            f"{q(sp.get('cover_credit')) if sp.get('cover_credit') else 'null'},"
            f"{author_sql(au)},{cat},{ser},{r['info']['read_time']},'published',{pub}")
    if sp.get("ranking_file"):
        rk = json.load(open(os.path.join(base, sp["ranking_file"]), encoding="utf-8"))
        cols += ",ranking"
        vals += f",{q(json.dumps(rk, ensure_ascii=False))}::jsonb"
    tv = ",".join(f"('{s}',{q(n)})" for s, n in tags)
    ts = ",".join(f"'{s}'" for s, _ in tags)
    sql = f"""with a as (insert into public.articles ({cols}) values ({vals}) returning id),
nt as (insert into public.tags(slug,name) select v.slug,v.name from (values {tv}) v(slug,name) where not exists (select 1 from public.tags x where x.slug=v.slug and x.deleted_at is null) returning id),
alltags as (select id from nt union select id from public.tags where slug in ({ts}) and deleted_at is null)
insert into public.article_tags(article_id,tag_id) select a.id, alltags.id from a, alltags returning article_id;"""
    if len(sql.encode()) > 30000:
        print(f"[{slug}]   WARN  SQL {len(sql.encode())//1024}KB > 30KB — chạy riêng câu này", file=sys.stderr)
    return sql


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    existing = common.published_slugs() | {r["slug"] for r in common.rest("articles", "select=slug&deleted_at=is.null")}
    os.environ["TNC_BATCH_SLUGS"] = ",".join(json.load(open(p, encoding="utf-8"))["slug"] for p in sys.argv[1:])
    print("\n".join(one(p, existing) for p in sys.argv[1:]))


if __name__ == "__main__":
    main()
