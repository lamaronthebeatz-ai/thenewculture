#!/usr/bin/env python3
"""Dò trùng đề tài trước khi nhận/giao (họp tòa soạn 17/12/2026, phương án 6).

  python3 scripts/newsdesk/dupe_check.py "MEOMURU" ["Y-Fest 2026" …] [--days 30]
In mỗi chủ thể: TRÙNG → slug bài đã có (chỉ viết tiếp khi có diễn biến MỚI, góc mới, link về bài cũ) hoặc "chưa có bài".
Thoát 1 khi có ít nhất một chủ thể trùng.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("subject", nargs="+")
ap.add_argument("--days", type=int, default=30)
a = ap.parse_args()
hit = False
for s in a.subject:
    d = common.find_dupes(s, a.days)
    if d:
        hit = True
        print(f"TRÙNG  {s}: " + ", ".join(f"{slug} (tag '{n}')" for n, slug in d))
    else:
        print(f"OK     {s}: chưa có bài trong {a.days} ngày")
sys.exit(1 if hit else 0)
