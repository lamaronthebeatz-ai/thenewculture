#!/usr/bin/env python3
"""Chấm chất lượng ảnh bìa (Chủ nhiệm yêu cầu 27/12/2026: ảnh Hero phải độ phân giải cao, nét).

Đo 2 chỉ số:
  - width: chiều ngang ảnh gốc (px).
  - sharp: độ nét = phương sai ảnh biên (PIL FIND_EDGES) sau khi đưa về ngang 1280 px.
    Ảnh khung video mờ/phóng to từ nguồn thấp cho số nhỏ (vd Hò Dô bế mạc 428), poster/ảnh chụp
    chuyên nghiệp > 2.000.

Ngưỡng:
  HERO / COVER STORY : width >= 1280 VÀ sharp >= 1000   (ưu tiên width >= 1920)
  Bìa bài thường     : cảnh báo khi width < 1280 hoặc sharp < 600 → tìm ảnh nét hơn (thang PLAYBOOK §6)

Dùng:
  python3 scripts/newsdesk/image_quality.py --url <ảnh> [--url ...]
  python3 scripts/newsdesk/image_quality.py --slug <slug> [--slug ...]     # đọc cover_image_url từ DB
  python3 scripts/newsdesk/image_quality.py --hero                          # chấm các bài đang hero_priority
Mã thoát 2 nếu có ảnh không đạt ngưỡng HERO (với --hero) hoặc ngưỡng thường.
"""
import argparse, io, json, subprocess, sys, urllib.request, os
from PIL import Image, ImageFilter, ImageStat

HERO_W, HERO_SHARP = 1280, 1000
BASE_W, BASE_SHARP = 1280, 600
HERE = os.path.dirname(os.path.abspath(__file__))


def measure(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TNC-newsroom-image-check"})
    data = urllib.request.urlopen(req, timeout=25).read()
    im = Image.open(io.BytesIO(data)).convert("L")
    w, h = im.size
    g = im.resize((1280, max(1, int(1280 * h / w))))
    sharp = ImageStat.Stat(g.filter(ImageFilter.FIND_EDGES)).var[0]
    return w, h, round(sharp)


def db_rows(where):
    q = ("select json_agg(json_build_object('s',slug,'u',cover_image_url)) x from articles "
         f"where deleted_at is null and {where}")
    out = subprocess.run([sys.executable, os.path.join(HERE, "db.py"), "-q", q, "--max", "100000"],
                         capture_output=True, text=True).stdout
    line = next((l for l in out.splitlines() if l.startswith("{")), '{"x":null}')
    return json.loads(line)["x"] or []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", action="append", default=[])
    ap.add_argument("--slug", action="append", default=[])
    ap.add_argument("--hero", action="store_true", help="chấm các bài hero_priority theo ngưỡng HERO")
    ap.add_argument("--strict-hero", action="store_true", help="áp ngưỡng HERO cho --url/--slug")
    a = ap.parse_args()
    items = [(u, u) for u in a.url]
    if a.slug:
        lst = ",".join("'" + s.replace("'", "''") + "'" for s in a.slug)
        items += [(r["s"], r["u"]) for r in db_rows(f"slug in ({lst})")]
    if a.hero:
        items += [(r["s"], r["u"]) for r in db_rows("hero_priority")]
    hero = a.hero or a.strict_hero
    mw, ms = (HERO_W, HERO_SHARP) if hero else (BASE_W, BASE_SHARP)
    bad = 0
    for name, url in items:
        try:
            w, h, s = measure(url)
        except Exception as e:
            print(f"?? {name}: không tải được ảnh ({str(e)[:60]})"); bad += 1; continue
        ok = w >= mw and s >= ms
        bad += not ok
        note = "" if ok else f"  ← KHÔNG ĐẠT ({'HERO' if hero else 'bìa'}: cần ngang ≥ {mw}, nét ≥ {ms})"
        print(f"{'OK' if ok else 'XX'} {name}: {w}x{h}, nét {s}{note}")
    sys.exit(2 if bad else 0)


if __name__ == "__main__":
    main()
