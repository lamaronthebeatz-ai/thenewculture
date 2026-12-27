#!/usr/bin/env python3
"""CƠ CHẾ CHẤM ĐIỂM REVIEWS của TNC (Chủ nhiệm duyệt 18/12/2026) — dùng cho Ban Phê bình (bàn R, desks/R-phe-binh.md).

Thang công khai 0.0–10.0 (1 chữ số thập phân), nhãn theo bảng Chủ nhiệm duyệt. Điểm cuối = trung bình có trọng số
của 5 tiêu chí; MỖI tiêu chí phải có căn cứ kiểm chứng được (evidence: link/dữ kiện). Tiêu chí không đủ căn cứ ghi
"na" → bị loại và trọng số chia lại; còn < 3 tiêu chí có căn cứ → phải bổ sung căn cứ; từ 27/12/2026 không đăng review không điểm.

  python3 scripts/newsdesk/review_score.py rubric <file.json>          # tính điểm + kiểm hiệu chuẩn
  python3 scripts/newsdesk/review_score.py spotify "<tên album nghệ sĩ>" | --album <id/url>   # dữ kiện phát hành chính thức
  python3 scripts/newsdesk/review_score.py sql <file.json> --slug <slug> # SQL upsert bảng reviews (pipe vào db.py -x)
  python3 scripts/newsdesk/review_score.py stats                       # phân bố điểm đã đăng

file.json: {"release_title","artist","genres":[slug…],"release_date":"YYYY-MM-DD","release_info","label":"<hãng đĩa từ spotify>","related":[…],
            "spotify":"https://open.spotify.com/album/…","artwork_url":"https://i.scdn.co/…",
            "criteria":{"concept":{"score":7.5,"evidence":"…"}, "writing":{…}, "production":{…},
                        "performance":{…} | "na", "impact":{…}}}
"""
import argparse, json, os, re, statistics, subprocess, sys, urllib.parse, urllib.request

CRITERIA = {  # trọng số — thay đổi cần Chủ nhiệm duyệt
    "concept": (0.20, "Ý tưởng & tính nhất quán", "chủ đề, cấu trúc, thứ tự bài, độ dài hợp lý, mạch kể"),
    "writing": (0.25, "Sáng tác & ca từ", "giai điệu/hòa âm khi có tài liệu, ca từ chính thức, hình ảnh, kỹ thuật vần/flow được ghi nhận"),
    "production": (0.20, "Sản xuất & phối khí", "credit sản xuất/phối/mix/master, nhạc cụ, chất liệu, sample — theo tài liệu chính chủ"),
    "performance": (0.20, "Trình diễn & bản sắc", "giọng/flow/biểu diễn theo bản live/MV chính thức, phỏng vấn, mô tả có nguồn"),
    "impact": (0.15, "Độc đáo & đóng góp", "vị trí trong sự nghiệp nghệ sĩ, dòng nhạc, scene Việt; điều mới so với tiền lệ"),
}
SCALE = [(9.0, "Xuất sắc đặc biệt"), (8.0, "Rất xuất sắc"), (7.0, "Tốt"), (6.0, "Khá"), (5.0, "Trung bình"),
         (4.0, "Dưới trung bình"), (3.0, "Yếu"), (2.0, "Kém"), (0.0, "Rất kém")]
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.py")


def label(s):
    return next(l for lo, l in SCALE if s >= lo)


def db_q(sql):
    r = subprocess.run([sys.executable, DB, "-q", sql], capture_output=True, text=True, timeout=120)
    line = next((l for l in r.stdout.splitlines() if l.startswith("{")), "{}")
    return json.loads(line).get("x")


def published_scores():
    try:
        return [float(x) for x in (db_q("select json_agg(score) x from reviews where score is not null") or [])]
    except Exception:  # noqa: BLE001
        return []


