#!/usr/bin/env python3
"""Thu số liệu cho báo cáo hằng ngày của TNC (in JSON ra stdout).

Nguồn (token do proxy của môi trường tự gắn — không có token trong code):
  - Facebook Page (graph.facebook.com): người theo dõi, insights Page theo ngày,
    insights từng post trong N ngày (cần read_insights, pages_read_user_content).
  - Cloudflare Web Analytics (api.cloudflare.com, GraphQL): lượt xem trang,
    lượt truy cập, trang được xem nhiều, nguồn giới thiệu, quốc gia.
    Cần --cf-account và --cf-site (site tag của Web Analytics).
  - GitHub Actions: các lần build gần nhất (qua `gh api`).
Phần nào thiếu quyền thì ghi lỗi vào JSON, không dừng.

Dùng: python3 scripts/report/daily_metrics.py [--days 1] [--cf-account ID --cf-site TAG]
"""
import argparse, datetime as dt, json, os, subprocess, sys, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "social"))

GRAPH = "https://graph.facebook.com/v21.0"
PAGE_ID = "1069205212951720"
PAGE_METRICS = ["page_post_engagements", "page_views_total", "page_follows",
                "page_daily_follows_unique", "page_media_view", "page_total_media_view_unique"]
POST_METRICS = ["post_clicks", "post_media_view", "post_total_media_view_unique",
                "post_reactions_by_type_total"]


def http_json(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        return json.load(urllib.request.urlopen(req, timeout=40))
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except Exception:
            return {"error": {"message": f"HTTP {e.code}"}}
    except Exception as e:
        return {"error": {"message": str(e)}}


PAGE_TOKEN = None  # Page token đổi từ User token của proxy (không in ra)


def fb(path, **params):
    if PAGE_TOKEN:
        params["access_token"] = PAGE_TOKEN
    return http_json(f"{GRAPH}/{path}?" + urllib.parse.urlencode(params))


def facebook(days):
    global PAGE_TOKEN
    try:
        import fb_post
        PAGE_TOKEN = fb_post.page_token()
    except BaseException as e:  # page_token() có thể sys.exit khi token lỗi
        PAGE_TOKEN = None
        print(f"page token: {type(e).__name__}", file=sys.stderr)
    out = {"page": fb(PAGE_ID, fields="fan_count,followers_count")}
    since = int((dt.datetime.utcnow() - dt.timedelta(days=days + 1)).timestamp())
    ins = {}
    for m in PAGE_METRICS:
        r = fb(f"{PAGE_ID}/insights", metric=m, period="day", since=since,
               until=int(dt.datetime.utcnow().timestamp()))
        ins[m] = r.get("error", {}).get("message") if "error" in r else \
            [{"date": v.get("end_time", "")[:10], "value": v.get("value")} for d in r.get("data", []) for v in d.get("values", [])]
    out["page_insights"] = ins
    posts = fb(f"{PAGE_ID}/posts", limit=25, since=since - 6 * 86400,
               fields="id,created_time,message,permalink_url,shares,attachments{url,title}")
    if "error" in posts:
        out["posts_error"] = posts["error"].get("message")
        return out
    rows = []
    for p in posts.get("data", []):
        row = {"id": p["id"], "created": p.get("created_time"), "permalink": p.get("permalink_url"),
               "text": (p.get("message") or "")[:90],
               "link": ((p.get("attachments") or {}).get("data") or [{}])[0].get("url"),
               "shares": (p.get("shares") or {}).get("count", 0)}
        # Like/bình luận cần pages_read_user_content — gọi riêng để thiếu quyền không làm hỏng cả danh sách
        rc = fb(p["id"], fields="reactions.summary(true).limit(0),comments.summary(true).limit(0)")
        if "error" in rc:
            out["reactions_error"] = rc["error"].get("message")
        else:
            row["reactions"] = rc.get("reactions", {}).get("summary", {}).get("total_count")
            row["comments"] = rc.get("comments", {}).get("summary", {}).get("total_count")
        r = fb(f"{p['id']}/insights", metric=",".join(POST_METRICS))
        if "error" in r:
            row["insights_error"] = r["error"].get("message")
        else:
            for d in r.get("data", []):
                row[d["name"]] = (d.get("values") or [{}])[0].get("value")
        rows.append(row)
    out["posts"] = rows
    return out


def cloudflare(account, site, days):
    if not (account and site):
        return {"error": "chưa cấu hình (thiếu --cf-account / --cf-site)"}
    # gồm cả HÔM NAY (ngày UTC; báo cáo 21:23 VN = 14:23 UTC) — trước đây date_lt bỏ sót hôm nay
    end = dt.datetime.utcnow().date()
    start = end - dt.timedelta(days=days - 1)
    flt = {"AND": [{"date_geq": str(start)}, {"date_leq": str(end)}, {"siteTag": site}]}
    q = """query($a:String!,$f:AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject){viewer{accounts(filter:{accountTag:$a}){
      total: rumPageloadEventsAdaptiveGroups(filter:$f,limit:1){count sum{visits}}
      byDay: rumPageloadEventsAdaptiveGroups(filter:$f,limit:31,orderBy:[date_ASC]){count sum{visits} dimensions{date}}
      pages: rumPageloadEventsAdaptiveGroups(filter:$f,limit:15,orderBy:[count_DESC]){count dimensions{requestPath}}
      refs: rumPageloadEventsAdaptiveGroups(filter:$f,limit:10,orderBy:[count_DESC]){count dimensions{refererHost}}
      countries: rumPageloadEventsAdaptiveGroups(filter:$f,limit:8,orderBy:[count_DESC]){count dimensions{countryName}}
      devices: rumPageloadEventsAdaptiveGroups(filter:$f,limit:5,orderBy:[count_DESC]){count dimensions{deviceType}}
    }}}"""
    body = json.dumps({"query": q, "variables": {"a": account, "f": flt}}).encode()
    r = http_json("https://api.cloudflare.com/client/v4/graphql", data=body,
                  headers={"Content-Type": "application/json"})
    if r.get("errors"):
        return {"error": r["errors"]}
    acc = ((r.get("data") or {}).get("viewer") or {}).get("accounts") or [{}]
    return {"range": [str(start), str(end)], **acc[0]}


def builds():
    try:
        s = subprocess.run(["gh", "api", "repos/lamaronthebeatz-ai/thenewculture/actions/runs?per_page=20",
                            "--jq", "[.workflow_runs[]|{event,conclusion,created_at}]"],
                           capture_output=True, text=True, timeout=60)
        return json.loads(s.stdout or "[]")
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=1)
    ap.add_argument("--cf-account")
    ap.add_argument("--cf-site")
    a = ap.parse_args()
    print(json.dumps({"generated_utc": dt.datetime.utcnow().isoformat(timespec="minutes"),
                      "facebook": facebook(a.days),
                      "cloudflare": cloudflare(a.cf_account, a.cf_site, a.days),
                      "builds": builds()}, ensure_ascii=False, indent=1))
