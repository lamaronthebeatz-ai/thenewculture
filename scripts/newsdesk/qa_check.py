#!/usr/bin/env python3
"""QA KỶ LUẬT tòa soạn — Ban Chuẩn mực & Kiểm chứng (Chủ nhiệm giao 17/12/2026).
Máy kiểm các QUY TẮC CỨNG của mọi ban trong 1 ngày (giờ VN); vi phạm lặp lại ≥ 2 lần/7 ngày → nâng lên Chủ nhiệm.

  python3 scripts/newsdesk/qa_check.py [--date YYYY-MM-DD] [--md] [--sql]
--sql in câu lưu chart_snapshots source 'qa_violations' (pipe vào db.py -x). --md bảng gọn cho báo cáo.
Quy tắc kiểm (mã):
  Q1 thiếu runlog của lượt theo lịch (đã qua giờ chạy)      Q2 runlog bàn viết bài thiếu --tier (bậc nguồn)
  Q3 bỏ bài/bỏ lượt vì ảnh (CẤM từ 17/12 — phải dùng thang ảnh đến library_image.py)
  Q4 thiếu cover_credit / thẻ chữ                                Q5 ảnh bìa trùng bài khác trong 14 ngày
  Q6 bài tin/phân tích/review < 2 link nội bộ                 Q7 phiếu giao việc quá hạn 72 giờ chưa xử lý
  Q8 bàn tự đổi Hero/Cover (activity_log do trigger ghi, actor ≠ tbt) hoặc tự đăng Facebook (fb_queue by ≠ mkt)
"""
import argparse, collections, datetime as dt, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402

VN = dt.timezone(dt.timedelta(hours=7))
# (job, giờ VN, thứ trong tuần 0=T2 … 6=CN hoặc None = hằng ngày, bàn)
SCHEDULE = [("brief", "06:35", None, "C"), ("desk-a", "07:40", None, "A"), ("desk-b", "08:20", None, "B"),
            ("tbt", "09:30", None, "TBT"), ("desk-c", "11:30", None, "C"), ("mkt", "11:45", None, "MKT"),
            ("desk-a", "14:40", None, "A"), ("desk-b", "16:20", None, "B"), ("tbt", "17:30", None, "TBT"),
            ("mkt", "17:45", None, "MKT"), ("report", "21:23", None, "BC"), ("bao-tri", "21:53", None, "TK"),
            ("desk-d", "10:00", {0, 2, 4}, "D"), ("desk-e", "13:00", {1, 3, 5}, "E"), ("desk-r", "15:10", None, "R"),
            ("desk-cc", "10:40", {1, 3, 5}, "CC"),
            ("bxh-tuan", "09:43", {5}, "BXH"), ("review-tuan", "10:37", {6}, "QA"), ("qa", "21:05", None, "QA")]
PUBLISHED_BY = {}  # slug → ban, lấy từ ops_runlog.runs[].published (bảo trì 21/12/2026, QA raise_issue 1221-R-7420)


def desk_of(slug):
    """Gán ban cho Q4–Q6: ưu tiên runlog (bài do lượt nào đăng), rồi mới đoán theo tiền tố slug."""
    if slug in PUBLISHED_BY:
        return PUBLISHED_BY[slug]
    if slug.startswith(("tnc-selects-", "bxh-")):
        return "BXH"
    if slug.startswith("ban-tin-"):
        return "C"
    if slug.startswith("danh-gia-"):
        return "R"
    if slug.startswith("cc-"):
        return "CC"
    return "?"


WRITING = {"desk-a": "A", "desk-b": "B", "desk-c": "C", "desk-d": "D", "desk-e": "E", "desk-r": "R", "brief": "C", "insights": "E", "desk-cc": "CC"}
GRACE_MIN = 90  # lượt chạy + ghi runlog trong 90 phút sau giờ hẹn


