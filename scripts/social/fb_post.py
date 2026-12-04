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
  python3 scripts/social/fb_post.py --check      # chỉ kiểm tra token/quyền/hạn dùng
"""
import argparse, json, sys, time, urllib.error, urllib.parse, urllib.request

GRAPH = "https://graph.facebook.com/v21.0"
PAGE_ID = "1069205212951720"
SITE = "https://thenewculture.pages.dev"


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


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--slug")
    ap.add_argument("--message-file")
    ap.add_argument("--at", help="hẹn giờ đăng, giờ Việt Nam HH:MM")
    a = ap.parse_args()
    if a.check:
        check()
    else:
        post(a.slug, open(a.message_file, encoding="utf-8").read().strip(), a.at)
