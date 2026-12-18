#!/usr/bin/env python3
"""[ĐÃ KHÓA 18/12/2026 — thay bằng library_image.py] Ảnh bìa ĐỒ HỌA TNC — từng là bậc cuối thang ảnh (PLAYBOOK §6): luôn có, TNC tự thiết kế (chữ + nhận diện TNC),
không dùng ảnh của ai → không bao giờ phải bỏ bài vì thiếu ảnh. Tải lên Supabase Storage (bucket media, khóa do proxy gắn).

  python3 scripts/newsdesk/cover_card.py --slug <slug> --title "<tít>" --kicker "Tin tức · Concert & Sự kiện" \
      [--subject "Tên chủ thể"] [--art <url artwork/poster CHÍNH CHỦ> --art-owner "<chủ sở hữu>" --art-page <trang nguồn>]
In JSON {ok, cover_image_url, cover_credit}. --art: chỉ artwork/poster chính thức của ĐÚNG tác phẩm/sự kiện trong bài,
đặt nguyên vẹn (không cắt, không chữ đè) — trích dẫn hợp lý Điều 25 Luật SHTT, credit ghi chủ sở hữu.
"""
import argparse, datetime as dt, json, os, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://fbszztwnkyvvrrstpcmr.supabase.co/storage/v1/object"

ap = argparse.ArgumentParser()
ap.add_argument("--slug", required=True)
ap.add_argument("--title", required=True)
ap.add_argument("--kicker", default="")
ap.add_argument("--subject", default="")
ap.add_argument("--art", default="")
ap.add_argument("--art-owner", default="")
ap.add_argument("--art-page", default="")
ap.add_argument("--out", default="")
a = ap.parse_args()
# Chủ nhiệm 18/12/2026: "tao muốn có hình ảnh, không phải nền đen" — CẤM dùng thẻ chữ làm ảnh bìa bài viết.
if os.environ.get("TNC_ALLOW_TEXT_CARD") != "1":
    sys.exit("cover_card.py ĐÃ KHÓA (18/12/2026): không dùng thẻ chữ nền đen làm ảnh bìa. "
             "Dùng thang ảnh PLAYBOOK §6; bậc cuối: python3 scripts/newsdesk/library_image.py <chủ đề>")
if a.art and not (a.art_owner and a.art_page):
    sys.exit("--art cần --art-owner và --art-page (ghi nguồn bắt buộc)")
vn = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
spec = {"kicker": a.kicker, "title": a.title, "subject": a.subject, "date": vn.strftime("%d/%m/%Y"), "art": a.art}
out = a.out or os.path.join(tempfile.mkdtemp(), f"{a.slug}.jpg")
subprocess.run(["node", os.path.join(HERE, "cover_card.js"), out, json.dumps(spec, ensure_ascii=False)], check=True)
path = f"tnc-covers/{a.slug}-{vn:%Y%m%d%H%M}.jpg"
req = urllib.request.Request(f"{BASE}/media/{path}", data=open(out, "rb").read(), method="POST", headers={
    "apikey": "proxy-injects-secret", "Content-Type": "image/jpeg", "x-upsert": "true"})
try:
    urllib.request.urlopen(req, timeout=60).read()
except Exception as e:  # noqa: BLE001
    print(json.dumps({"ok": False, "file": out, "problems": [f"tải lên Storage lỗi: {e}"]}, ensure_ascii=False)); sys.exit(1)
credit = "Ảnh bìa: đồ họa The New Culture"
if a.art:
    credit += f"; artwork/poster: {a.art_owner} ({a.art_page})"
print(json.dumps({"ok": True, "file": out, "cover_image_url": f"{BASE}/public/media/{path}", "cover_credit": credit}, ensure_ascii=False, indent=1))
