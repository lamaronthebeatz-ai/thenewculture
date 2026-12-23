#!/usr/bin/env python3
"""Đăng 1 bài lên Facebook Page The New Culture (Graph API).

Token KHÔNG nằm trong code: proxy của môi trường tự gắn header
`Authorization: Bearer <token>` cho graph.facebook.com (Network secrets).
Token đó có thể là Page token (đăng thẳng) hoặc User token có quyền
pages_manage_posts (script tự đổi sang Page token qua /me/accounts,
không in token ra).

Dùng:
  python3 scripts/social/fb_post.py --slug <article-slug> --message-file msg.txt
  python3 scripts/social/fb_post.py --slug <slug> --message-file msg.txt --at 19:30
        # hẹn giờ đăng (giờ Việt Nam, HH:MM hôm nay; nếu giờ đã qua hoặc còn < 15 phút
        # thì dời sang ngày mai). Facebook yêu cầu giờ hẹn cách hiện tại 10 phút – 30 ngày.
  python3 scripts/social/fb_post.py --slug <slug> --message-file msg.txt --at 19:30 \
        --images a.png b.png c.png
        # post ảnh một bài: tạo THẺ TIN bằng node scripts/social/news_card.js --slug <slug> --out card.png (mẫu A, 23/12/2026)
        # post nhiều ảnh (album, tối đa 10) thay cho post link: Facebook ưu tiên
        # hiển thị ảnh hơn link. Link bài KHÔNG tự thêm — đặt link trong message.
  python3 scripts/social/fb_post.py --slug <slug> --message-file msg.txt --at 19:15 --format auto
        # --format link  : post link (mặc định cũ)
        # --format photo : post ẢNH BÌA của bài (og:image đã mirror trên site); chữ KHÔNG có
        #                  link/credit — link bài ở bình luận đầu tiên (đăng ngay: tự bình luận;
        #                  hẹn giờ: lịch "FB link comments" chạy `--comment <post_id> --slug <slug>`)
        # --format auto  : thử nghiệm xen kẽ (PLAYBOOK §7b) — ngược định dạng của post gần nhất
        #                  (đã đăng hoặc đang hẹn giờ) để so lượt xem/reach 2 dạng
  python3 scripts/social/fb_post.py --check      # chỉ kiểm tra token/quyền/hạn dùng
  python3 scripts/social/fb_post.py --stats [--days 7]
        # số liệu cho báo cáo: follower, lượt xem/tương tác Page theo ngày,
        # từng bài đã đăng (lượt xem, reaction, bình luận, share) và bài đang hẹn giờ
"""
import argparse, json, sys, time, urllib.error, urllib.parse, urllib.request

GRAPH = "https://graph.facebook.com/v21.0"
PAGE_ID = "1069205212951720"
SITE = "https://thenewculture.net"


def call(path, params=None, data=None, method=None):
    url = f"{GRAPH}/{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method=method)
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        return json.load(e)


def page_token():
    """None = token của proxy đã là Page token; ngược lại trả Page token."""
    me = call("me", {"fields": "id"})
    if "error" in me:
        sys.exit(f"LỖI token: {me['error'].get('message')}")
    if me.get("id") == PAGE_ID:
        return None
    acc = call("me/accounts", {"fields": "id,access_token"})
    for p in acc.get("data", []):
        if p["id"] == PAGE_ID:
            return p["access_token"]
    sys.exit("LỖI: token không quản lý Page The New Culture (thiếu pages_show_list/pages_manage_posts?)")


def with_tok(params, tok):
    params = dict(params or {})
    if tok:
        params["access_token"] = tok
    return params


def check():
    tok = page_token()
    if not tok:
        print("kiểu token: Page (proxy gắn thẳng) | đăng được trực tiếp")
        return
    info = call("debug_token", {"input_token": tok})
    d = info.get("data", {})
    exp = d.get("expires_at")
    print("kiểu token:", "User → Page" if tok else "Page",
          "| hợp lệ:", d.get("is_valid"),
          "| hết hạn:", "không bao giờ" if exp == 0 else time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(exp)) if exp else "?",
          "| quyền:", ",".join(d.get("scopes", [])))


def vn_time_to_unix(hhmm):
    """'19:30' giờ Việt Nam (UTC+7) -> unix time gần nhất trong tương lai (>= 15 phút nữa)."""
    import datetime as dt
    h, m = map(int, hhmm.split(":"))
    vn = dt.timezone(dt.timedelta(hours=7))
    now = dt.datetime.now(vn)
    target = now.replace(hour=h, minute=m, second=0, microsecond=0)
    if target < now + dt.timedelta(minutes=15):
        target += dt.timedelta(days=1)
    return int(target.timestamp()), target.strftime("%d/%m %H:%M")


def post(slug, message, at=None):
    tok = page_token()
    link = f"{SITE}/article-{slug}.html"
    data = {"message": message, "link": link}
    when = None
    if at:
        ts, when = vn_time_to_unix(at)
        data.update(published="false", scheduled_publish_time=str(ts))
    r = call(f"{PAGE_ID}/feed", data=with_tok(data, tok))
    if "id" not in r:
        sys.exit(f"LỖI đăng bài: {r}")
    info = call(r["id"], with_tok({"fields": "permalink_url"}, tok))
    out = {"post_id": r["id"], "permalink": info.get("permalink_url"), "link": link}
    if when:
        out["scheduled_vn"] = when
    print(json.dumps(out, ensure_ascii=False))


