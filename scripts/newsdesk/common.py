"""Hằng số + hàm dùng chung cho bộ công cụ tòa soạn tự động (scripts/newsdesk).

Một nguồn sự thật duy nhất cho: quy tắc văn phong, khung độ dài, cách đếm
từ, truy vấn REST công khai. Mọi lịch tự động (tin tức, bản tin, BXH, báo
cáo) dùng chung — sửa quy tắc ở đây, không sửa rải rác trong prompt.
"""
import json
import math
import re
import urllib.parse
import urllib.request

SITE = "https://thenewculture.net"
SB_REST = "https://fbszztwnkyvvrrstpcmr.supabase.co/rest/v1"
# Publishable key = khóa công khai (đã nằm trong site); chỉ đọc bảng public.
SB_KEY = "sb_publishable_bnSPAKzgE95GN5ieou1e5w_70PBxTCQ"
UA_BOT = "TNCNewsdeskBot/1.0 (editorial image licence lookup) curl/8"

# Quy tắc văn phong nguồn (yêu cầu của người dùng): không dẫn nguồn bằng tên báo.
BANNED = [
    (r"\btheo (báo|trang|\[)", "dẫn nguồn kiểu 'theo báo/trang/[link]'"),
    (r"đưa tin", "'đưa tin'"),
    (r"dẫn lại", "'dẫn lại'"),
    (r"báo chí (ghi nhận|cho biết)", "'báo chí ghi nhận/cho biết'"),
    (r"(nhiều|một số) trang tin", "'nhiều/một số trang tin'"),
    (r"(?m)^\s*\**Nguồn\**\s*:", "dòng 'Nguồn: <tên báo>'"),
    # Billboard/Luminate/Official Charts KHÔNG nằm đây: được nêu với tư cách đơn vị công bố BXH.
    (r"\b(Tuổi Trẻ|Thanh Niên|VnExpress|Znews|Tiền Phong|Rolling Stone|Pitchfork|NME|The Guardian|Variety|Music Business Worldwide|Music Week|Financial Times|Bloomberg|Reuters)\s+(cho biết|đăng bài|đưa|ghi nhận|nhận định|mô tả|nhấn mạnh|cập nhật|đánh giá)",
     "tên báo làm chủ ngữ dẫn nguồn"),
]

# Khung độ dài (từ) theo loại bài — chuẩn báo quốc tế.
LENGTH = {
    "tin": (600, 900),
    "phan-tich": (900, 1400),
    "review-album": (900, 1300),
    "review-single": (600, 900),
    "review-live": (800, 1200),
    "chuyen-sau": (1500, 2500),
    "ban-tin": (1800, 3000),
    "bxh-viet": (600, 900),
    "bxh-ug": (450, 700),
    "bxh-thang-viet": (700, 1000),
    "bxh-thang-ug": (500, 800),
}


CHART_RE = re.compile(r"```chart-json.*?```", re.S)


def strip_charts(md):
    """Bỏ khối dữ liệu biểu đồ (```chart-json```) — không tính là chữ của bài."""
    return CHART_RE.sub("", md or "")


def word_count(md):
    """Cách đếm thống nhất: bỏ URL trong link, bỏ ký hiệu markdown, tách khoảng trắng."""
    t = re.sub(r"\]\([^)]*\)", "]", strip_charts(md))
    t = re.sub(r"(?m)^\|?\s*:?-{2,}.*$", "", t)  # dòng phân cách bảng
    t = re.sub(r"[#*\[\]|>_`]", " ", t)
    return len(t.split())


def read_time(md):
    return max(1, math.ceil(word_count(md) / 200))


def rest(table, query):
    url = f"{SB_REST}/{table}?{query}"
    req = urllib.request.Request(url, headers={"apikey": SB_KEY, "Authorization": f"Bearer {SB_KEY}"})
    return json.load(urllib.request.urlopen(req, timeout=40))


def published_slugs():
    rows = rest("articles", "select=slug&status=eq.published&deleted_at=is.null")
    return {r["slug"] for r in rows}


def recent_covers(limit=15):
    rows = rest("articles", f"select=slug,cover_image_url&deleted_at=is.null&order=published_at.desc&limit={limit}")
    return [r.get("cover_image_url") or "" for r in rows]


def slugify(text):
    import unicodedata
    s = text.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:80].rstrip("-")
