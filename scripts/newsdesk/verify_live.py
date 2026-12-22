#!/usr/bin/env python3
"""Sau khi ghi DB: kích hoạt build (tùy chọn), chờ build xong, kiểm trang trên site thật.

Dùng:
  python3 scripts/newsdesk/verify_live.py [--dispatch] [--timeout 900] [--expect "chuỗi mới" | --expect "index.html::chuỗi"] <slug|đường-dẫn.html> ...
  (slug → article-<slug>.html; đường dẫn kết thúc .html dùng nguyên, vd bxh-nhac-viet.html)
In JSON từng trang: status, có ảnh bìa (og:image), JSON-LD hợp lệ, markdown thô sót,
ảnh bìa đã được mirror về img/covers/ chưa. Thoát mã 1 nếu trang nào lỗi.

Build: gh api (REST) workflows/main.yml. Cloudflare Pages thường trả 404 thêm
1–3 phút sau khi build xong → tự lặp tới khi 200 hoặc hết thời gian.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

REPO = "lamaronthebeatz-ai/thenewculture"
SITE = "https://thenewculture.net"


def gh(*args):
    return subprocess.run(["gh", "api", *args], capture_output=True, text=True)


def latest_runs():
    r = gh(f"repos/{REPO}/actions/runs?per_page=5")
    try:
        return json.loads(r.stdout)["workflow_runs"]
    except Exception:
        return []


def wait_build(t_end, since):
    while time.time() < t_end:
        runs = [x for x in latest_runs() if x["created_at"] >= since]
        if runs and all(x["status"] == "completed" for x in runs):
            return [(x["event"], x["conclusion"]) for x in runs]
        time.sleep(15)
    return None


def fetch(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "TNCNewsdeskBot/1.0"}), timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def check(path, t_end, expect=()):
    """Lặp tới khi 200 VÀ (nếu có) trang chứa mọi chuỗi expect — Cloudflare có thể
    trả bản CŨ vài phút sau khi build xong, nên 200 thôi chưa đủ.
    expect dạng "trang::chuỗi" chỉ áp cho trang đó (slug hoặc tên .html); không có "::" = mọi trang."""
    mine = []
    for e in expect:
        if "::" in e:
            pg, e2 = e.split("::", 1)
            pg = pg if pg.endswith(".html") else f"article-{pg}.html"
            if pg == path:
                mine.append(e2)
        else:
            mine.append(e)
    expect = mine
    url = f"{SITE}/{path}"
    status, html = 0, ""
    while time.time() < t_end:
        status, html = fetch(url + f"?v={int(time.time())}")
        if status == 200 and all(e in html for e in expect):
            break
        time.sleep(15)
    res = {"page": url, "status": status}
    missing = [e for e in expect if e not in html]
    if missing:
        res["missing_expected"] = missing
    if status != 200:
        res["ok"] = False
        return res
    main = html.split("<main", 1)[-1]
    probs = []
    if re.search(r"\]\((https?://|article-|nghe-si-|bxh)", main):
        probs.append("markdown link thô")
    if re.search(r"\|\s*:?-{3,}", main):
        probs.append("markdown bảng thô")
    if "**" in re.sub(r"<script.*?</script>", "", main, flags=re.S):
        probs.append("'**' thô")
    og = re.search(r'property="og:image" content="([^"]+)"', html)
    res["og_image"] = og.group(1) if og else ""
    if path.startswith("article-") and (not og or og.group(1).endswith("og-default.png")):
        probs.append("không có ảnh bìa riêng")
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            json.loads(m)
        except Exception:
            probs.append("JSON-LD lỗi")
    if path.startswith("article-") and "upload.wikimedia.org" in html.split("<main", 1)[-1][:20000] and "img/covers/" not in html:
        probs.append("ảnh bìa chưa mirror (sẽ có ở build sau)")
    if missing:
        probs.append(f"chưa thấy nội dung mới: {missing}")
    res["problems"] = probs
    res["ok"] = not [p for p in probs if "mirror" not in p]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="+")
    ap.add_argument("--dispatch", action="store_true")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--expect", action="append", default=[],
                    help="chuỗi phải xuất hiện trên MỌI trang, hoặc \"<slug|trang.html>::chuỗi\" cho riêng 1 trang; lặp được")
    a = ap.parse_args()
    t_end = time.time() + a.timeout
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 60))
    out = {}
    if a.dispatch:
        r = gh("-X", "POST", f"repos/{REPO}/actions/workflows/main.yml/dispatches", "-f", "ref=main")
        if r.returncode == 0:
            out["dispatch"] = "ok"
            time.sleep(10)
            out["build"] = wait_build(t_end, since)
        else:
            # Phiên tự động không có quyền GitHub API (403): bài mới đăng VÀ bài đang live
            # sửa nội dung (từ 22/12/2026) đều tự build qua webhook article-published — chỉ chờ trang.
            out["dispatch"] = "bỏ qua (không có quyền gh api) — webhook tự build khi đăng/sửa bài"
    pages = [p if p.endswith(".html") else f"article-{p}.html" for p in a.pages]
    out["pages"] = [check(p, t_end, a.expect) for p in pages]
    print(json.dumps(out, ensure_ascii=False, indent=1))
    bad = any(not p["ok"] for p in out["pages"]) or (a.dispatch and out.get("build") and any(c != "success" for _, c in out["build"]))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
