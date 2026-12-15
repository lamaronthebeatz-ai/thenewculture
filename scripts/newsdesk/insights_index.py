#!/usr/bin/env python3
"""Sổ sự kiện TNC Insights: dựng lại từ toàn bộ bài đã đăng (không cần các ban ghi tay → không tốn thêm token).
Mỗi bài → {d, slug, title, dek, cat, themes[], facts[] (≤ 4 câu có số liệu)}. Trục chủ đề: THEMES bên dưới.

  python3 scripts/newsdesk/insights_index.py > data/insights/events.json          # toàn bộ
  python3 scripts/newsdesk/insights_index.py --month 2027-01 --summary           # tóm tắt 1 tháng cho lượt "Nhịp thị trường"
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

THEMES = {
    "streaming": r"spotify|streaming|lượt nghe|wrapped|apple music|youtube music|vevo|deezer|pro-rata",
    "tac-quyen": r"bản quyền|tác quyền|vcpmc|kiện|sample|cục bản quyền|truy tố|vi phạm|hợp đồng",
    "luu-dien": r"concert|tour|lưu diễn|đêm nhạc|vé|festival|liveshow|boxscore",
    "ai": r"\bai\b|trí tuệ nhân tạo|suno|udio|ca sĩ ai|nhạc ai",
    "tv-show": r"say hi|anh trai|tinh hà|rap việt|chông gai|truyền hình|gameshow|ca sĩ mặt nạ",
    "the-he-moi": r"dangrangto|hngle|gen z|thế hệ mới|nghệ sĩ mới|underground|indie",
    "k-pop-chau-a": r"k-pop|kpop|bts|blackpink|hybe|jyp|aaa|golden disc|mama|bigbang|twice|newjeans",
    "thuong-vu": r"ipo|thương vụ|catalog|mua lại|liên doanh|đầu tư|doanh thu|cổ phiếu|cắt giảm|sa thải|điều tra",
    "dan-gian": r"dân gian|truyền thống|ví giặm|quan họ|cải lương|hát văn|bolero",
    "giai-thuong": r"giải thưởng|mai vàng|grammy|cống hiến|làn sóng xanh|icontent|đề cử",
    "bxh": r"tnc selects|bảng xếp hạng|billboard hot|billboard 200|bxh",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--month")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    rows = common.rest("articles", "select=slug,title,dek,body,published_at,categories(slug),article_tags(tags(slug))"
                       "&status=eq.published&deleted_at=is.null&order=published_at.asc&limit=2000")
    out = []
    for r in rows:
        d = (r.get("published_at") or "")[:10]
        if a.month and not d.startswith(a.month):
            continue
        b = re.sub(r"```album-json.*?```", "", r.get("body") or "", flags=re.S)
        b = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b)
        b = re.sub(r"^#+ .*$|^\|.*$", "", b, flags=re.M)
        sents = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", b))
        facts = [s for s in sents if re.search(r"\d", s) and 40 < len(s) < 320][:4]
        tags = [t["tags"]["slug"] for t in r.get("article_tags") or [] if t.get("tags")]
        text = (r["title"] + " " + (r.get("dek") or "") + " " + " ".join(tags)).lower()
        out.append({"d": d, "slug": r["slug"], "title": r["title"], "dek": r.get("dek") or "",
                    "cat": (r.get("categories") or {}).get("slug", ""), "vn": "viet-nam" in tags,
                    "themes": [k for k, p in THEMES.items() if re.search(p, text)], "facts": facts})
    if a.summary:
        c = Counter(t for o in out for t in o["themes"])
        print(json.dumps({"month": a.month, "articles": len(out), "vn": sum(o["vn"] for o in out), "themes": c.most_common(),
                          "items": [{"d": o["d"], "slug": o["slug"], "title": o["title"], "themes": o["themes"]} for o in out]},
                         ensure_ascii=False, indent=1))
    else:
        print(json.dumps(out, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main()
