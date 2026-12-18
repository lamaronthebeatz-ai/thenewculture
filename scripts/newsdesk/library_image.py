#!/usr/bin/env python3
"""Bậc cuối thang ảnh bìa (PLAYBOOK §6): lấy 1 ẢNH THẬT có giấy phép mở từ thư viện bối cảnh
data/sources/cover_library.json (dựng sẵn bằng build_cover_library.py) — KHÔNG gọi API ngoài nên không dính 429.
Chủ nhiệm 18/12/2026: không bao giờ dùng thẻ chữ nền đen làm ảnh bìa.

  python3 scripts/newsdesk/library_image.py <chủ đề> [--context "mô tả"]     # in JSON {ok, cover_image_url, cover_credit}
  python3 scripts/newsdesk/library_image.py --list                          # xem chủ đề + số ảnh
Chủ đề: concert festival studio microphone vinyl headphones dj guitar piano orchestra cai-luong
        nhac-cu-dan-toc nha-hat-ha-noi nha-hat-tphcm hip-hop business
Chọn ảnh chưa dùng ở 60 bài gần nhất; credit ghi "Ảnh minh họa" + tác giả + giấy phép + trang File.
"""
import argparse, json, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "sources", "cover_library.json")
# ảnh đã xem và loại (nhận diện nghệ sĩ cụ thể / biểu tượng không phù hợp) — cả builder cũng bỏ qua
EXCLUDE = ("Jahman Levi", "Katy Perry")  # chuỗi con trong tên file
# chủ đề gần nhau để mượn khi chủ đề chính đã dùng hết
NEAR = {"concert": ["festival", "microphone", "guitar"], "festival": ["concert"], "studio": ["microphone", "headphones"],
        "microphone": ["concert", "studio"], "vinyl": ["business", "headphones"], "headphones": ["vinyl", "studio"],
        "dj": ["festival", "concert"], "guitar": ["concert"], "piano": ["orchestra"], "orchestra": ["piano"],
        "cai-luong": ["nhac-cu-dan-toc", "nha-hat-tphcm"], "nhac-cu-dan-toc": ["cai-luong"],
        "nha-hat-ha-noi": ["nha-hat-tphcm", "orchestra"], "nha-hat-tphcm": ["nha-hat-ha-noi", "cai-luong"],
        "hip-hop": ["microphone", "concert"], "business": ["vinyl", "headphones", "studio"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topic", nargs="?", default="")
    ap.add_argument("--context", default="")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    lib = json.load(open(LIB, encoding="utf-8"))["topics"]
    if a.list or not a.topic:
        for k, t in lib.items():
            print(f"{k:16} {len(t['images']):3}  {t['label']}")
        return
    try:
        used = set(common.recent_covers(60))
    except Exception:  # noqa: BLE001
        used = set()
    for key in [a.topic] + NEAR.get(a.topic, []) + [k for k in lib if k != a.topic]:
        pool = [i for i in lib.get(key, {}).get("images", []) if i["url"].split("?")[0] not in used and not i.get("pending") and not any(x in i["file"] for x in EXCLUDE)]
        if pool:
            img = random.choice(pool)
            ctx = a.context or lib[key]["label"]
            print(json.dumps({"ok": True, "topic": key, "cover_image_url": img["url"].split("?")[0], "file_page": img["file_page"],
                              "cover_credit": f"Ảnh minh họa: {ctx} — {img['author']}, Wikimedia Commons, "
                                              f"{img['license']} ({img['file_page']})"}, ensure_ascii=False, indent=1))
            return
    print(json.dumps({"ok": False, "problems": ["thư viện trống — chạy build_cover_library.py"]}, ensure_ascii=False))
    sys.exit(1)


if __name__ == "__main__":
    main()
