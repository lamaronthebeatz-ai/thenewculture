#!/usr/bin/env python3
"""Rà soát chất lượng N ngày gần nhất → bảng điểm theo PLAYBOOK §9 + danh sách lỗi cần sửa.

Dùng:  python3 scripts/newsdesk/audit_week.py [--days 7] [--no-live] > audit.json
Đọc bài qua REST công khai; kiểm mỗi bài bằng lint_article (loại bài suy từ slug/chuyên mục),
ảnh bìa (có/không, credit đúng mẫu), link nội bộ, trang thật (HTTP 200, markdown thô).
Không sửa gì — lịch rà soát tuần đọc kết quả rồi mới quyết định sửa.
"""
import argparse
import collections
import datetime as dt
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from lint_article import lint  # noqa: E402

TARGETS = {"lint_error_articles": 0, "banned_phrase_hits": 0, "cover_ok_pct": 90, "length_ok_pct": 90,
           "avg_external_links": 4, "internal_link_pct": 80, "live_errors": 0, "days_without_vn": 0}


def guess_type(a, words):
    s, cat = a["slug"], (a.get("categories") or {}).get("slug", "")
    if s.startswith("ban-tin-cong-nghiep-am-nhac"):
        return "ban-tin"
    if re.match(r"tnc-selects-viet-tuan", s):
        return "bxh-viet"
    if re.match(r"tnc-selects-(underground-|indie-)?tuan", s):
        return "bxh-ug"
    if re.match(r"tnc-selects-viet-thang", s):
        return "bxh-thang-viet"
    if re.match(r"tnc-selects-(underground-|indie-)?thang", s):
        return "bxh-thang-ug"
    if cat == "danh-gia-album":
        return "review-album"
    if cat == "danh-gia-single-mv":
        return "review-single"
    if cat == "danh-gia-live":
        return "review-live"
    # Bài thường: chọn khung độ dài khớp số chữ trong 3 loại tin / phân tích / chuyên sâu (sửa lỗi chấm sai
    # 11, 13, 14/12 khi đoán loại theo chuyên mục — họp tòa soạn 17/12/2026). Ngoài mọi khung → loại gần nhất.
    for kind in ("tin", "phan-tich", "chuyen-sau"):
        lo, hi = common.LENGTH[kind]
        if lo <= words <= hi * 1.1:
            return kind
    return "tin" if words < common.LENGTH["tin"][0] else "chuyen-sau"


def is_vn(a):
    tags = {(t.get("tags") or {}).get("slug") for t in a.get("article_tags") or []}
    return "viet-nam" in tags


def live(slug):
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{common.SITE}/article-{slug}.html",
                                                           headers={"User-Agent": "TNCNewsdeskBot/1.0"}), timeout=30) as r:
            html = r.read().decode("utf-8", "replace")
            main = html.split("<main", 1)[-1]
            raw = bool(re.search(r"\]\((https?://|article-|nghe-si-|bxh)", main) or re.search(r"\|\s*:?-{3,}", main))
            return r.status, raw
    except Exception as e:
        return getattr(e, "code", 0), False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--no-live", action="store_true")
    a = ap.parse_args()
    since = (dt.datetime.utcnow() - dt.timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%S")
    rows = common.rest("articles", "select=slug,title,dek,body,cover_image_url,cover_credit,published_at,"
                       "categories(slug),article_tags(tags(slug))&status=eq.published&deleted_at=is.null"
                       f"&published_at=gte.{since}&order=published_at.desc")
    per, issues = [], []
    banned_hits = 0
    vn_days, all_days = set(), set()
    for r in rows:
        body = r.get("body") or ""
        words = common.word_count(body)
        kind = guess_type(r, words)
        res = lint(body, kind, r["title"], r.get("dek") or "", r["slug"])
        # thiếu link nội bộ đã đo riêng bằng internal_link_pct → không tính vào lint_error_articles
        res["errors"] = [e for e in res["errors"] if not e.startswith("link nội bộ:")]
        banned = [e for e in res["errors"] if e.startswith("cụm cấm")]
        banned_hits += len(banned)
        lo, hi = common.LENGTH[kind]
        cover = r.get("cover_image_url") or ""
        credit = r.get("cover_credit") or ""
        editor_upload = "/storage/v1/object/" in cover or cover.startswith("/uploads/")  # ảnh ban biên tập/nghệ sĩ cung cấp lưu trong site
        cover_ok = bool(cover) and (editor_upload or bool(re.match(r"^Ảnh( minh họa)?: .+\(https?://", credit)))
        generic_cover = credit.startswith("Ảnh minh họa")
        internal = len(re.findall(r"\]\((article-|nghe-si-|bxh)", body))
        day = (dt.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00")) + dt.timedelta(hours=7)).date()
        all_days.add(day)
        if is_vn(r):
            vn_days.add(day)
        album = "```album-json" in body  # bài dạng album (Rev 36): độ dài nằm trong lời giới thiệu từng track → không chấm khung độ dài
        if album:
            kind = "album"
        item = {"slug": r["slug"], "type": kind, "words": words, "length_ok": album or lo <= words <= hi * 1.1,
                "external_links": res["info"]["external_links"], "internal_links": internal, "cover_ok": cover_ok,
                "generic_cover": generic_cover, "errors": res["errors"], "warnings": len(res["warnings"]), "vn": is_vn(r), "date": str(day)}
        if not a.no_live:
            item["http"], item["raw_markdown"] = live(r["slug"])
        per.append(item)
        if res["errors"]:
            issues.append(f"{r['slug']}: " + "; ".join(res["errors"][:3]))
        if not cover_ok:
            issues.append(f"{r['slug']}: thiếu ảnh bìa hoặc credit Wikimedia sai mẫu")
        elif editor_upload and not credit:
            issues.append(f"{r['slug']}: (nhẹ) ảnh do ban biên tập tải lên chưa có dòng credit")
        if not a.no_live and (item["http"] != 200 or item["raw_markdown"]):
            issues.append(f"{r['slug']}: trang lỗi (HTTP {item['http']}, markdown thô={item['raw_markdown']})")
    n = len(per) or 1
    non_chart = [p for p in per if not p["type"].startswith("bxh")] or [{"external_links": 0}]
    score = {
        "articles": len(per),
        "lint_error_articles": sum(1 for p in per if p["errors"]),
        "banned_phrase_hits": banned_hits,
        "cover_ok_pct": round(100 * sum(p["cover_ok"] and not p["generic_cover"] for p in per) / n),
        "generic_cover_articles": [p["slug"] for p in per if p["generic_cover"]],
        "length_ok_pct": round(100 * sum(p["length_ok"] for p in per) / n),
        "avg_external_links": round(sum(p["external_links"] for p in non_chart) / len(non_chart), 1),
        "internal_link_pct": round(100 * sum(1 for p in per if p["internal_links"]) / n),
        "live_errors": 0 if a.no_live else sum(1 for p in per if p.get("http") != 200 or p.get("raw_markdown")),
        "days_without_vn": len(all_days - vn_days),
        "by_type": dict(collections.Counter(p["type"] for p in per)),
        "vn_share_pct": round(100 * sum(p["vn"] for p in per) / n),
    }
    verdict = {}
    for k, tgt in TARGETS.items():
        v = score[k]
        good = v >= tgt if k in ("cover_ok_pct", "length_ok_pct", "avg_external_links", "internal_link_pct") else v <= tgt
        verdict[k] = "đạt" if good else "chưa đạt"
    print(json.dumps({"window_days": a.days, "score": score, "targets": TARGETS, "verdict": verdict,
                      "issues": issues, "articles": per}, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