def compute(rub):
    if rub.get("no_score"):  # bỏ từ 27/12/2026: Chủ nhiệm yêu cầu MỌI review đều chấm điểm (kể cả Track-by-track/Producer)
        sys.exit("no_score không còn được phép (Chủ nhiệm 27/12/2026): mọi định dạng review đều chấm điểm — bỏ khóa no_score")
    crit, used, problems = rub.get("criteria") or {}, {}, []
    for k, (w, name, _) in CRITERIA.items():
        c = crit.get(k)
        if c in (None, "na") or (isinstance(c, dict) and c.get("score") is None):
            problems.append(f"{name}: không đủ căn cứ → loại khỏi điểm")
            continue
        ev = (c.get("evidence") or "").strip()
        if len(ev) < 40 or not re.search(r"https?://|kênh|credit|tracklist|phỏng vấn|lời bài|mô tả", ev, re.I):
            problems.append(f"{name}: căn cứ quá mỏng (cần link/dữ kiện cụ thể) → loại khỏi điểm")
            continue
        sc = float(c["score"])
        if not 0 <= sc <= 10:
            sys.exit(f"{name}: điểm {sc} ngoài 0–10")
        used[k] = (w, sc)
    if len(used) < 3:
        return None, problems + ["< 3 tiêu chí có căn cứ → chưa chấm được: bổ sung căn cứ tới khi đủ ≥ 3 tiêu chí (không đăng review không điểm)"], used
    tw = sum(w for w, _ in used.values())
    score = round(sum(w * s for w, s in used.values()) / tw + 1e-9, 1)
    return score, problems, used


def calibration(score):
    hist = published_scores()
    warn = []
    if score >= 9.0:
        warn.append("≥ 9.0 'Xuất sắc đặc biệt': hiếm (mục tiêu ≤ 5% số bài/năm) — phải nêu lý do trong bài, TBT xác nhận")
    elif score >= 8.5:
        warn.append("≥ 8.5: TBT xác nhận trước khi đăng (ghi trong runlog)")
    if hist:
        hi = [s for s in hist if s >= 9.0]
        if score >= 9.0 and len(hist) >= 10 and (len(hi) + 1) / (len(hist) + 1) > 0.05:
            warn.append(f"đã có {len(hi)}/{len(hist)} bài ≥ 9.0 — vượt tỷ lệ hiếm")
        last = hist[-20:]
        mean = statistics.mean(last + [score])
        if len(last) >= 8 and mean > 7.8:
            warn.append(f"lạm phát điểm: trung bình 20 bài gần nhất {mean:.2f} > 7.8 (mục tiêu trung vị ~6.8–7.2)")
    return warn, hist


def cmd_rubric(a):
    rub = json.load(open(a.file, encoding="utf-8"))
    score, problems, used = compute(rub)
    out = {"score": score, "label": label(score) if score is not None else None, "problems": problems,
           "breakdown": {CRITERIA[k][1]: s for k, (_, s) in used.items()}}
    if score is not None:
        out["calibration"], hist = calibration(score)
        out["published_n"] = len(hist)
    print(json.dumps(out, ensure_ascii=False, indent=1))


def spotify_token():
    req = urllib.request.Request("https://accounts.spotify.com/api/token", data=b"grant_type=client_credentials", method="POST")
    return json.load(urllib.request.urlopen(req, timeout=30))["access_token"]


