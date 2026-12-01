import { useEffect, useMemo, useRef, useState } from "react";
import { supabase } from "../lib/supabaseClient";
import ImageUploader from "../components/ImageUploader";

// Migration TNC Selects: Sveltia -> Dashboard (không phải module mới).
//
// Dữ liệu KHÔNG đổi chỗ — "ranking" đã là cột jsonb trên chính bảng
// `articles` từ Rev 4 (trước cả CMS V2), build.py đã đọc thẳng từ Supabase
// (load_articles(): "ranking": row.get("ranking") or []) từ lâu, không phải
// đọc content/articles/*.md nữa. Trang này KHÔNG thêm bảng/cột mới — chỉ
// thay giao diện quản trị: trước đây Sveltia dùng widget "list" (song/
// artist/cover/youtube/note, xem git history admin/config.yml trước Phase 0)
// rồi sau khi Articles collection bị vô hiệu hoá ở Sveltia, cách duy nhất
// còn lại là gõ tay JSON thô trong ArticleForm.jsx (mục "Nâng cao: Ranking").
// Trang này thay thế đúng ô JSON thô đó bằng UI có cấu trúc thật + kéo-thả
// đổi thứ hạng, khớp đúng shape build.py đang đọc: {rank, song, artist,
// cover, youtube, note} — không thêm field, không đổi field.
const EMPTY_ITEM = {
  song: "",
  artist: "",
  cover: "",
  youtube: "",
  note: "",
  // Rev 21–22 (khóa TÙY CHỌN, build.py tự bỏ qua nếu trống):
  spotify: "", // lượt nghe Spotify trong kỳ
  youtube_views: "", // lượt xem YouTube trong kỳ
  points: "", // điểm tổng hợp 0–100
  last_week: "", // hạng kỳ trước
  peak: "", // hạng cao nhất
  weeks: "", // số tuần trên bảng
  status: "", // "" | "new" | "re"
};

// Các khóa số tùy chọn — lưu là number hoặc bỏ hẳn khỏi JSON khi để trống,
// để bảng cũ/bảng nhập tay không bị gắn số 0 giả.
const NUMERIC_KEYS = ["spotify", "youtube_views", "points", "last_week", "peak", "weeks"];

// Số nguyên (lượt nghe/xem, hạng): chấp nhận "979.769" hoặc "979,769".
// Số thập phân (điểm): chấp nhận "18,4" hoặc "18.4".
function toNumberOrNull(v, decimal = false) {
  if (v === "" || v === null || v === undefined) return null;
  if (typeof v === "number") return Number.isFinite(v) ? v : null;
  const raw = String(v).trim();
  const n = decimal ? Number(raw.replace(/\s/g, "").replace(",", ".")) : Number(raw.replace(/[.,\s]/g, ""));
  return Number.isFinite(n) ? n : null;
}

// Giống build.py select latest_ranking_article(): bảng TUẦN (slug
// tnc-selects-tuan-YYYY-MM-DD) đăng trong 14 ngày gần nhất được ưu tiên trên
// trang chủ; nếu không có thì lấy bài có ranking mới nhất theo ngày đăng.
// Rev 23: 3 bảng tuần (Nhạc Việt / Hip-hop Underground / Indie) cùng hiện
// trên trang chủ dạng tab — mặc định mở bảng Nhạc Việt mới nhất.
const WEEKLY_SLUG = /^tnc-selects-(viet-|underground-|indie-)?tuan-\d{4}-\d{2}-\d{2}$/;
const VIET_WEEKLY_SLUG = /^tnc-selects-viet-tuan-\d{4}-\d{2}-\d{2}$/;
function pickHomepageRanking(list) {
  const withRanking = list.filter((a) => a.status === "published" && Array.isArray(a.ranking) && a.ranking.length > 0);
  const byDate = (a, b) => new Date(b.published_at || 0) - new Date(a.published_at || 0);
  const viet = withRanking.filter((a) => VIET_WEEKLY_SLUG.test(a.slug)).sort(byDate);
  if (viet[0] && Date.now() - new Date(viet[0].published_at).getTime() <= 14 * 86400000) return viet[0];
  const weekly = withRanking.filter((a) => WEEKLY_SLUG.test(a.slug)).sort(byDate);
  if (weekly[0] && Date.now() - new Date(weekly[0].published_at).getTime() <= 14 * 86400000) return weekly[0];
  return withRanking.sort(byDate)[0] || null;
}

