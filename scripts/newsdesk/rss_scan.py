#!/usr/bin/env python3
"""Quét RSS báo Việt Nam + báo ngành quốc tế, in danh sách tiêu đề gọn (rẻ hơn nhiều so với WebSearch).

Dùng:
  python3 scripts/newsdesk/rss_scan.py --group vn --hours 20
  python3 scripts/newsdesk/rss_scan.py --group biz,intl --hours 26
  python3 scripts/newsdesk/rss_scan.py --group kpop --hours 30 --grep "NewJeans|BTS"
Nhóm: vn (báo Việt, lọc từ khoá âm nhạc), vnyt (kênh YouTube CHÍNH CHỦ Việt Nam — data/sources/vn_youtube.json,
không lọc từ khoá), biz (báo ngành quốc tế), intl (báo âm nhạc quốc tế), kpop.
--dupes: đánh dấu [ĐÃ CÓ BÀI: slug] khi tiêu đề chứa tên chủ thể của bài TNC trong 30 ngày (chống trùng đề tài).
In: "dd/mm HH:MM | nguồn | tiêu đề | link" (giờ VN), mới nhất trước. Chỉ tiêu đề — muốn chi tiết thì curl bài đó.
Feed nào lỗi/không có bài thì bỏ qua (in cảnh báo ra stderr).
"""
import argparse, datetime as dt, email.utils, html, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = "Mozilla/5.0 (compatible; TNC-newsdesk/1.0; +https://thenewculture.net)"
FEEDS = {
    "vn": [
        ("VnExpress", "https://vnexpress.net/rss/giai-tri.rss"),
        ("Tuổi Trẻ", "https://tuoitre.vn/rss/van-hoa.rss"),
        ("Tuổi Trẻ GT", "https://tuoitre.vn/rss/giai-tri.rss"),
        ("Thanh Niên", "https://thanhnien.vn/rss/giai-tri.rss"),
        ("VietnamNet", "https://vietnamnet.vn/rss/van-hoa-giai-tri.rss"),
        ("Dân Trí", "https://dantri.com.vn/rss/giai-tri.rss"),
        ("Znews", "https://znews.vn/rss/giai-tri.rss"),
        ("SGGP", "https://www.sggp.org.vn/rss/van-hoa-giai-tri-12.rss"),
        ("Tiền Phong", "https://tienphong.vn/rss/giai-tri-62.rss"),
        ("Người Lao Động", "https://nld.com.vn/rss/van-hoa-van-nghe.rss"),
        ("VietnamPlus", "https://www.vietnamplus.vn/rss/vanhoa-270.rss"),
    ],
    "biz": [
        ("MBW", "https://www.musicbusinessworldwide.com/feed/"),
        ("Music Ally", "https://musically.com/feed/"),
        ("CMU", "https://completemusicupdate.com/feed/"),
        ("Pollstar", "https://news.pollstar.com/feed/"),
        ("Billboard", "https://www.billboard.com/feed/"),
        ("Variety Music", "https://variety.com/v/music/feed/"),
        ("THR Music", "https://www.hollywoodreporter.com/c/music/feed/"),
    ],
    "intl": [
        ("Rolling Stone", "https://www.rollingstone.com/music/feed/"),
        ("Pitchfork", "https://pitchfork.com/feed/feed-news/rss"),
        ("NME", "https://www.nme.com/news/music/feed"),
        ("Consequence", "https://consequence.net/feed/"),
        ("Stereogum", "https://www.stereogum.com/feed/"),
    ],
    "kpop": [
        ("Soompi", "https://www.soompi.com/feed"),
    ],
}
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "sources", "vn_youtube.json")) as _f:
        FEEDS["vnyt"] = [(n, "https://www.youtube.com/feeds/videos.xml?channel_id=" + cid) for n, cid in json.load(_f)["channels"]]
except Exception:  # noqa: BLE001
    FEEDS["vnyt"] = []
