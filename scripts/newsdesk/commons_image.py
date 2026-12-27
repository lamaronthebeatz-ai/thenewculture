#!/usr/bin/env python3
"""Xác minh 1 ảnh Wikimedia Commons và sinh sẵn cover_image_url + cover_credit.

Dùng:
  python3 scripts/newsdesk/commons_image.py "File:Tên file.jpg" [--illustration] [--context "mô tả ngắn"]
In JSON: {ok, file_page, author, license, license_url, width, height, cover_image_url,
          cover_credit, reused, problems}
ok=false khi: không đọc được trang, giấy phép không phải CC/PD/CC0, thiếu tác giả,
ảnh dọc rộng < 1080px hoặc rộng < 960px (cảnh báo nhẹ hơn: problems), hoặc đã dùng ở 60 bài gần nhất (~14 ngày).
Gặp 429: tự thử lại 2 lần (8s, 20s); vẫn lỗi → KHÔNG bỏ bài, chuyển openverse_image.py → library_image.py (PLAYBOOK §6).

Đọc thẳng trang File: (API Commons hay trả 429), dùng UA bot tự khai — KHÔNG giả
UA trình duyệt. Giấy phép lấy từ khối licensetpl_* của chính file, không lấy chữ
CC BY-SA ở footer chung của mọi trang.
"""
import argparse
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

OK_LICENSE = re.compile(r"^(CC BY(-SA)? [0-9.]+|CC0|Public domain|PD[- ].*|CC BY [0-9.]+ .*|CC BY-SA [0-9.]+ .*)", re.I)


def fetch(title):
    name = title.split(":", 1)[1] if title.lower().startswith("file:") else title
    name = name.replace(" ", "_")
    url = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(name, safe=",()'")
    cache = os.path.join(os.path.expanduser("~/.cache/tnc_commons"), re.sub(r"[^\w.-]", "_", name)[:150] + ".html")
    if os.path.exists(cache):
        return name, url, open(cache, encoding="utf-8").read()
    req = urllib.request.Request(url, headers={"User-Agent": common.UA_BOT})
    # 429 → thử lại có giãn cách (họp 17/12/2026); vẫn lỗi → chuyển sang openverse_image.py / ảnh chính chủ / library_image.py
    for wait in (0, 8, 20):
        if wait:
            print(f"Commons 429 — chờ {wait}s rồi thử lại", file=sys.stderr)
            time.sleep(wait)
        try:
            t = html.unescape(urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace"))
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or wait == 20:
                raise
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    open(cache, "w", encoding="utf-8").write(t)
    return name, url, t


def span(t, cls):
    m = re.search(r'class="' + cls + r'"[^>]*>(.*?)</span>', t, re.S)
    return re.sub(r"\s+", " ", re.sub("<[^>]+>", "", m.group(1))).strip() if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--illustration", action="store_true", help="ảnh minh họa → 'Ảnh minh họa: …'")
    ap.add_argument("--context", default="", help="mô tả ngắn, vd 'Nhà hát Hòa Bình, TP.HCM'")
    a = ap.parse_args()
    out = {"ok": False, "problems": []}
    try:
        name, page, t = fetch(a.file)
    except Exception as e:
        out["problems"].append(f"không đọc được trang File: {e}")
        print(json.dumps(out, ensure_ascii=False, indent=1)); sys.exit(1)
    out["file_page"] = "https://commons.wikimedia.org/wiki/File:" + name
    lic = span(t, "licensetpl_short")
    if not lic and re.search(r"public domain", t, re.I) and re.search(r"licensetpl", t):
        lic = "Public domain"
    out["license"] = lic
    out["license_url"] = span(t, "licensetpl_link")
    m = re.search(r">Author</td>\s*<td[^>]*>(.*?)</td>", t, re.S)
    author = re.sub(r"\s+", " ", re.sub("<[^>]+>", "", m.group(1))).strip() if m else ""
    author = re.sub(r"\s*\(talk\).*$", "", author)[:120]
    out["author"] = author
    m = re.search(r"([\d,]+) × ([\d,]+) pixels", t)
    w, h = (int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))) if m else (0, 0)
    out["width"], out["height"] = w, h
    m = re.search(r'href="(https://upload\.wikimedia\.org/wikipedia/commons/([0-9a-f])/([0-9a-f]{2})/([^"?]+))', t)
    if not m:
        out["problems"].append("không tìm thấy URL ảnh gốc")
        print(json.dumps(out, ensure_ascii=False, indent=1)); sys.exit(1)
    orig, a1, a2, fn = m.groups()
    out["cover_image_url"] = (f"https://upload.wikimedia.org/wikipedia/commons/thumb/{a1}/{a2}/{fn}/1280px-{fn}"
                              if w > 1280 else orig)
    fatal = []
    if not lic or not OK_LICENSE.match(lic):
        fatal.append(f"giấy phép không rõ/không mở: {lic!r}")
    if not author:
        fatal.append("không đọc được tác giả")
    if w and w < 960:
        out["problems"].append(f"ảnh hẹp {w}px (< 960)")
    # 28/12/2026 (Chủ nhiệm): trang bài nhận ảnh bìa dọc; thẻ trang chủ/hero vẫn cắt 16:9 ở giữa ảnh
    if w and h and h > w and w < 1080:
        out["problems"].append(f"ảnh dọc hẹp {w}px (ảnh dọc cần rộng ≥ 1080)")
    try:
        used = [c for c in common.recent_covers(60) if fn in c or name in urllib.parse.unquote(c)]
    except Exception:
        used = []
    out["reused"] = bool(used)
    if used:
        fatal.append("ảnh đã dùng ở bài trong ~14 ngày qua")
    prefix = "Ảnh minh họa" if a.illustration else "Ảnh"
    ctx = f"{a.context} — " if a.context else ""
    out["cover_credit"] = f"{prefix}: {ctx}{author}, Wikimedia Commons, {lic} ({out['file_page']})"
    out["problems"] = fatal + out["problems"]
    out["ok"] = not fatal
    print(json.dumps(out, ensure_ascii=False, indent=1))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