def db(sql):
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "db.py"), "-q", sql, "--max", "2000"],
                       capture_output=True, text=True, timeout=120)
    # 25/12/2026 (QA 1225-R-fc29): SQL lỗi/mất kết nối phải DỪNG, không trả [] → tránh báo "0 vi phạm" giả
    if r.returncode != 0 or "LỖI" in (r.stderr or "") or "LỖI" in (r.stdout or "")[:200]:
        sys.exit(f"qa_check DỪNG: truy vấn lỗi — không ghi qa_violations.\nSQL: {sql[:200]}\n{(r.stderr or r.stdout)[:600]}")
    return [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="")
    ap.add_argument("--md", action="store_true")
    ap.add_argument("--sql", action="store_true")
    a = ap.parse_args()
    now = dt.datetime.now(VN)
    day = dt.date.fromisoformat(a.date) if a.date else now.date()
    cutoff = now if day == now.date() else dt.datetime.combine(day, dt.time(23, 59), VN)
    V = []

    def v(code, desk, ev):
        V.append({"code": code, "desk": desk, "evidence": ev[:300]})

    runs = []
    for r in db(f"select rows from chart_snapshots where source='ops_runlog' and period_end='{day}'"):
        runs += (r.get("rows") or {}).get("runs") or []
    for r in runs:
        for p in r.get("published") or []:
            PUBLISHED_BY[str(p).split(" ")[0]] = WRITING.get(r.get("job", ""), r.get("job", ""))
    # Q1 thiếu runlog
    have = collections.Counter(r.get("job") for r in runs)
    need = collections.Counter()
    for job, hhmm, wd, desk in SCHEDULE:
        h, m = map(int, hhmm.split(":"))
        due = dt.datetime.combine(day, dt.time(h, m), VN) + dt.timedelta(minutes=GRACE_MIN)
        if (wd is None or day.weekday() in wd) and due <= cutoff:
            need[(job, desk)] += 1
    for (job, desk), n in need.items():
        if have[job] < n:
            v("Q1", desk, f"{job}: có {have[job]}/{n} runlog")
    for r in runs:
        job, desk = r.get("job", ""), WRITING.get(r.get("job", ""), r.get("job", ""))
        txt = " ".join(r.get("issues") or []) + " " + " ".join(r.get("lessons") or [])
        if job in WRITING and r.get("published") and not r.get("tier") and day >= dt.date(2026, 12, 18):
            v("Q2", desk, f"{job} {r.get('at','')[11:16]}: đăng {len(r['published'])} bài, không ghi --tier")
        if job in WRITING and (re.search(r"(?i)(bỏ|drop|không đăng|skip).{0,80}(ảnh|image|commons|bìa)|(ảnh|image|commons|bìa).{0,80}(bỏ bài|bỏ lượt|drop)", txt)
                and day >= dt.date(2026, 12, 18)):
            v("Q3", desk, f"{job} {r.get('at','')[11:16]}: {txt[:200]}")
    # Q4–Q6 bài đăng trong ngày
    start = dt.datetime.combine(day, dt.time(0, 0), VN).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    end = dt.datetime.combine(day + dt.timedelta(days=1), dt.time(0, 0), VN).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    arts = common.rest("articles", "select=slug,body,cover_image_url,cover_credit,categories(slug)&deleted_at=is.null"
                       f"&status=eq.published&published_at=gte.{start}&published_at=lt.{end}")
    # Q5 so với mọi bài 14 ngày trước ngày kiểm (limit=80 cũ chỉ phủ ~8 ngày — phiếu 0101-R-0991)
    since14 = (dt.datetime.combine(day, dt.time(0, 0), VN) - dt.timedelta(days=14)).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    recent = common.rest("articles", "select=slug,cover_image_url&deleted_at=is.null"
                         f"&published_at=gte.{since14}&published_at=lt.{end}&order=published_at.desc&limit=300")
    for x in arts:
        s = x["slug"]
        if not (x.get("cover_credit") or "").strip():
            v("Q4", desk_of(s), f"{s}: thiếu cover_credit")
        if "tnc-covers/" in (x.get("cover_image_url") or ""):
            v("Q4", desk_of(s), f"{s}: ảnh bìa thẻ chữ nền đen (CẤM từ 18/12) — thay bằng ảnh thật (library_image.py)")
        cu = (x.get("cover_image_url") or "").split("?")[0]
        dup = [r["slug"] for r in recent if r["slug"] != s and cu and (r.get("cover_image_url") or "").split("?")[0] == cu]
        if dup:
            v("Q5", desk_of(s), f"{s}: ảnh bìa trùng {dup[0]}")
        cat = (x.get("categories") or {}).get("slug", "")
        if not s.startswith(("ban-tin-", "tnc-selects-")) and cat not in ("kinh-doanh-am-nhac",):
            internal = len(re.findall(r"\]\((/?article-|https://thenewculture\.net/article-|/?nghe-si-|/?bxh)", x.get("body") or ""))
            if internal < 2:
                v("Q6", desk_of(s), f"{s}: {internal} link nội bộ (< 2)")
    # Q9 Review (bàn R, từ 19/12/2026): có dòng reviews, rubric ≥ 3 tiêu chí có căn cứ, đoạn minh bạch, không ghi điểm trong thân bài,
    # điểm ≥ 8.5 phải có Tổng biên tập xác nhận (extra.tbt_ok)
    if day >= dt.date(2026, 12, 19):
        rvs = {r["slug"]: r for r in db("select a.slug, r.score, r.extra from articles a left join reviews r on r.article_id=a.id "
                                          f"where a.published_at >= '{start}' and a.published_at < '{end}' and a.deleted_at is null")}
        for x in arts:
            cat = (x.get("categories") or {}).get("slug", "")
            if not cat.startswith("danh-gia") or cat == "danh-gia-dac-biet":
                continue
            s, r = x["slug"], rvs.get(x["slug"]) or {}
            ex = r.get("extra") or {}
            if r.get("score") is None and not ex:
                v("Q9", "R", f"{s}: review chưa có dòng bảng reviews (tác phẩm/nghệ sĩ/điểm/ảnh bìa)"); continue
            if r.get("score") is None and not ex.get("pending_score") and day >= dt.date(2026, 12, 27):
                v("Q9", "R", f"{s}: review chưa có điểm — mọi review phải chấm điểm (Chủ nhiệm 27/12/2026)")
            if r.get("score") is not None and len(ex.get("rubric_used") or []) < 3:
                v("Q9", "R", f"{s}: có điểm nhưng rubric < 3 tiêu chí có căn cứ (review_score.py)")
            if r.get("score") is not None and float(r["score"]) >= 8.5 and not ex.get("tbt_ok"):
                v("Q9", "R", f"{s}: điểm {r['score']} ≥ 8.5 chưa có Tổng biên tập xác nhận (extra.tbt_ok)")
            if not (ex.get("spotify") or "").strip() and "youtube.com/watch" not in (x.get("body") or ""):
                v("Q9", "R", f"{s}: thiếu link Spotify (extra.spotify) — trang review phải có trình phát nghe trực tiếp")
            body = x.get("body") or ""
            if "Cách TNC đánh giá" not in body:
                v("Q9", "R", f"{s}: thiếu đoạn minh bạch 'Cách TNC đánh giá…'")
            if re.search(r"Đánh giá:?\s*\**\s*\d+([.,]\d)?\s*/\s*10", body):
                v("Q9", "R", f"{s}: ghi điểm trong thân bài (điểm chỉ nằm ở bảng reviews)")
    # Q10–Q13 Classic Culture (ban CC, từ 29/12/2026 — họp CC/TBT/Chuẩn mực 28/12/2026)
    if day >= dt.date(2026, 12, 29):
        WORK = re.compile(r"(Giao hưởng số|Concerto|Sonata|Prelude|Fugue|Rhapsody|Requiem|Symphony|Serenade|Partita|Nocturne|Étude|Etude)")
        CATNO = re.compile(r"(Op\.\s?\d|BWV\s?\d|K\.\s?\d|KV\s?\d|D\.\s?\d|Hob\.|RV\s?\d|S\.\s?\d|cung (Đô|Rê|Mi|Fa|Pha|Sol|La|Si)\b)")
        ev_art = {r["slug"] for r in db("select a.slug from events e join articles a on a.id=e.article_id where e.deleted_at is null")}
        cc_rv = {r["slug"]: r for r in db("select a.slug, r.score, r.extra from articles a left join reviews r on r.article_id=a.id "
                                            f"where a.published_at >= '{start}' and a.published_at < '{end}' and a.deleted_at is null")}
        for x in arts:
            cat = (x.get("categories") or {}).get("slug", "")
            if not cat.startswith("cc-") and cat != "classic-culture":
                continue
            s, body = x["slug"], x.get("body") or ""
            if WORK.search(body) and not CATNO.search(body):
                v("Q10", "CC", f"{s}: nhắc tác phẩm nhưng không có số danh mục (Op./BWV/K./D./Hob.) hay giọng — ghi đủ ở lần đầu")
            if cat == "cc-tin-hoa-nhac" and s not in ev_art:
                v("Q11", "CC", f"{s}: tin hòa nhạc chưa có dòng Lịch diễn gắn bài (event_sql.py, \"article\")")
            if cat == "cc-tin-hoa-nhac" and "chương trình công bố" not in body:
                v("Q11", "CC", f"{s}: thiếu câu 'theo chương trình công bố ngày …'")
            for para in body.split("\n\n"):
                if re.search(r"\bNS(ND|ƯT)\b", para) and "](http" not in para:
                    v("Q12", "CC", f"{s}: danh hiệu NSND/NSƯT không có link nguồn chính thức trong cùng đoạn"); break
            if cat == "cc-review":
                ex = (cc_rv.get(s) or {}).get("extra") or {}
                if ex.get("source_basis") not in ("ban-thu", "video", "ghi-chu-nghe"):
                    v("Q13", "CC", f"{s}: review CC thiếu extra.source_basis (ban-thu|video|ghi-chu-nghe)")
    # Q7 phiếu quá hạn
    for r in db("select e->>'id' id, e->>'desk' desk, e->>'status' st, e->>'due' due, e->>'topic' topic "
                "from chart_snapshots c cross join lateral jsonb_array_elements(c.rows->'items') e "
                "where c.source='desk_assignments' and c.period_end >= current_date - 14 and e->>'status' in ('open','taken','waiting') "
                "and coalesce(e->>'due', to_char(c.period_end + 3, 'YYYY-MM-DD')||' 23:59') < "
                "to_char(now() at time zone 'Asia/Ho_Chi_Minh', 'YYYY-MM-DD HH24:MI')"):
        v("Q7", "TBT", f"phiếu {r['id']} ({r['desk']}, {r['st']}, hạn {r['due'] or '—'}): {r['topic'][:80]}")
    # Q8 Hero/Cover/Facebook do bàn viết bài tự làm.
    # Từ 24/12/2026 trigger trg_articles_hero_cover_log ghi activity_log MỖI lần hero_priority/featured đổi,
    # actor = set_config('tnc.actor', …) của câu lệnh (TBT ghi 'tbt'), hoặc email Dashboard, hoặc 'unknown'.
    OK_ACTORS = {"tbt", "claude-newsroom"}
    for r in db(f"select actor_email, action, metadata::text m from activity_log where created_at >= '{start}' "
                f"and created_at < '{end}' and (action ilike '%hero%' or action ilike '%cover%' or action ilike '%featured%')"):
        m, who = r.get("m") or "", (r.get("actor_email") or "").strip()
        slug = (re.search(r'"slug"\s*:\s*"([^"]+)"', m) or [None, "?"])[1]
        if re.search(r'"(by|desk|job)"\s*:\s*"(desk-[a-er]|brief|[A-ER])"', m, re.I):
            v("Q8", "?", f"{r['action']}: {m[:120]}")
        elif '"auto": true' in m and who not in OK_ACTORS and "@" not in who:
            # đổi Hero/Cover mà không khai tnc.actor = không phải lượt Tổng biên tập (Dashboard có email)
            v("Q8", who if who != "unknown" else "?", f"{r['action']} {slug} — người đổi: {who}")
    for r in db(f"select e::text m from chart_snapshots c cross join lateral jsonb_array_elements(c.rows->'pending') e "
                f"where c.source='fb_queue' and c.period_end = '{day}' and (e->>'done')='true' "
                f"and coalesce(e->>'by','') not in ('mkt','bxh','tbt')"):
        m = r.get("m") or ""
        slug = (re.search(r'"slug"\s*:\s*"([^"]+)"', m) or [None, "?"])[1]
        v("Q8", desk_of(slug), f"post Facebook {slug} không do Marketing xếp (by ≠ mkt)")

    # Lặp lại ≥ 2 lần trong 7 ngày (kể cả hôm nay) → nâng lên Chủ nhiệm
    hist = collections.Counter()
    for r in db(f"select rows from chart_snapshots where source='qa_violations' and period_end >= '{day - dt.timedelta(days=6)}' "
                f"and period_end < '{day}'"):
        for x in (r.get("rows") or {}).get("violations") or []:
            hist[(x["desk"], x["code"])] += 1
    for x in V:
        x["repeat_7d"] = hist[(x["desk"], x["code"])] + 1
        x["escalate"] = x["repeat_7d"] >= 2 and x["desk"] != "?"
    res = {"date": str(day), "checked_at": now.strftime("%H:%M"), "violations": V,
           "summary": dict(collections.Counter(x["code"] for x in V)), "escalate": [x for x in V if x["escalate"]]}
    if a.sql:
        p = json.dumps(res, ensure_ascii=False).replace("$qa$", "")
        print(f"insert into public.chart_snapshots(source, period_end, rows) values ('qa_violations', '{day}', $qa${p}$qa$::jsonb)\n"
              "on conflict (source, period_end) do update set rows = excluded.rows, fetched_at = now();")
    elif a.md:
        print(f"QA kỷ luật {day:%d/%m}: {len(V)} vi phạm" + (f", {len(res['escalate'])} lặp lại → Chủ nhiệm" if res["escalate"] else ""))
        for x in V:
            print(f"- {'🔺' if x['escalate'] else '⚠️'} {x['code']} · {x['desk']} · {x['evidence']}")
    else:
        print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
