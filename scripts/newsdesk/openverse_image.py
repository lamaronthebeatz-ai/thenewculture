#!/usr/bin/env python3
"""Tìm ảnh GIẤY PHÉP MỞ đúng chủ thể qua Openverse (API chính thức, gom Wikimedia Commons, Flickr CC…)
— KHÔNG gọi API Commons nên không dính lỗi 429. Họp tòa soạn 17/12/2026 (chỉ đạo: không bỏ bài vì ảnh).

  python3 scripts/newsdesk/openverse_image.py "Đen Vâu" [--n 8] [--min-width 960] [--illustration] [--context "…"]
In JSON: danh sách ứng viên {title, creator, license, source, landing, width, height, ok, problems,
cover_image_url, cover_credit}. Chỉ lấy CC BY / CC BY-SA / CC0 / PDM (không NC, không ND).
NGƯỜI VIẾT PHẢI tự xác nhận ảnh đúng chủ thể (tên trong tiêu đề ảnh ≠ chắc chắn đúng người) và không trùng ảnh 14 ngày.
"""
import argparse, json, os, re, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

LIC = {"by": "CC BY", "by-sa": "CC BY-SA", "cc0": "CC0", "pdm": "Public domain"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--min-width", type=int, default=960)
    ap.add_argument("--illustration", action="store_true")
    ap.add_argument("--context", default="")
    a = ap.parse_args()
    url = ("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
        {"q": a.query, "license": "by,by-sa,cc0,pdm", "page_size": max(a.n * 2, 10), "mature": "false"}))
    req = urllib.request.Request(url, headers={"User-Agent": common.UA_BOT})
    d = json.load(urllib.request.urlopen(req, timeout=40))
    try:
        used = common.recent_covers(60)
    except Exception:  # noqa: BLE001
        used = []
    out = []
    for r in d.get("results", []):
        w, h = r.get("width") or 0, r.get("height") or 0
        probs = []
        if w and w < a.min_width:
            probs.append(f"ảnh hẹp {w}px")
        if w and h and h > w:
            probs.append("ảnh dọc (bìa cần ngang — dùng giữa bài được)")
        img = (r.get("url") or "").split("?")[0]
        m = re.match(r"https://upload\.wikimedia\.org/wikipedia/commons/([0-9a-f])/([0-9a-f]{2})/([^/]+)$", img)
        if m and w > 1280:  # ảnh gốc quá lớn → bản thu nhỏ 1280px chính thức của Commons
            img = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{m[1]}/{m[2]}/{m[3]}/1280px-{m[3]}"
        if any(img and (img in c or c.endswith(img.rsplit('/', 1)[-1])) for c in used if c):
            probs.append("ảnh đã dùng ở bài gần đây")
        lic = LIC.get(r.get("license"), r.get("license", "")) + (f" {r['license_version']}" if r.get("license_version") and r.get("license") not in ("cc0", "pdm") else "")
        src = {"wikimedia": "Wikimedia Commons", "flickr": "Flickr"}.get(r.get("source"), r.get("source") or "")
        creator = (r.get("creator") or "").strip()
        if not creator:
            probs.append("không có tên tác giả")
        prefix = "Ảnh minh họa" if a.illustration else "Ảnh"
        ctx = f"{a.context} — " if a.context else ""
        out.append({"title": r.get("title"), "creator": creator, "license": lic, "source": src,
                    "landing": r.get("foreign_landing_url"), "width": w, "height": h,
                    "ok": not probs, "problems": probs, "cover_image_url": img,
                    "cover_credit": f"{prefix}: {ctx}{creator}, {src}, {lic} ({r.get('foreign_landing_url')})"})
    out.sort(key=lambda x: (not x["ok"], -(x["width"] or 0)))
    print(json.dumps(out[:a.n], ensure_ascii=False, indent=1))
    sys.exit(0 if any(x["ok"] for x in out) else 1)


if __name__ == "__main__":
    main()
