#!/usr/bin/env python3
"""Ảnh bìa LIÊN QUAN TRỰC TIẾP tới bài, dùng theo ngoại lệ trích dẫn hợp lý
(Điều 25 khoản 1 Luật SHTT sửa đổi 2022 + Điều 28 Nghị định 17/2023/NĐ-CP) — xem PLAYBOOK §6.

Hai chế độ:
  1) Khung hình MV/video CHÍNH THỨC trên YouTube (ưu tiên số 1 cho tin nhạc):
       python3 scripts/newsdesk/official_image.py --youtube <video_id hoặc URL> [--expect-channel "Tên kênh"]
     → kiểm qua YouTube Data API (key do proxy gắn): tiêu đề, kênh, ảnh maxres 1280×720;
       credit: Ảnh: khung hình MV "<tiêu đề>" — kênh YouTube chính thức <kênh> (<link video>)
  2) Ảnh truyền thông do CHÍNH CHỦ công bố (trang/fanpage chính thức của nghệ sĩ, hãng, ban tổ chức,
     newsroom nền tảng, press kit):
       python3 scripts/newsdesk/official_image.py --url <link ảnh> --source-page <trang đăng ảnh> \
           --owner "<chủ thể công bố>" [--author "<tác giả ảnh nếu có>"] [--context "…"]
     → chặn nguồn cấm (ảnh của báo khác, kho ảnh thương mại, mạng xã hội cá nhân), kiểm ảnh tải được,
       kích thước/tỉ lệ; credit: Ảnh: <context — ><tác giả/chủ thể>, nguồn: <chủ thể> (<trang nguồn>)
In JSON {ok, cover_image_url, cover_credit, width, height, problems}; thoát 1 khi không dùng được.
"""
import argparse
import json
import os
import re
import struct
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

# Nguồn KHÔNG được lấy ảnh: ảnh của báo/trang tin khác (sản phẩm báo chí của họ — dùng lại ảnh
# hưởng khai thác bình thường, không phải "trích dẫn hợp lý"), kho ảnh thương mại, ảnh có watermark.
BLOCKED_HOSTS = [
    "tuoitre", "thanhnien", "vnexpress", "zingnews", "znews", "kenh14", "saostar", "dantri", "vietnamnet",
    "tienphong", "sggp", "nld.com.vn", "laodong", "vtv.vn", "htv.com.vn", "baovanhoa", "vov.vn", "24h.com.vn",
    "afamily", "eva.vn", "ngoisao", "yan.vn", "2sao", "giadinh", "soha", "cafef", "cafebiz", "genk", "vietgiaitri",
    "billboard.com", "rollingstone", "pitchfork", "nme.com", "theguardian", "variety", "hollywoodreporter",
    "complex.com", "hypebeast", "stereogum", "consequence", "people.com", "tmz", "dailymail", "nytimes",
    "gettyimages", "shutterstock", "alamy", "istockphoto", "reuters", "apnews", "afp", "dreamstime", "123rf",
    "pinterest", "pinimg",
]


