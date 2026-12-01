#!/usr/bin/env python3
"""Lấy TỔNG lượt nghe Spotify từng bài của danh sách nghệ sĩ (kworb artist _songs).

Dùng cho bảng TNC Selects: lượt nghe tuần = chênh lệch tổng giữa 2 lần lấy,
quy về 7 ngày. Spotify Web API chính thức KHÔNG trả lượt nghe, nên dùng kworb.

Vào:  file văn bản, mỗi dòng "<spotify_artist_id>|<tên>"
Ra:   JSON {"fetched": "YYYY-MM-DD", "artists": {id: {"name", "updated",
       "tracks": {track_id: [title, total, daily, featured]}}}}
      featured = 1 nếu nghệ sĩ chỉ là khách mời (dấu * trên kworb), 0 nếu là nghệ sĩ chính
Dùng: python3 kworb_spotify_totals.py artists.txt out.json
"""
import html, json, re, sys, time, datetime, urllib.request

ROW = re.compile(r'<tr><td class="text"><div>(\*\s*)?<a href="https://open\.spotify\.com/track/([A-Za-z0-9]{22})"[^>]*>(.*?)</a></div></td><td>([\d,]+)</td><td>([\d,]*)</td></tr>')
UPD = re.compile(r"Last updated: (\d{4})/(\d{2})/(\d{2})")


def fetch(aid):
    req = urllib.request.Request(f"https://kworb.net/spotify/artist/{aid}_songs.html",
                                 headers={"User-Agent": "TNCChartBot/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            pass
        time.sleep(3 * (attempt + 1))
    return None


def main(src, dst):
    out = {"fetched": datetime.date.today().isoformat(), "artists": {}}
    missing = []
    for line in open(src, encoding="utf-8"):
        if "|" not in line:
            continue
        aid, name = line.rstrip("\n").split("|", 1)
        page = fetch(aid.strip())
        time.sleep(1)
        if not page:
            missing.append(name)
            continue
        m = UPD.search(page)
        tracks = {}
        for star, tid, title, total, daily in ROW.findall(page):
            tracks[tid] = [html.unescape(title), int(total.replace(",", "")),
                           int(daily.replace(",", "") or 0), 1 if star else 0]
        out["artists"][aid.strip()] = {"name": name,
                                       "updated": "-".join(m.groups()) if m else None,
                                       "tracks": tracks}
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"ok {len(out['artists'])} nghệ sĩ, thiếu {len(missing)}: {', '.join(missing)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