// Huy hiệu lên/xuống hạng — cùng quy tắc với build.py _rank_movement().
function moveBadge(item, rank) {
  if (item.status === "new") return { text: "MỚI", cls: "new" };
  if (item.status === "re") return { text: "TRỞ LẠI", cls: "re" };
  const last = toNumberOrNull(item.last_week);
  if (last === null) return null;
  const d = last - rank;
  if (d > 0) return { text: `▲${d}`, cls: "up" };
  if (d < 0) return { text: `▼${-d}`, cls: "down" };
  return { text: "–", cls: "same" };
}

function fmt(n) {
  const v = toNumberOrNull(n);
  return v === null ? "" : Math.round(v).toLocaleString("vi-VN");
}

// Chấp nhận dán nguyên link YouTube hoặc chỉ ID — build.py/render_ranking()
// chỉ cần đúng phần ID (dùng để nhúng iframe/thumbnail), giữ đúng hành vi
// hiện có (cột "youtube" trong DB luôn là ID trần, không phải URL đầy đủ).
function extractYoutubeId(raw) {
  const v = (raw || "").trim();
  if (!v) return "";
  const match = v.match(/(?:youtu\.be\/|v=|embed\/)([a-zA-Z0-9_-]{6,})/);
  return match ? match[1] : v;
}