def _upload_photo(path, tok, temporary):
    """Tải 1 ảnh lên Page ở trạng thái chưa đăng; trả về media id."""
    import mimetypes, uuid
    fields = {"published": "false"}
    if temporary:
        fields["temporary"] = "true"  # bắt buộc với post hẹn giờ
    if tok:
        fields["access_token"] = tok
    boundary = uuid.uuid4().hex
    body = b""
    for k, v in fields.items():
        body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    ctype = mimetypes.guess_type(path)[0] or "image/png"
    with open(path, "rb") as f:
        data = f.read()
    body += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"source\"; filename=\"{path.split('/')[-1]}\"\r\n"
             f"Content-Type: {ctype}\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"{GRAPH}/{PAGE_ID}/photos", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        r = json.load(e)
    if "id" not in r:
        sys.exit(f"LỖI tải ảnh {path}: {r}")
    return r["id"]


_LAST_POST_ID = None


def post_photos(slug, message, images, at=None):
    tok = page_token()
    if not 1 <= len(images) <= 10:
        sys.exit("LỖI: --images cần 1–10 ảnh")
    ids = [_upload_photo(p, tok, temporary=bool(at)) for p in images]
    data = {"message": message}
    for i, mid in enumerate(ids):
        data[f"attached_media[{i}]"] = json.dumps({"media_fbid": mid})
    when = None
    if at:
        ts, when = vn_time_to_unix(at)
        data.update(published="false", scheduled_publish_time=str(ts))
    r = call(f"{PAGE_ID}/feed", data=with_tok(data, tok))
    if "id" not in r:
        sys.exit(f"LỖI đăng bài: {r}")
    info = call(r["id"], with_tok({"fields": "permalink_url"}, tok))
    global _LAST_POST_ID
    _LAST_POST_ID = r["id"]
    out = {"post_id": r["id"], "permalink": info.get("permalink_url"), "images": len(ids),
           "link": f"{SITE}/article-{slug}.html" if slug else None}
    if when:
        out["scheduled_vn"] = when
    print(json.dumps(out, ensure_ascii=False))


def _cover(slug):
    """Ảnh bìa đã mirror trên site (og:image) + credit từ DB (bỏ URL trong ngoặc)."""
    import re, tempfile
    url = f"{SITE}/article-{slug}.html"
    req = urllib.request.Request(url, headers={"User-Agent": "TNCNewsdeskBot/1.0"})
    html = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
    m = re.search(r'property="og:image" content="([^"]+)"', html)
    if not m or m.group(1).endswith("og-default.png"):
        sys.exit("LỖI: bài chưa có ảnh bìa riêng trên site — dùng --format link")
    img = m.group(1)
    cm = re.search(r'class="[^"]*cover-credit[^"]*"[^>]*>(.*?)<', html, re.S)
    credit = ""
    try:
        sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/newsdesk")
        import common
        row = common.rest("articles", f"select=cover_credit&slug=eq.{slug}&deleted_at=is.null")
        credit = (row[0].get("cover_credit") or "") if row else ""
    except Exception:
        credit = re.sub(r"<[^>]+>", "", cm.group(1)).strip() if cm else ""
    credit = re.sub(r"\s*\(https?://[^)]*\)\s*$", "", credit).strip()
    data = urllib.request.urlopen(urllib.request.Request(img, headers={"User-Agent": "TNCNewsdeskBot/1.0"}), timeout=60).read()
    ext = ".png" if data[:4] == b"\x89PNG" else ".jpg"
    f = tempfile.NamedTemporaryFile(suffix=ext, delete=False)
    f.write(data)
    f.close()
    return f.name, credit


def _last_format(tok):
    """Định dạng post gần nhất (đã đăng hoặc hẹn giờ): 'photo' | 'link' | None."""
    best = (0, None)
    # so theo THỜI ĐIỂM TẠO post (không theo giờ hẹn) để 2 post hẹn trong cùng tối vẫn xen kẽ
    for edge, tf in (("published_posts", "created_time"), ("scheduled_posts", "created_time")):
        r = call(f"{PAGE_ID}/{edge}", with_tok({"fields": f"{tf},attachments{{media_type,type}}", "limit": "10"}, tok))
        for p in r.get("data", []):
            t = p.get(tf)
            ts = int(t) if str(t).isdigit() else int(time.mktime(time.strptime(t[:19], "%Y-%m-%dT%H:%M:%S")))
            att = ((p.get("attachments") or {}).get("data") or [{}])[0]
            fmt = "photo" if att.get("media_type") == "photo" or att.get("type") in ("photo", "album") else "link"
            if ts > best[0]:
                best = (ts, fmt)
    return best[1]


