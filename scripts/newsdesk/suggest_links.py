#!/usr/bin/env python3
"""Gợi ý link nội bộ cho 1 bài (PLAYBOOK §3, §9: mỗi bài tin/phân tích/review ≥ 2 link nội bộ).

Dùng:
  python3 scripts/newsdesk/suggest_links.py --file bai.md --tags viet-nam,concert,hieuthuhai [--slug slug-bai] [-n 6]
  python3 scripts/newsdesk/suggest_links.py --slug <slug-đã-đăng> [-n 6]       # lấy body + tag từ DB
In: các bài liên quan (điểm, lý do, cú pháp markdown sẵn để chèn) + trang nghệ sĩ/BXH khớp tên trong bài.
Điểm = tag chung (tag nghệ sĩ/dòng nhạc ×3, tag khu vực ×0,5) + cùng chuyên mục (+1) + độ mới (≤ 30 ngày, tối đa +1)
       + tên riêng trong tiêu đề bài kia xuất hiện trong bài này (+3 mỗi tên, tối đa +6). Bỏ bài đã link sẵn và chính nó.
"""
import argparse, datetime as dt, json, os, re, sys, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

STOP_NAMES = {"Việt", "Nam", "The", "Album", "Hai", "Một", "Không", "Giáng", "Sinh", "Thương", "Hot", "Billboard", "TNC", "Selects",
              "Spotify", "YouTube", "Concert", "Tour", "Live", "Music", "Awards", "Năm", "Tuần", "Nhạc", "Rap", "Hưng", "Yên", "Hà", "Nội",
              "TP.HCM", "Anh", "Em", "Top", "Official", "And", "Of", "MV", "EP", "Vol", "Wrapped", "Year-End", "Góc", "Tây", "New", "Đại", "Miền", "Bắc", "Culture"}
GENERIC = {"viet-nam", "quoc-te", "concert", "ban-tin", "cong-nghiep-am-nhac", "tnc-selects"}
CHART_PAGES = {"bxh-nhac-viet.html": "bảng TNC Selects Nhạc Việt", "bxh-underground.html": "bảng TNC Selects Hip-hop Underground",
               "bxh-indie.html": "bảng TNC Selects Indie"}


def artist_pages():
    """slug → tên, đọc từ trang nghe-si (chỉ mục nghệ sĩ BXH)."""
    try:
        html = urllib.request.urlopen(urllib.request.Request(f"{common.SITE}/nghe-si",
                                      headers={"User-Agent": "TNCNewsdeskBot/1.0"}), timeout=30).read().decode("utf-8", "replace")
    except Exception:
        return {}
    out = {}
    for m in re.finditer(r'href="(?:https?://[^"]+/)?(nghe-si-[a-z0-9-]+)(?:\.html)?"[^>]*>(.*?)</a>', html, re.S):
        name = re.sub(r"<[^>]+>", " ", m.group(2))
        name = re.sub(r"\s+", " ", name).strip()
        if name and len(name) < 60:
            out.setdefault(m.group(1) + ".html", name)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file")
    ap.add_argument("--slug", default="")
    ap.add_argument("--tags", default="")
    ap.add_argument("--category", default="")
    ap.add_argument("-n", type=int, default=6)
    a = ap.parse_args()
    body, tags, cat = "", {t.strip() for t in a.tags.split(",") if t.strip()}, a.category
    if a.file:
        body = open(a.file, encoding="utf-8").read()
    elif a.slug:
        r = common.rest("articles", f"select=body,categories(slug),article_tags(tags(slug))&slug=eq.{a.slug}&deleted_at=is.null")
        if r:
            body = r[0]["body"] or ""
            tags |= {(t.get("tags") or {}).get("slug") for t in r[0].get("article_tags") or []}
            cat = cat or (r[0].get("categories") or {}).get("slug", "")
    linked = set(re.findall(r"\]\((article-[a-z0-9-]+)\.html", body))
    low = body.lower()
    rows = common.rest("articles", "select=slug,title,published_at,categories(slug),article_tags(tags(slug))"
                       "&status=eq.published&deleted_at=is.null&order=published_at.desc&limit=300")
    now = dt.datetime.now(dt.timezone.utc)
    cands = []
    for r in rows:
        if r["slug"] == a.slug or f"article-{r['slug']}" in linked:
            continue
        rt = {(t.get("tags") or {}).get("slug") for t in r.get("article_tags") or []}
        common_t = (rt & tags) - {None}
        score, why = 0.0, []
        for t in common_t:
            score += 0.5 if t in GENERIC else 3
        if common_t:
            why.append("tag chung: " + ", ".join(sorted(common_t)))
        if cat and (r.get("categories") or {}).get("slug") == cat:
            score += 1
            why.append("cùng chuyên mục")
        try:
            age = (now - dt.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00"))).days
            score += max(0.0, 1 - age / 30)
        except Exception:
            pass
        # tên riêng trong tiêu đề (từ viết hoa/có chữ hoa, không phải từ đầu câu) xuất hiện trong bài
        names = {w for w in re.findall(r"[A-Za-zÀ-ỹ0-9$'&.-]+", r["title"])[1:]
                 if len(w) >= 3 and w not in STOP_NAMES and (w[0].isupper() or any(c.isupper() for c in w[1:])) and not w.isdigit()}
        hits = sorted(w for w in names if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", body))
        if hits:
            score += min(6, 3 * len(hits))
            why.append("cùng nhắc tới: " + ", ".join(hits[:4]))
        if score >= 3:
            cands.append((round(score, 1), r["slug"], r["title"], "; ".join(why)))
    cands.sort(reverse=True)
    out = {"articles": [{"score": s, "md": f"[{t}](article-{sl}.html)", "why": w} for s, sl, t, w in cands[:a.n]], "pages": []}
    for page, name in artist_pages().items():
        if page not in body and re.search(r"(?<!\w)" + re.escape(name.lower()) + r"(?!\w)", low):
            out["pages"].append({"md": f"[{name}]({page})", "why": "tên nghệ sĩ có trong bài, đã có trang nghệ sĩ"})
    if tags & {"tnc-selects", "nhac-viet", "rap-viet", "underground", "indie"}:
        out["pages"] += [{"md": f"[{v}]({k})", "why": "bài nói về BXH/nhạc Việt"} for k, v in CHART_PAGES.items() if k not in body]
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