def img_size(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        if data[12:16] == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if data[12:16] == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return w & 0x3FFF, h & 0x3FFF
    return 0, 0


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TNCNewsdeskBot/1.0 (editorial cover check)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.headers.get("Content-Type") or "", r.read()


def youtube(vid, expect_channel):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([\w-]{11})", vid)
    vid = m.group(1) if m else vid
    url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet,status,contentDetails,player&maxWidth=1000&id={vid}"
    d = json.load(urllib.request.urlopen(url, timeout=30))
    out = {"ok": False, "problems": []}
    if not d.get("items"):
        out["problems"].append("không tìm thấy video (sai id hoặc bị xoá/ẩn)")
        return out
    sn = d["items"][0]["snippet"]
    th = sn["thumbnails"]
    best = th.get("maxres") or th.get("standard") or th.get("high")
    out.update(video_id=vid, title=sn["title"], channel=sn["channelTitle"], channel_id=sn["channelId"],
               published_at=sn["publishedAt"], width=best["width"], height=best["height"])
    # ảnh 4:3 (standard/high) có viền đen trên/dưới với video 16:9 → chỉ nhận maxres, hoặc cảnh báo
    out["cover_image_url"] = best["url"]
    if "maxres" not in th:
        out["problems"].append("video không có ảnh maxres 1280×720 — ảnh 4:3 có thể có viền đen")
    if expect_channel and expect_channel.lower() not in sn["channelTitle"].lower():
        out["problems"].insert(0, f"FATAL kênh '{sn['channelTitle']}' không khớp '{expect_channel}' — có thể không phải kênh chính thức")
    # Shorts (video dọc ≤ 3 phút): ảnh maxres là khung dọc bị kéo giãn + chữ đè → không dùng làm bìa
    dur = d["items"][0].get("contentDetails", {}).get("duration", "")
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", dur)
    secs = (int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)) if m else 0
    out["duration_s"] = secs
    is_music = re.search(r"\b(MV|M/V|Official|Visualizer|Music Video|Lyric)\b", sn["title"], re.I)
    # Hướng khung lấy từ API chính thức (player.embedWidth/embedHeight theo tỉ lệ video) — chính xác hơn đoán
    # theo thời lượng (22/12/2026: video ngang 171s không có chữ MV bị báo nhầm là Shorts).
    pl = d["items"][0].get("player", {})
    ew, eh = int(pl.get("embedWidth") or 0), int(pl.get("embedHeight") or 0)
    if ew and eh:
        out["orientation"] = "doc" if eh > ew else "ngang"
        vertical = eh > ew
    else:
        vertical = "#shorts" in (sn["title"] + sn.get("description", "")).lower() or (secs and secs <= 180 and not is_music)
    if vertical:
        out["problems"].insert(0, f"FATAL nhiều khả năng là Shorts dọc ({secs}s) — ảnh bìa sẽ là khung dọc kéo giãn, chọn video ngang khác")
    if re.search(r"\b(fancam|cover|reaction|karaoke|lyrics? video by|fan ?made|8d|slowed|sped up|nightcore)\b", sn["title"], re.I):
        out["problems"].insert(0, "FATAL tiêu đề có dấu hiệu video không chính thức (fancam/cover/reaction/…)")
    kind = "MV" if re.search(r"\b(MV|M/V|Official (Music )?Video)\b", sn["title"], re.I) else "video"
    clean = re.sub(r"[\(\[]?\b(Official\s+)?(Music\s+|Lyrics?\s+)?(Video Oficial|Video|MV|M/V|Visualizer|Audio)\b[\)\]]?",
                   lambda m: m.group(0) if not re.search(r"official|oficial|mv|m/v", m.group(0), re.I) else "", sn["title"], flags=re.I)
    clean = re.sub(r"[\(\[]?\bOfficial\b[\)\]]?", "", clean, flags=re.I)
    clean = re.sub(r"\s*[|｜]\s*", " – ", clean)
    clean = re.sub(r"(\s*–\s*){2,}", " – ", re.sub(r"\s{2,}", " ", clean))
    clean = re.sub(r"[\s–-]+$", "", clean).strip()
    out["cover_credit"] = (f"Ảnh: khung hình {kind} \"{clean}\" — kênh YouTube chính thức {sn['channelTitle']} "
                           f"(https://www.youtube.com/watch?v={vid})")
    out["ok"] = not any(p.startswith("FATAL") for p in out["problems"])
    return out


def generic(url, source_page, owner, author, context):
    out = {"ok": False, "problems": [], "cover_image_url": url}
    host = urllib.parse.urlparse(url).netloc.lower() + " " + urllib.parse.urlparse(source_page or "").netloc.lower()
    bad = [b for b in BLOCKED_HOSTS if b in host]
    if bad:
        out["problems"].append(f"FATAL nguồn bị cấm ({bad[0]}): ảnh của báo/trang tin khác, kho ảnh thương mại hoặc mạng ghim ảnh")
    if not source_page or not owner:
        out["problems"].append("FATAL thiếu --source-page hoặc --owner (luật yêu cầu ghi nguồn gốc, xuất xứ)")
    try:
        ctype, data = fetch(url)
        if not ctype.startswith("image/"):
            out["problems"].append(f"FATAL link không phải ảnh ({ctype})")
        w, h = img_size(data)
        out["width"], out["height"] = w, h
        if w and w < 960:
            out["problems"].append(f"ảnh hẹp {w}px (< 960)")
        if w and h and h > w:
            out["problems"].append("ảnh dọc — trang bài hiện trọn; thẻ trang chủ/hero cắt 16:9 ở giữa, kiểm chủ thể nằm giữa ảnh")
    except Exception as e:
        out["problems"].append(f"FATAL không tải được ảnh: {e}")
    who = author or owner
    ctx = f"{context} — " if context else ""
    out["cover_credit"] = f"Ảnh: {ctx}{who}, nguồn: {owner} ({source_page})"
    out["ok"] = not any(p.startswith("FATAL") for p in out["problems"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--youtube")
    ap.add_argument("--expect-channel", default="")
    ap.add_argument("--url")
    ap.add_argument("--source-page", default="")
    ap.add_argument("--owner", default="")
    ap.add_argument("--author", default="")
    ap.add_argument("--context", default="")
    a = ap.parse_args()
    if a.youtube:
        out = youtube(a.youtube, a.expect_channel)
    elif a.url:
        out = generic(a.url, a.source_page, a.owner, a.author, a.context)
    else:
        raise SystemExit(__doc__)
    try:
        used = [c for c in common.recent_covers(60) if out.get("cover_image_url") and out["cover_image_url"] in c]
        if used:
            out["problems"].append("ảnh đã dùng ở 15 bài gần nhất (chấp nhận nếu là bài tiếp nối cùng sự kiện)")
    except Exception:
        pass
    print(json.dumps(out, ensure_ascii=False, indent=1))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
