#!/usr/bin/env python3
"""Dựng/bổ sung THƯ VIỆN ẢNH BỐI CẢNH có giấy phép mở (data/sources/cover_library.json) — bậc cuối thang ảnh
(PLAYBOOK §6, Chủ nhiệm 18/12/2026: KHÔNG dùng thẻ chữ nền đen). Chạy khi Commons API không 429 (không cần mỗi lượt):

  python3 scripts/newsdesk/build_cover_library.py [--per 8] [--topic concert]

Mỗi chủ đề = vài truy vấn Commons; chỉ nhận ảnh ngang ≥ 1600px, JPEG, giấy phép CC BY / BY-SA / CC0 / PD, có tác giả.
Ảnh đã có trong thư viện được giữ nguyên (chỉ thêm mới). Ảnh mới vào HÀNG CHỜ ("pending": true) — library_image.py chưa dùng.
Lượt Bảo trì 21:53 (Chủ nhiệm duyệt 18/12/2026):
  --auto 2                  dựng thêm 2 chủ đề ít ảnh nhất (Commons 429 thì bỏ qua, mai làm tiếp)
  --sheet <file.jpg>        ảnh ghép các ảnh đang chờ (đánh số) để xem
  --approve all|<số,...>    duyệt;  --reject <số,...>  loại (số theo --sheet)
Tiêu chí duyệt: đúng chủ đề; không nhận diện nghệ sĩ/người nổi tiếng cụ thể; không biểu tượng ma túy/chính trị/tôn giáo,
không gợi dục; nhạc cụ dân tộc/cải lương phải là của Việt Nam; ảnh ngang, nét.
"""
import argparse, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "sources", "cover_library.json")
OK = re.compile(r"^(CC BY(-SA)? [0-9.]+|CC0|Public domain|PD.*)", re.I)
TOPICS = {
    "concert": ("Sân khấu concert, ánh đèn", ["concert stage lights crowd", "concert audience stage lighting"]),
    "festival": ("Lễ hội âm nhạc", ["music festival crowd stage", "open air music festival audience"]),
    "studio": ("Phòng thu âm", ["recording studio mixing console", "recording studio microphone"]),
    "microphone": ("Micro trên sân khấu", ["microphone stage", "vocal microphone stand stage"]),
    "vinyl": ("Đĩa than", ["vinyl records collection", "turntable vinyl record"]),
    "headphones": ("Nghe nhạc trực tuyến", ["headphones smartphone music", "headphones listening music"]),
    "dj": ("DJ, nhạc điện tử", ["DJ mixer turntables club", "DJ controller performance"]),
    "guitar": ("Ban nhạc biểu diễn", ["electric guitar live performance", "rock band live stage"]),
    "piano": ("Đàn piano", ["grand piano concert hall", "piano keys"]),
    "orchestra": ("Dàn nhạc giao hưởng", ["symphony orchestra concert hall", "orchestra performance"]),
    "cai-luong": ("Sân khấu cải lương", ["Cải lương", "cai luong performance"]),
    "nhac-cu-dan-toc": ("Nhạc cụ dân tộc Việt Nam", ["Đàn bầu", "Đàn tranh", "Vietnamese traditional music instruments"]),
    "nha-hat-ha-noi": ("Nhà hát Lớn Hà Nội", ["Hanoi Opera House"]),
    "nha-hat-tphcm": ("Nhà hát Thành phố Hồ Chí Minh", ["Saigon Opera House"]),
    "hip-hop": ("Văn hóa hip-hop", ["graffiti wall street art", "breakdance battle"]),
    "business": ("Công nghiệp âm nhạc", ["music industry conference", "cassette tapes", "compact disc collection"]),
}


def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    req = urllib.request.Request(url, headers={"User-Agent": common.UA_BOT})
    for wait in (0, 30, 90):
        time.sleep(wait or 6)
        try:
            return json.load(urllib.request.urlopen(req, timeout=40))
        except urllib.error.HTTPError as e:
            if e.code != 429 or wait == 90:
                raise


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", "", s or ""))).strip()


