#!/usr/bin/env python3
"""Chạy SQL trên Supabase TNC qua REST RPC `tnc_exec` — thay cho MCP execute_sql trong các phiên tự động.

Khóa bí mật Supabase do proxy gắn vào header `apikey` (Network secrets, host fbszztwnkyvvrrstpcmr.supabase.co):
KHÔNG tự thêm/in khóa — script gửi giá trị giả, proxy thay bằng khóa thật.

Dùng:
  python3 scripts/newsdesk/db.py -q "select slug from articles limit 3"        # truy vấn trả bảng (JSON gọn)
  python3 scripts/newsdesk/db.py -x -f pub.sql                                 # chạy lệnh ghi (nhiều câu, không trả bảng)
  python3 scripts/newsdesk/make_sql.py spec.json | python3 scripts/newsdesk/db.py -x   # đăng bài thẳng, không dán SQL
  python3 scripts/newsdesk/runlog.py --job desk-a ... | python3 scripts/newsdesk/db.py -x
-q: 1 câu SELECT (hoặc WITH … SELECT), in mỗi dòng 1 JSON (--max N dòng, mặc định 200).
-x: chạy nguyên văn (được nhiều câu, kể cả insert … returning) — in "ok" hoặc lỗi.
"""
import argparse, json, sys, urllib.error, urllib.request

URL = "https://fbszztwnkyvvrrstpcmr.supabase.co/rest/v1/rpc/tnc_exec"


def run(q, ret):
    body = json.dumps({"q": q, "ret": ret}).encode()
    req = urllib.request.Request(URL, data=body, method="POST", headers={
        "apikey": "proxy-injects-secret", "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "ignore")
        sys.exit(f"LỖI SQL ({e.code}): {msg[:800]}")


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("-q", "--query", nargs="?", const="-", help="SELECT (chuỗi, hoặc '-' đọc stdin)")
    g.add_argument("-x", "--exec", nargs="?", const="-", help="lệnh ghi (chuỗi, hoặc '-' đọc stdin)")
    ap.add_argument("-f", "--file", help="đọc SQL từ file")
    ap.add_argument("--max", type=int, default=200)
    a = ap.parse_args()
    ret = a.query is not None
    sql = a.query if ret else a.exec
    if a.file:
        sql = open(a.file, encoding="utf-8").read()
    elif sql == "-":
        sql = sys.stdin.read()
    sql = sql.strip()
    if not sql:
        sys.exit("LỖI: SQL rỗng (make_sql/runlog lỗi trước đó?) — không chạy gì.")
    if ret:
        sql = sql.rstrip(";")
        rows = run(sql, True)
        for r in rows[: a.max]:
            print(json.dumps(r, ensure_ascii=False, default=str))
        if len(rows) > a.max:
            print(f"# … còn {len(rows) - a.max} dòng", file=sys.stderr)
        print(f"# {len(rows)} dòng", file=sys.stderr)
    else:
        print(json.dumps(run(sql, False), ensure_ascii=False))


if __name__ == "__main__":
    main()
