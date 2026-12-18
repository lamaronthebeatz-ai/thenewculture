#!/usr/bin/env python3
"""Kiểm bài TRƯỚC KHI ĐĂNG. Lỗi (ERROR) → không được đăng; cảnh báo (WARN) → xem lại.

Dùng:
  python3 scripts/newsdesk/lint_article.py <body.md> --type tin|phan-tich|review-album|
        review-single|review-live|review-retro|review-tbt|review-producer|chuyen-sau|ban-tin|bxh-viet|bxh-ug|bxh-thang-viet|bxh-thang-ug
        [--title "..."] [--dek "..."] [--slug ...] [--json]
Thoát mã 1 nếu có ERROR.

Kiểm:
  - độ dài theo loại bài (cách đếm chung common.word_count)
  - cụm dẫn nguồn bị cấm (common.BANNED)
  - markdown hỏng: ngoặc link lệch, link thiếu URL, bảng lệch số cột, '](' sót
  - link nội bộ (article-/nghe-si-/bxh) trỏ tới trang có thật
  - cấu trúc: ≥ 2 H2, có 'Góc nhìn TNC' (bài tin/phân tích/review)
  - mật độ nguồn: đoạn có con số mà không có link nào (WARN)
  - câu lặp nguyên văn, đoạn quá dài, title/dek quá dài
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

NEEDS_GOC_NHIN = {"tin", "phan-tich", "review-album", "review-single", "review-live", "chuyen-sau"}
STATIC_PAGES = {"bxh.html", "bxh-nhac-viet.html", "bxh-underground.html", "bxh-indie.html",
                "bxh-thang-nhac-viet.html", "bxh-thang-underground.html", "bxh-thang-indie.html",
                "nghe-si.html", "index.html", "archive.html"}


def lint(md, kind, title="", dek="", slug=""):
    errs, warns, info = [], [], {}
    md = common.strip_charts(md)
    wc = common.word_count(md)
    info["words"] = wc
    info["read_time"] = common.read_time(md)
    lo, hi = common.LENGTH.get(kind, (0, 10**9))
    if wc < lo:
        errs.append(f"quá ngắn: {wc} từ < {lo} ({kind})")
    elif wc > hi * 1.1:
        warns.append(f"dài hơn khung: {wc} từ > {hi} ({kind})")

    for pat, label in common.BANNED:
        for m in re.finditer(pat, md, re.I):
            line = md[:m.start()].count("\n") + 1
            errs.append(f"cụm cấm {label} (dòng {line}): …{md[max(0, m.start()-40):m.end()+20]!r}…")
    for field, text in (("title", title), ("dek", dek)):
        for pat, label in common.BANNED:
            if text and re.search(pat, text, re.I):
                errs.append(f"cụm cấm {label} trong {field}")

    # markdown
    if md.count("[") != md.count("]"):
        warns.append(f"số '[' ({md.count('[')}) khác ']' ({md.count(']')})")
    for m in re.finditer(r"\]\(\s*\)", md):
        errs.append("link rỗng '[...]()'")
    # ảnh nghệ sĩ cung cấp lưu trong site: ![..](/uploads/...) là hợp lệ (07/12/2026)
    for m in re.finditer(r"(?<!!)\[[^\[\]]*\]\((?!https?://|[a-z0-9][a-z0-9-]*\.html(?:#[\w-]+)?\))([^)]*)\)", md):
        errs.append(f"link không hợp lệ (chỉ nhận https:// hoặc trang-noi-bo.html): ({m.group(1)[:60]})")
    for m in re.finditer(r"!\[[^\]]*\]\((?!https?://|/uploads/)([^)]*)\)", md):
        errs.append(f"ảnh không hợp lệ (chỉ nhận https:// hoặc /uploads/...): ({m.group(1)[:60]})")
    for blk in re.split(r"\n\s*\n", md):
        rows = [l.strip() for l in blk.strip().split("\n") if l.strip()]
        if len(rows) >= 2 and all(r.startswith("|") for r in rows):
            if not re.match(r"^\|(\s*:?-{2,}:?\s*\|)+$", rows[1]):
                errs.append(f"bảng thiếu dòng phân cách |---|: {rows[0][:50]}")
            ncol = {r.strip("|").count("|") + 1 for r in rows}
            if len(ncol) > 1:
                errs.append(f"bảng lệch số cột {sorted(ncol)}: {rows[0][:50]}")

    # link nội bộ
    internal = set(re.findall(r"\]\(([a-z0-9][a-z0-9-]*\.html)", md))
    if internal:
        try:
            have = {f"article-{s}.html" for s in common.published_slugs()}
            # bài đăng cùng lượt (make_sql nhiều spec) được coi là đã có
            have |= {f"article-{x}.html" for x in os.environ.get("TNC_BATCH_SLUGS", "").split(",") if x}
        except Exception as e:  # mạng lỗi → chỉ cảnh báo
            have = None
            warns.append(f"không kiểm được link nội bộ: {e}")
        if have is not None:
            for p in sorted(internal):
                if p.startswith("article-") and p not in have and p != f"article-{slug}.html":
                    errs.append(f"link nội bộ tới bài không tồn tại: {p}")
                elif not p.startswith(("article-", "nghe-si-")) and p not in STATIC_PAGES:
                    warns.append(f"link nội bộ lạ (kiểm tra lại): {p}")

    # tối thiểu 2 link nội bộ (PLAYBOOK §3, §9) cho bài tin/phân tích/review
    pages = {p for p in re.findall(r"\]\(((?:article-|nghe-si-|bxh)[a-z0-9-]*\.html)", md) if p != f"article-{slug}.html"}
    info["internal_links"] = len(pages)
    if kind in NEEDS_GOC_NHIN and len(pages) < 2:
        errs.append(f"link nội bộ: {len(pages)} < 2 — chạy `python3 scripts/newsdesk/suggest_links.py --file <bài.md> --tags <tag,…>` "
                    "rồi chèn link vào câu có liên quan (hoặc 'Góc nhìn TNC')")

    # cấu trúc
    h2 = re.findall(r"(?m)^## (.+)$", md)
    info["h2"] = len(h2)
    if len(h2) < 2 and kind != "bxh-ug":
        warns.append(f"chỉ có {len(h2)} H2")
    if kind in NEEDS_GOC_NHIN and not any("Góc nhìn TNC" in h for h in h2):
        warns.append("thiếu H2 'Góc nhìn TNC'")

    # mật độ nguồn
    links = len(re.findall(r"\]\(https?://", md))
    info["external_links"] = links
    paras = [p for p in re.split(r"\n\s*\n", md) if p.strip() and not p.lstrip().startswith(("#", "|"))]
    for p in paras:
        if re.search(r"\d[\d.,]*\s?(%|triệu|tỷ|nghìn|USD|đồng|lượt|vé|khán giả|bản|tuần|điểm)", p) and "](" not in p:
            warns.append(f"đoạn có số liệu nhưng không có link nguồn: {p.strip()[:70]}…")
        if len(p.split()) > 140:
            warns.append(f"đoạn quá dài ({len(p.split())} từ): {p.strip()[:50]}…")
    if kind not in ("bxh-viet", "bxh-ug", "bxh-thang-viet", "bxh-thang-ug") and links < 3:
        warns.append(f"ít link nguồn ngoài ({links})")

    # câu lặp
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\]\([^)]*\)", "]", md)) if len(s.split()) >= 8]
    seen = set()
    for s in sents:
        if s in seen:
            warns.append(f"câu lặp nguyên văn: {s[:60]}…")
        seen.add(s)

    if title and len(title) > 110:  # PLAYBOOK §4: title ≤ 110 ký tự — chặn (bàn A báo 18/12/2026)
        errs.append(f"title dài {len(title)} ký tự (> 110, PLAYBOOK §4)")
    if dek and len(dek) > 320:
        warns.append(f"dek dài {len(dek)} ký tự (>320)")
    if "$tnc$" in md or "$tnc$" in title or "$tnc$" in dek:
        errs.append("chứa chuỗi '$tnc$' (phá dollar-quote SQL)")
    return {"ok": not errs, "errors": errs, "warnings": warns, "info": info}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--type", required=True, choices=sorted(common.LENGTH))
    ap.add_argument("--title", default="")
    ap.add_argument("--dek", default="")
    ap.add_argument("--slug", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = lint(open(a.file, encoding="utf-8").read(), a.type, a.title, a.dek, a.slug)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(f"{'OK' if r['ok'] else 'LỖI'} · {r['info']}")
        for e in r["errors"]:
            print("  ERROR", e)
        for w in r["warnings"]:
            print("  WARN ", w)
    sys.exit(0 if r["ok"] else 1)


if __name__ == "__main__":
    main()