def search(q, n):
    d = api({"action": "query", "generator": "search", "gsrsearch": f"{q} filetype:bitmap", "gsrnamespace": 6,
             "gsrlimit": 30, "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 1280})
    out = []
    for p in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = clean(md.get("LicenseShortName", {}).get("value"))
        author = clean(md.get("Artist", {}).get("value"))[:100]
        w, h = ii.get("width", 0), ii.get("height", 0)
        if ii.get("mime") != "image/jpeg" or w < 1600 or h >= w or w > 3 * h or not OK.match(lic) or not author:
            continue
        out.append({"file": p["title"], "file_page": ii.get("descriptionurl"), "url": (ii.get("thumburl") or ii.get("url") or "").split("?")[0],
                    "width": w, "height": h, "author": author, "license": lic,
                    "desc": clean(md.get("ImageDescription", {}).get("value"))[:200], "pending": True})
        if len(out) >= n:
            break
    return out


def pending(lib):
    return [(k, i) for k, t in lib["topics"].items() for i in t["images"] if i.get("pending")]


def sheet(lib, out):
    import io
    from PIL import Image, ImageDraw
    ims = pending(lib)
    if not ims:
        print("không có ảnh chờ duyệt"); return
    sh = Image.new("RGB", (4 * 340, ((len(ims) + 3) // 4) * 210), "white")
    for n, (k, i) in enumerate(ims):
        for _ in range(3):
            try:
                req = urllib.request.Request(i["url"].replace("/1280px-", "/330px-"), headers={"User-Agent": common.UA_BOT})
                im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=30).read())).convert("RGB")
                im.thumbnail((330, 186)); sh.paste(im, ((n % 4) * 340, (n // 4) * 210)); break
            except Exception:  # noqa: BLE001
                time.sleep(5)
        ImageDraw.Draw(sh).text(((n % 4) * 340 + 4, (n // 4) * 210 + 190), f"{n} {k} {i['file'][5:38]}", fill="black")
        time.sleep(1)
    sh.save(out)
    for n, (k, i) in enumerate(ims):
        print(n, k, i["file"][5:90])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=int, default=8)
    ap.add_argument("--topic", default="")
    ap.add_argument("--auto", type=int, default=0)
    ap.add_argument("--sheet", default="")
    ap.add_argument("--approve", default="")
    ap.add_argument("--reject", default="")
    a = ap.parse_args()
    lib = json.load(open(LIB, encoding="utf-8")) if os.path.exists(LIB) else {"topics": {}}
    if a.sheet:
        return sheet(lib, a.sheet)
    if a.approve or a.reject:
        ims = pending(lib)
        pick = lambda s: set(range(len(ims))) if s == "all" else {int(x) for x in s.split(",") if x.strip()}
        rej, ok = pick(a.reject) if a.reject else set(), pick(a.approve) if a.approve else set()
        for n, (k, i) in enumerate(ims):
            if n in rej:
                lib["topics"][k]["images"].remove(i)
            elif n in ok:
                i.pop("pending", None)
        json.dump(lib, open(LIB, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"duyệt {len(ok - rej)}, loại {len(rej)}, còn chờ {len(pending(lib))}"); return
    todo = list(TOPICS)
    if a.auto:
        cnt = lambda k: len(lib["topics"].get(k, {}).get("images", []))
        todo = sorted((k for k in TOPICS if cnt(k) < a.per), key=cnt)[:a.auto]
    for key, (label, qs) in TOPICS.items():
        if (a.topic and key != a.topic) or key not in todo:
            continue
        t = lib["topics"].setdefault(key, {"label": label, "images": []})
        have = {i["file"] for i in t["images"]}
        for q in qs:
            try:
                found = search(q, a.per)
            except urllib.error.HTTPError as e:
                print(f"{key}/{q}: {e} — bỏ qua, chạy lại sau", file=sys.stderr); found = []
            for img in found:
                if img["file"] not in have and len(t["images"]) < a.per * 2:
                    t["images"].append(img); have.add(img["file"])
        print(f"{key}: {len(t['images'])} ảnh", file=sys.stderr)
        json.dump(lib, open(LIB, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