VN_MUSIC = re.compile(r"(?i)nhạc|ca sĩ|ca khúc|bài hát|concert|liveshow|MV\b|album|\bEP\b|rapper|\brap\b|hát|ban nhạc|nhạc sĩ|"
                      r"đêm diễn|lưu diễn|tour|giải thưởng âm|Mai Vàng|Làn Sóng Xanh|Spotify|bản quyền|VCPMC|"
                      r"K-?pop|idol|showcase|Anh trai|Em xinh|Rap Việt|chèo|quan họ|cải lương|bolero|dân ca|DJ|festival|lễ hội âm")


def fetch(name, url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        raw = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    except Exception as e:  # noqa: BLE001
        print(f"[bỏ qua] {name}: {e}", file=sys.stderr)
        return []
    out = []
    for it in re.findall(r"<entry>(.*?)</entry>", raw, flags=re.S):  # Atom (YouTube)
        t = re.search(r"<title>(.*?)</title>", it, flags=re.S)
        l = re.search(r'<link rel="alternate" href="([^"]+)"', it)
        p = re.search(r"<published>(.*?)</published>", it)
        try:
            when = dt.datetime.fromisoformat(p.group(1)) if p else None
        except ValueError:
            when = None
        out.append((when, name, re.sub(r"\s+", " ", html.unescape(t.group(1) if t else "")), l.group(1) if l else ""))
    for it in re.findall(r"<item[ >](.*?)</item>", raw, flags=re.S):
        def tag(t):
            m = re.search(rf"<{t}[^>]*>(.*?)</{t}>", it, flags=re.S)
            return html.unescape(re.sub(r"<!\[CDATA\[|\]\]>", "", m.group(1))).strip() if m else ""
        title, link, pub = tag("title"), tag("link"), tag("pubDate")
        try:
            when = email.utils.parsedate_to_datetime(pub)
            if when.tzinfo is None:
                when = when.replace(tzinfo=dt.timezone(dt.timedelta(hours=7)))
        except Exception:  # noqa: BLE001
            when = None
        out.append((when, name, re.sub(r"\s+", " ", title), link))
    if not out:
        print(f"[bỏ qua] {name}: 0 bài", file=sys.stderr)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", default="vn", help="vn,biz,intl,kpop (phẩy)")
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--grep", default="", help="regex lọc thêm theo tiêu đề")
    ap.add_argument("--all", action="store_true", help="vn: không lọc từ khoá âm nhạc")
    ap.add_argument("--dupes", action="store_true", help="đánh dấu tin trùng chủ thể bài TNC 30 ngày")
    a = ap.parse_args()
    feeds = [(g, n, u) for g in a.group.split(",") for n, u in FEEDS.get(g.strip(), [])]
    with ThreadPoolExecutor(12) as ex:
        res = list(ex.map(lambda f: (f[0], fetch(f[1], f[2])), feeds))
    now = dt.datetime.now(dt.timezone.utc)
    vn_tz = dt.timezone(dt.timedelta(hours=7))
    rows, seen = [], set()
    for g, items in res:
        for when, name, title, link in items:
            if when and (now - when).total_seconds() > a.hours * 3600:
                continue
            if g == "vn" and not a.all and not VN_MUSIC.search(title):
                continue
            if "/shorts/" in link:
                continue
            if a.grep and not re.search(a.grep, title, flags=re.I):
                continue
            key = title.lower()[:60]
            if key in seen:
                continue
            seen.add(key)
            rows.append((when or now, name, title, link))
    rows.sort(key=lambda r: r[0], reverse=True)
    subjects = {}
    if a.dupes:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import common  # noqa: E402
        try:
            subjects = common.recent_subjects(30)
        except Exception as e:  # noqa: BLE001
            print(f"[dupes] không đọc được bài gần đây: {e}", file=sys.stderr)
    for when, name, title, link in rows:
        mark = ""
        if subjects:
            low = title.lower()
            hit = next((slug for subj, slug in subjects.items() if subj in low), None)
            mark = f" [ĐÃ CÓ BÀI: {hit}]" if hit else ""
        print(f"{when.astimezone(vn_tz):%d/%m %H:%M} | {name} | {title[:140]} | {link}{mark}")
    print(f"# {len(rows)} mục", file=sys.stderr)


if __name__ == "__main__":
    main()