export default function TncSelectsManager() {
  const [articles, setArticles] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);
  const [search, setSearch] = useState("");
  const [editingIndex, setEditingIndex] = useState(null); // null | "new" | số
  const [itemForm, setItemForm] = useState(EMPTY_ITEM);
  const dragIndexRef = useRef(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      const { data, error: err } = await supabase
        .from("articles")
        .select("id, slug, title, status, ranking, published_at")
        .is("deleted_at", null)
        .order("sort_order")
        .order("slug");
      if (cancelled) return;
      if (err) {
        setError(err.message);
        setLoading(false);
        return;
      }
      setArticles(data || []);
      // Mặc định chọn đúng bài mà build.py sẽ hiển thị trên trang chủ.
      const current = pickHomepageRanking(data || []);
      if (current) setSelectedId(current.id);
      setLoading(false);
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    const a = articles.find((x) => x.id === selectedId);
    if (!a) {
      setItems([]);
      return;
    }
    setItems((a.ranking || []).map((it) => ({ ...it })));
    setEditingIndex(null);
    setSaved(false);
  }, [selectedId, articles]);

  const selectedArticle = articles.find((a) => a.id === selectedId) || null;

  const visibleItems = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return items.map((it, i) => ({ item: it, index: i }));
    return items
      .map((it, i) => ({ item: it, index: i }))
      .filter(({ item }) => `${item.song} ${item.artist || ""}`.toLowerCase().includes(q));
  }, [items, search]);

  function startAddItem() {
    setEditingIndex("new");
    setItemForm(EMPTY_ITEM);
  }
  function startEditItem(idx) {
    setEditingIndex(idx);
    const it = items[idx];
    setItemForm({
      ...EMPTY_ITEM,
      ...it,
      ...Object.fromEntries(NUMERIC_KEYS.map((k) => [k, it[k] ?? ""])),
      status: it.status || "",
    });
  }
  function cancelItemEdit() {
    setEditingIndex(null);
    setItemForm(EMPTY_ITEM);
  }
  function submitItemForm(e) {
    e.preventDefault();
    if (!itemForm.song.trim()) return;
    // Giữ nguyên mọi khóa khác của mục (vd "key" do routine tự động ghi) —
    // trước đây form chỉ giữ 5 khóa nên Lưu ở Dashboard làm MẤT dữ liệu
    // lên/xuống hạng.
    const base = editingIndex === "new" ? {} : items[editingIndex];
    const clean = {
      ...base,
      song: itemForm.song.trim(),
      artist: itemForm.artist.trim(),
      cover: itemForm.cover || "",
      youtube: extractYoutubeId(itemForm.youtube),
      note: itemForm.note.trim(),
      status: itemForm.status || "",
    };
    for (const k of NUMERIC_KEYS) {
      const v = toNumberOrNull(itemForm[k], k === "points");
      if (v === null) delete clean[k];
      else clean[k] = v;
    }
    if (editingIndex === "new") {
      setItems((prev) => [...prev, clean]);
    } else {
      setItems((prev) => prev.map((it, i) => (i === editingIndex ? clean : it)));
    }
    cancelItemEdit();
    setSaved(false);
  }
  function removeItem(idx) {
    setItems((prev) => prev.filter((_, i) => i !== idx));
    setSaved(false);
  }

  function handleDragStart(idx) {
    dragIndexRef.current = idx;
  }
  function handleDrop(idx) {
    const from = dragIndexRef.current;
    dragIndexRef.current = null;
    if (from === null || from === idx) return;
    setItems((prev) => {
      const next = [...prev];
      const [moved] = next.splice(from, 1);
      next.splice(idx, 0, moved);
      return next;
    });
    setSaved(false);
  }

  async function handleSave() {
    if (!selectedId) return;
    setSaving(true);
    setError("");
    // rank luôn tính lại theo đúng vị trí sau kéo-thả — khớp cách
    // render_ranking_spotlight()/render_ranking() dùng it['rank'] trực tiếp.
    // Giữ MỌI khóa của từng mục (last_week/peak/weeks/status, spotify/
    // youtube_views/points, key...) — chỉ chuẩn hoá 6 khóa gốc + rank.
    const payload = items.map((it, i) => ({
      ...it,
      rank: i + 1,
      song: it.song,
      artist: it.artist || "",
      cover: it.cover || "",
      youtube: it.youtube || "",
      note: it.note || "",
    }));
    const { error: err } = await supabase.from("articles").update({ ranking: payload }).eq("id", selectedId);
    setSaving(false);
    if (err) return setError(err.message);
    setItems(payload);
    setArticles((prev) => prev.map((a) => (a.id === selectedId ? { ...a, ranking: payload } : a)));
    setSaved(true);
  }

  // Công thức điểm TNC Selects (giống routine tự động): mỗi nền tảng chiếm
  // 50% — điểm = 50 × (lượt nghe Spotify của bài / tổng lượt nghe Spotify
  // của nhóm) + 50 × (lượt xem YouTube của bài / tổng lượt xem YouTube của
  // nhóm). Ở Dashboard, "nhóm" là chính các mục đang có trong danh sách.
  function recomputePoints() {
    const S = items.reduce((a, it) => a + (toNumberOrNull(it.spotify) || 0), 0);
    const Y = items.reduce((a, it) => a + (toNumberOrNull(it.youtube_views) || 0), 0);
    if (S === 0 && Y === 0) {
      setError("Cần nhập lượt nghe Spotify và/hoặc lượt xem YouTube cho các mục trước khi tính điểm.");
      return;
    }
    setError("");
    const scored = items.map((it) => {
      const s = toNumberOrNull(it.spotify) || 0;
      const y = toNumberOrNull(it.youtube_views) || 0;
      const pts = (S ? (50 * s) / S : 0) + (Y ? (50 * y) / Y : 0);
      return { ...it, points: Math.round(pts * 10) / 10 };
    });
    scored.sort((a, b) => b.points - a.points);
    setItems(scored);
    setSaved(false);
  }

  async function toggleStatus() {
    if (!selectedArticle) return;
    const next = selectedArticle.status === "published" ? "draft" : "published";
    setError("");
    const { error: err } = await supabase.from("articles").update({ status: next }).eq("id", selectedId);
    if (err) return setError(err.message);
    setArticles((prev) => prev.map((a) => (a.id === selectedId ? { ...a, status: next } : a)));
  }

  if (loading) return <div className="page">Đang tải…</div>;

  return (
    <div className="page">
      <div className="page__header">
        <h1>TNC Selects</h1>
      </div>
      <p className="muted small">
        Quản lý bảng xếp hạng (Ranking) của bài viết. Trang chủ hiện <strong>3 bảng TUẦN</strong> dạng tab — Nhạc Việt
        (<code>tnc-selects-viet-tuan-…</code>), Hip-hop Underground (<code>tnc-selects-underground-tuan-…</code>), Indie
        (<code>tnc-selects-indie-tuan-…</code>) — bảng nào đăng trong 14 ngày gần nhất; nếu chưa đủ thì hiện bài có ranking
        mới nhất. Danh sách nghệ sĩ từng bảng: mục <a href="/chart-artists">Nghệ sĩ BXH</a>. Bảng tuần (thứ Sáu) và bảng tháng (ngày 1) được tạo tự động; điểm = 50% thị phần lượt nghe Spotify
        + 50% thị phần lượt xem YouTube trong nhóm ứng viên.
      </p>

      <div className="form-grid">
        <label>
          Bài viết
          <select value={selectedId} onChange={(e) => setSelectedId(e.target.value)}>
            <option value="">— Chọn bài viết —</option>
            {articles.map((a) => (
              <option key={a.id} value={a.id}>
                {a.title} {a.ranking?.length ? `(${a.ranking.length} mục)` : ""} — {a.status}
              </option>
            ))}
          </select>
        </label>
      </div>

      {!selectedArticle && <p className="muted">Chọn 1 bài viết để quản lý ranking.</p>}

      {selectedArticle && (
        <>
          <div className="toolbar" style={{ marginTop: 16 }}>
            <span>
              Trạng thái bài viết: <strong>{selectedArticle.status}</strong>
            </span>
            <button type="button" className="btn btn--ghost btn--sm" onClick={toggleStatus}>
              {selectedArticle.status === "published" ? "Chuyển về Nháp" : "Đăng bài"}
            </button>
            <input
              type="search"
              aria-label="Tìm theo tên ca khúc hoặc nghệ sĩ"
              placeholder="Tìm theo ca khúc/nghệ sĩ…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              style={{ minWidth: 220 }}
            />
            {editingIndex === null && (
              <button type="button" className="btn btn--solid btn--sm" onClick={startAddItem}>
                + Mục mới
              </button>
            )}
            {editingIndex === null && items.length > 0 && (
              <button
                type="button"
                className="btn btn--ghost btn--sm"
                onClick={recomputePoints}
                title="Điểm = 50% thị phần Spotify + 50% thị phần YouTube trong danh sách này, rồi xếp lại thứ hạng"
              >
                Tính điểm & xếp hạng
              </button>
            )}
          </div>

          {editingIndex !== null && (
            <form className="form" onSubmit={submitItemForm} style={{ marginTop: 16, marginBottom: 20 }}>
              <div className="form-grid">
                <label>
                  Tên ca khúc *
                  <input
                    value={itemForm.song}
                    onChange={(e) => setItemForm((f) => ({ ...f, song: e.target.value }))}
                    required
                  />
                </label>
                <label>
                  Nghệ sĩ
                  <input value={itemForm.artist} onChange={(e) => setItemForm((f) => ({ ...f, artist: e.target.value }))} />
                </label>
              </div>
              <ImageUploader
                label="Ảnh bìa (để trống sẽ tự lấy ảnh từ video YouTube)"
                value={itemForm.cover}
                onChange={(url) => setItemForm((f) => ({ ...f, cover: url }))}
                pathPrefix="articles/ranking-cover"
              />
              <label>
                Link YouTube
                <input
                  value={itemForm.youtube}
                  onChange={(e) => setItemForm((f) => ({ ...f, youtube: e.target.value }))}
                  placeholder="Dán link hoặc ID video YouTube"
                />
              </label>
              <label>
                Bình luận
                <textarea
                  rows={3}
                  value={itemForm.note}
                  onChange={(e) => setItemForm((f) => ({ ...f, note: e.target.value }))}
                />
              </label>
              <fieldset className="tnc-selects__stats">
                <legend>Số liệu & lên/xuống hạng (tuỳ chọn — để trống nếu không dùng)</legend>
                <div className="form-grid">
                  <label>
                    Lượt nghe Spotify (kỳ)
                    <input inputMode="numeric" value={itemForm.spotify} onChange={(e) => setItemForm((f) => ({ ...f, spotify: e.target.value }))} />
                  </label>
                  <label>
                    Lượt xem YouTube (kỳ)
                    <input inputMode="numeric" value={itemForm.youtube_views} onChange={(e) => setItemForm((f) => ({ ...f, youtube_views: e.target.value }))} />
                  </label>
                  <label>
                    Điểm (0–100)
                    <input inputMode="decimal" value={itemForm.points} onChange={(e) => setItemForm((f) => ({ ...f, points: e.target.value }))} />
                  </label>
                  <label>
                    Hạng kỳ trước
                    <input inputMode="numeric" value={itemForm.last_week} onChange={(e) => setItemForm((f) => ({ ...f, last_week: e.target.value }))} />
                  </label>
                  <label>
                    Hạng cao nhất
                    <input inputMode="numeric" value={itemForm.peak} onChange={(e) => setItemForm((f) => ({ ...f, peak: e.target.value }))} />
                  </label>
                  <label>
                    Số tuần trên bảng
                    <input inputMode="numeric" value={itemForm.weeks} onChange={(e) => setItemForm((f) => ({ ...f, weeks: e.target.value }))} />
                  </label>
                  <label>
                    Nhãn
                    <select value={itemForm.status} onChange={(e) => setItemForm((f) => ({ ...f, status: e.target.value }))}>
                      <option value="">— (tự tính ▲▼ theo hạng kỳ trước)</option>
                      <option value="new">MỚI</option>
                      <option value="re">TRỞ LẠI</option>
                    </select>
                  </label>
                </div>
              </fieldset>
              <div className="form-actions">
                <button type="button" className="btn btn--ghost" onClick={cancelItemEdit}>
                  Huỷ
                </button>
                <button type="submit" className="btn btn--solid">
                  {editingIndex === "new" ? "Thêm vào danh sách" : "Cập nhật mục"}
                </button>
              </div>
            </form>
          )}

          <p className="muted small" style={{ marginTop: 16 }}>
            Kéo-thả để đổi thứ hạng (#1 trên cùng). Tìm kiếm chỉ để xem nhanh — vẫn kéo-thả trên danh sách đầy đủ.
          </p>
          <ul className="tnc-selects__list">
            {visibleItems.map(({ item, index }) => (
              <li
                key={index}
                className="tnc-selects__row"
                draggable={!search}
                onDragStart={() => handleDragStart(index)}
                onDragOver={(e) => e.preventDefault()}
                onDrop={() => handleDrop(index)}
              >
                <span className="tnc-selects__handle" title="Kéo để đổi thứ hạng">⠿</span>
                <span className="tnc-selects__rank">
                  {String(index + 1).padStart(2, "0")}
                  {(() => {
                    const b = moveBadge(item, index + 1);
                    return b ? <span className={`tnc-move tnc-move--${b.cls}`}>{b.text}</span> : null;
                  })()}
                </span>
                <span className="tnc-selects__thumb">
                  {item.cover ? (
                    <img src={item.cover} alt="" />
                  ) : item.youtube ? (
                    <img src={`https://img.youtube.com/vi/${item.youtube}/hqdefault.jpg`} alt="" />
                  ) : null}
                </span>
                <span className="tnc-selects__body">
                  <strong>{item.song}</strong>
                  {item.artist && <span className="muted small"> — {item.artist}</span>}
                  {(item.spotify != null || item.youtube_views != null || item.points != null) && (
                    <span className="tnc-selects__stats-line muted small">
                      {item.spotify != null && `Spotify ${fmt(item.spotify)}`}
                      {item.youtube_views != null && ` · YouTube ${fmt(item.youtube_views)}`}
                      {item.points != null && ` · ${Number(item.points).toFixed(1).replace(".", ",")} điểm`}
                    </span>
                  )}
                </span>
                <span className="tnc-selects__actions">
                  <button type="button" className="btn btn--ghost btn--sm" onClick={() => startEditItem(index)}>
                    Sửa
                  </button>
                  <button type="button" className="btn btn--ghost btn--sm" onClick={() => removeItem(index)}>
                    Xoá
                  </button>
                </span>
              </li>
            ))}
            {visibleItems.length === 0 && <li className="muted">Chưa có mục ranking nào.</li>}
          </ul>

          {error && <p className="field-error">{error}</p>}
          {saved && <p className="muted small">Đã lưu.</p>}
          <div className="form-actions">
            <button type="button" className="btn btn--solid" onClick={handleSave} disabled={saving}>
              {saving ? "Đang lưu…" : "Lưu Ranking"}
            </button>
          </div>

          <h2 style={{ fontSize: "1.1rem", marginTop: 32 }}>Xem trước — Ranking Spotlight (trang chủ, top 5)</h2>
          <div className="tnc-selects__preview">
            {items.slice(0, 5).map((item, i) => (
              <div key={i} className="tnc-selects__preview-row">
                <span className="tnc-selects__preview-num">
                  {String(i + 1).padStart(2, "0")}
                  {(() => {
                    const b = moveBadge(item, i + 1);
                    return b ? <span className={`tnc-move tnc-move--${b.cls}`}>{b.text}</span> : null;
                  })()}
                </span>
                <span className="tnc-selects__thumb">
                  {item.cover ? (
                    <img src={item.cover} alt="" />
                  ) : item.youtube ? (
                    <img src={`https://img.youtube.com/vi/${item.youtube}/hqdefault.jpg`} alt="" />
                  ) : null}
                </span>
                <span className="tnc-selects__body">
                  <strong>{item.song}</strong>
                  {item.artist && <span className="muted small"> — {item.artist}</span>}
                </span>
              </div>
            ))}
            {items.length === 0 && <p className="muted">Chưa có gì để xem trước.</p>}
            {items.length > 5 && <p className="muted small">+{items.length - 5} mục khác trong bài viết đầy đủ.</p>}
          </div>
        </>
      )}
    </div>
  );
}