def sp_get(path, tok):
    req = urllib.request.Request("https://api.spotify.com/v1/" + path, headers={"Authorization": f"Bearer {tok}"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def cmd_spotify(a):
    tok = spotify_token()
    if a.album:
        aid = re.sub(r".*album[/:]", "", a.album).split("?")[0]
    else:
        res = sp_get("search?" + urllib.parse.urlencode({"q": a.query, "type": "album", "market": "VN", "limit": 5}), tok)
        items = res.get("albums", {}).get("items", [])
        for it in items:
            print(f"- {it['name']} | {', '.join(x['name'] for x in it['artists'])} | {it['album_type']} {it['release_date']} | {it['external_urls']['spotify']}")
        if not items:
            sys.exit("không tìm thấy")
        aid = items[0]["id"]
    al = sp_get(f"albums/{aid}?market=VN", tok)
    tracks = [{"n": t["track_number"], "title": t["name"], "artists": [x["name"] for x in t["artists"]],
               "len": f"{t['duration_ms'] // 60000}:{t['duration_ms'] // 1000 % 60:02d}", "explicit": t["explicit"]}
              for t in al["tracks"]["items"]]
    total = sum(t["duration_ms"] for t in al["tracks"]["items"]) // 1000
    print(json.dumps({"release_title": al["name"], "artist": ", ".join(x["name"] for x in al["artists"]),
                      "type": al["album_type"], "release_date": al["release_date"], "label": al.get("label"),
                      "copyrights": [c["text"] for c in al.get("copyrights", [])], "total_tracks": al["total_tracks"],
                      "runtime": f"{total // 60}:{total % 60:02d}", "artwork_url": al["images"][0]["url"] if al["images"] else "",
                      "spotify": al["external_urls"]["spotify"], "tracks": tracks}, ensure_ascii=False, indent=1))


def q(s):
    return "null" if s in (None, "") else "'" + str(s).replace("'", "''") + "'"


def cmd_sql(a):
    rub = json.load(open(a.file, encoding="utf-8"))
    score, problems, used = compute(rub)
    extra = {"rubric": {k: rub["criteria"].get(k) for k in CRITERIA}, "rubric_used": list(used),
             "spotify": rub.get("spotify") or None, "label": rub.get("label") or None,
             "artwork_credit": rub.get("artwork_credit") or (f"Ảnh bìa chính thức: {rub['artist']} (Spotify)" if rub.get("artwork_url") else None)}
    arr = lambda xs: "array[" + ",".join(q(x) for x in xs) + "]::text[]" if xs else "'{}'::text[]"
    print(f"""insert into reviews (article_id, release_title, artist_name, artwork_url, genres, release_date, release_info, score, related_artists, extra)
select id, {q(rub['release_title'])}, {q(rub['artist'])}, {q(rub.get('artwork_url'))}, {arr(rub.get('genres', []))},
       {q(rub.get('release_date'))}::date, {q(rub.get('release_info'))}, {score if score is not None else 'null'}, {arr(rub.get('related', []))},
       {q(json.dumps(extra, ensure_ascii=False))}::jsonb
from articles where slug={q(a.slug)}
on conflict (article_id) do update set release_title=excluded.release_title, artist_name=excluded.artist_name,
  artwork_url=excluded.artwork_url, genres=excluded.genres, release_date=excluded.release_date, release_info=excluded.release_info,
  score=excluded.score, related_artists=excluded.related_artists, extra=reviews.extra || excluded.extra;""")
    if problems:
        print("-- " + " | ".join(problems), file=sys.stderr)


def cmd_stats(a):
    hist = published_scores()
    if not hist:
        print("chưa có điểm"); return
    print(json.dumps({"n": len(hist), "median": statistics.median(hist), "mean": round(statistics.mean(hist), 2),
                      ">=9": sum(s >= 9 for s in hist), "<5": sum(s < 5 for s in hist),
                      "by_label": {l: sum(label(s) == l for s in hist) for _, l in SCALE}}, ensure_ascii=False, indent=1))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("rubric"); p.add_argument("file"); p.set_defaults(fn=cmd_rubric)
    p = sub.add_parser("spotify"); p.add_argument("query", nargs="?", default=""); p.add_argument("--album", default=""); p.set_defaults(fn=cmd_spotify)
    p = sub.add_parser("sql"); p.add_argument("file"); p.add_argument("--slug", required=True); p.set_defaults(fn=cmd_sql)
    p = sub.add_parser("stats"); p.set_defaults(fn=cmd_stats)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