def post_format(slug, message, fmt, at=None):
    if fmt == "auto":
        last = _last_format(page_token())
        fmt = "link" if last == "photo" else "photo"
        print(f"[format auto] post gần nhất: {last} → đăng dạng {fmt}", file=sys.stderr)
    if fmt == "link":
        return post(slug, message, at)
    # 06/12/2026 (yêu cầu chủ tạp chí): post ảnh KHÔNG chứa link/credit trong chữ.
    # Link bài đi ở BÌNH LUẬN đầu tiên: đăng ngay thì tự bình luận; hẹn giờ thì lịch
    # "FB link comments" thêm bình luận sau giờ đăng (`--comment <post_id> --slug <slug>`).
    img, _credit = _cover(slug)
    post_photos(slug, message.rstrip(), [img], at)
    if not at and _LAST_POST_ID:
        comment_link(_LAST_POST_ID, slug)


def comment_link(post_id, slug):
    """Bình luận đầu tiên chứa link bài (URL chuẩn, không đuôi .html)."""
    tok = page_token()
    r = call(f"{post_id}/comments", data=with_tok({"message": f"Đọc bài đầy đủ trên TNC: {SITE}/article-{slug}"}, tok))
    if "id" not in r:
        sys.exit(f"LỖI bình luận link: {r}")
    print(json.dumps({"post_id": post_id, "comment_id": r["id"], "slug": slug}, ensure_ascii=False))


def _vn(ts):
    return time.strftime("%d/%m %H:%M", time.gmtime(ts + 7 * 3600))


def stats(days=7):
    tok = page_token()
    pg = call(PAGE_ID, with_tok({"fields": "fan_count,followers_count"}, tok))
    out = {"followers": pg.get("followers_count"), "fans": pg.get("fan_count"), "page_daily": {}, "posts": [], "scheduled": []}
    for m in ("page_media_view", "page_total_media_view_unique", "page_post_engagements", "page_daily_follows_unique"):
        r = call(f"{PAGE_ID}/insights", with_tok({"metric": m, "period": "day", "date_preset": f"last_{days}d"}, tok))
        vals = (r.get("data") or [{}])[0].get("values", [])
        out["page_daily"][m] = {v["end_time"][:10]: v["value"] for v in vals}
    since = int(time.time()) - days * 86400
    r = call(f"{PAGE_ID}/published_posts", with_tok({"fields": "id,created_time,message,permalink_url,shares,reactions.summary(total_count),comments.summary(total_count),attachments{url,media_type,type}", "since": str(since), "limit": "50"}, tok))
    for p in r.get("data", []):
        ins = {}
        for m in ("post_media_view", "post_total_media_view_unique", "post_clicks"):
            x = call(f"{p['id']}/insights", with_tok({"metric": m}, tok))
            ins[m] = ((x.get("data") or [{}])[0].get("values") or [{}])[0].get("value")
        att = ((p.get("attachments") or {}).get("data") or [{}])[0]
        out["posts"].append({
            "format": "photo" if att.get("media_type") == "photo" or att.get("type") in ("photo", "album") else "link",
            "id": p["id"], "created": p["created_time"], "text": (p.get("message") or "")[:80].replace("\n", " "),
            "permalink": p.get("permalink_url"),
            "reactions": p.get("reactions", {}).get("summary", {}).get("total_count", 0),
            "comments": p.get("comments", {}).get("summary", {}).get("total_count", 0),
            "shares": p.get("shares", {}).get("count", 0),
            "views": ins["post_media_view"], "reach": ins["post_total_media_view_unique"], "clicks": ins["post_clicks"],
        })
    s = call(f"{PAGE_ID}/scheduled_posts", with_tok({"fields": "id,scheduled_publish_time,message", "limit": "25"}, tok))
    for p in s.get("data", []):
        ts = int(p["scheduled_publish_time"])
        item = {"id": p["id"], "at_vn": _vn(ts), "text": (p.get("message") or "")[:80].replace("\n", " ")}
        if ts < time.time() - 1800:  # quá giờ hẹn > 30 phút mà chưa lên = KẸT (vd post 14/12 12:15, dọn 17/12)
            item["stuck"] = True
            out.setdefault("stuck", []).append(p["id"])
        out["scheduled"].append(item)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--slug")
    ap.add_argument("--message-file")
    ap.add_argument("--at", help="hẹn giờ đăng, giờ Việt Nam HH:MM")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--images", nargs="+", help="đăng dạng album ảnh (1–10 file)")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--comment", metavar="POST_ID", help="thêm bình luận link bài (cần --slug) vào post đã đăng")
    ap.add_argument("--format", choices=["link", "photo", "auto"], help="định dạng post một bài (xem docstring)")
    a = ap.parse_args()
    if a.check:
        check()
    elif a.stats:
        stats(a.days)
    elif a.comment:
        comment_link(a.comment, a.slug)
    elif a.format:
        post_format(a.slug, open(a.message_file, encoding="utf-8").read().strip(), a.format, a.at)
    elif a.images:
        post_photos(a.slug, open(a.message_file, encoding="utf-8").read().strip(), a.images, a.at)
    else:
        post(a.slug, open(a.message_file, encoding="utf-8").read().strip(), a.at)
