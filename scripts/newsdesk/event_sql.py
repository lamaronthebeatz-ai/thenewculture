#!/usr/bin/env python3
"""Sinh SQL thêm/cập nhật buổi diễn vào Lịch diễn (bảng public.events) từ file JSON.

Dùng:
  python3 scripts/newsdesk/event_sql.py ev.json [ev2.json ...] > /tmp/ev.sql && python3 scripts/newsdesk/db.py -x -f /tmp/ev.sql
  python3 scripts/newsdesk/event_sql.py --check ev.json      # chỉ kiểm, không in SQL

ev.json (1 buổi diễn, hoặc danh sách):
  {"slug": "song-concert-cung-dien-kinh-my-dinh",          # tùy chọn — mặc định slug hoá title
   "title": "SONG CONCERT", "type": "Concert",             # Concert | Lễ hội | Countdown | Lễ trao giải | Hòa nhạc | Live show | Biểu diễn ngoài trời | Showcase
   "artists": ["Quốc Thiên", "GREY D"],
   "venue": "Cung Điền kinh Mỹ Đình", "city": "Hà Nội",
   "start": "2027-01-16 19:30", "end": null,               # giờ Việt Nam; "end" cho sự kiện nhiều ngày/qua đêm
   "time_tbc": false,                                      # true = chưa công bố giờ (start chỉ cần ngày)
   "summary": "1–2 câu", "description": "Markdown — BẮT BUỘC khi chưa có bài TNC",
   "price": "Từ 800.000 đồng", "tickets": [["Ticketbox", "https://ticketbox.vn/..."]],
   "article": "<slug bài TNC>",                            # tùy chọn
   "poster": "auto" | "https://..." | null,                # auto = lấy og:image trang bán vé đầu tiên
   "poster_credit": "Poster: Ban tổ chức (Ticketbox)",
   "source": "https://... (trang bán vé/ban tổ chức)", "status": "scheduled|sold_out|postponed|cancelled"}

Quy tắc (docs/ops/desks/LICH-DIEN.md): chỉ ghi dữ kiện có trên kênh chính thức (ban tổ chức, trang bán vé);
không đoán giờ — chưa có thì time_tbc; link vé chỉ kênh chính thức. Cập nhật theo slug (chạy lại = sửa).
"""
import json
import os
import re
import sys
import unicodedata
import urllib.request

D = "$ev$"
TYPES = {"Concert", "Lễ hội", "Countdown", "Lễ trao giải", "Hòa nhạc", "Live show", "Biểu diễn ngoài trời", "Showcase"}


def slugify(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:80]


def q(v):
    if v is None or v == "":
        return "null"
    v = str(v)
    if D in v:
        raise SystemExit("chuỗi chứa $ev$")
    return f"{D}{v}{D}"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TNC-newsroom"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.status, r.read(400000).decode("utf-8", "ignore")


def og_image(url):
    try:
        _, html = fetch(url)
    except Exception as e:  # noqa: BLE001
        print(f"  WARN  không đọc được {url}: {e}", file=sys.stderr)
        return None
    m = re.search(r'<meta[^>]+(?:property|name)=["\']og:image["\'][^>]*content=["\']([^"\']+)', html) or \
        re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\']og:image', html)
    return m.group(1) if m else None


def ts(v, field):
    if not v:
        return None
    m = re.match(r"^(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}))?$", v.strip())
    if not m:
        raise SystemExit(f"{field} sai định dạng (YYYY-MM-DD HH:MM): {v}")
    return f"{m.group(1)} {m.group(2) or '00:00'}+07"


def one(e, check):
    title = e["title"].strip()
    slug = e.get("slug") or slugify(title)
    typ = e.get("type", "Concert")
    if typ not in TYPES:
        print(f"[{slug}]   WARN  loại '{typ}' ngoài danh sách chuẩn {sorted(TYPES)}", file=sys.stderr)
    tickets = [{"vendor": v, "url": u} for v, u in e.get("tickets", [])]
    for t in tickets:
        try:
            st, _ = fetch(t["url"])
            print(f"[{slug}]   vé {t['vendor']}: HTTP {st}", file=sys.stderr)
        except Exception as ex:  # noqa: BLE001
            print(f"[{slug}]   WARN  link vé lỗi {t['url']}: {ex}", file=sys.stderr)
    poster = e.get("poster")
    if poster == "auto":
        poster = og_image(tickets[0]["url"]) if tickets else (og_image(e["source"]) if e.get("source") else None)
        print(f"[{slug}]   poster: {poster or 'không có'}", file=sys.stderr)
    if not e.get("article") and not (e.get("description") or "").strip():
        print(f"[{slug}]   WARN  chưa có bài TNC → cần 'description' cho trang buổi diễn", file=sys.stderr)
    art = f"(select id from public.articles where slug={q(e['article'])} and deleted_at is null limit 1)" if e.get("article") else "null"
    artists = "array[" + ",".join(q(a) for a in e.get("artists", [])) + "]::text[]"
    cols = {
        "slug": q(slug), "title": q(title), "event_type": q(typ), "artists": artists,
        "venue": q(e.get("venue")), "city": q(e.get("city")), "starts_at": q(ts(e["start"], "start")) + "::timestamptz",
        "ends_at": (q(ts(e.get("end"), "end")) + "::timestamptz") if e.get("end") else "null",
        "time_tbc": "true" if e.get("time_tbc") else "false", "summary": q(e.get("summary")), "description": q(e.get("description")),
        "price_text": q(e.get("price")), "ticket_links": q(json.dumps(tickets, ensure_ascii=False)) + "::jsonb",
        "article_id": art, "poster_url": q(poster), "poster_credit": q(e.get("poster_credit") if poster else None),
        "source_url": q(e.get("source")), "status": q(e.get("status", "scheduled")),
    }
    upd = ",".join(f"{k}=excluded.{k}" for k in cols if k != "slug") + ",updated_at=now(),deleted_at=null"
    sql = (f"insert into public.events({','.join(cols)}) values ({','.join(cols.values())}) "
           f"on conflict (slug) do update set {upd};")
    print(f"[{slug}] OK", file=sys.stderr)
    return "" if check else sql


def main():
    args = [a for a in sys.argv[1:] if a != "--check"]
    if not args:
        raise SystemExit(__doc__)
    check = "--check" in sys.argv
    out = []
    for p in args:
        data = json.load(open(p, encoding="utf-8"))
        for e in data if isinstance(data, list) else [data]:
            out.append(one(e, check))
    if not check:
        print("\n".join(out))


if __name__ == "__main__":
    main()
