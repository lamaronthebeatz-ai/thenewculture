import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { supabase } from "../lib/supabaseClient";
import { useAuth } from "../auth/AuthContext";

// Reviews (18/12/2026) — metadata phê bình gắn 1–1 với bài thuộc chuyên mục
// Reviews (slug `danh-gia` và các tiểu mục). Loại phát hành = tiểu mục của bài
// (đổi ở Articles › Chuyên mục; thêm loại mới ở Categories). Thể loại quản lý ở
// khung "Thể loại" bên dưới. TNC Essential và Featured chọn THỦ CÔNG.
const SCALE = [
  [9, "Xuất sắc đặc biệt"], [8, "Rất xuất sắc"], [7, "Tốt"], [6, "Khá"], [5, "Trung bình"],
  [4, "Dưới trung bình"], [3, "Yếu"], [2, "Kém"], [0, "Rất kém"],
];
const scoreLabel = (s) => (SCALE.find(([lo]) => s >= lo) || SCALE[SCALE.length - 1])[1];
const EMPTY = {
  release_title: "", artist_name: "", artwork_url: "", genres: [], release_date: "", release_info: "",
  score: "", essential: false, featured: false, related: "", spotify: "", artwork_credit: "", label: "",
};

export default function ReviewsManager() {
  const { recordActivity } = useAuth();
  const [arts, setArts] = useState([]);
  const [reviews, setReviews] = useState({});
  const [genres, setGenres] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [edit, setEdit] = useState(null); // {article, form}
  const [saving, setSaving] = useState(false);
  const [newGenre, setNewGenre] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    const { data: cats, error: e1 } = await supabase.from("categories").select("id, slug, name, parent_id").is("deleted_at", null);
    if (e1) { setError(e1.message); setLoading(false); return; }
    const root = (cats || []).find((c) => c.slug === "danh-gia");
    const fam = (cats || []).filter((c) => root && (c.id === root.id || c.parent_id === root.id));
    const catName = Object.fromEntries(fam.map((c) => [c.id, c.name]));
    const [{ data: a, error: e2 }, { data: r, error: e3 }, { data: g, error: e4 }] = await Promise.all([
      supabase.from("articles").select("id, slug, title, status, published_at, category_id").in("category_id", fam.map((c) => c.id)).is("deleted_at", null).order("published_at", { ascending: false }),
      supabase.from("reviews").select("*"),
      supabase.from("review_genres").select("id, slug, name, sort_order, deleted_at").order("sort_order"),
    ]);
    const err = e2 || e3 || e4;
    if (err) setError(err.message);
    setArts((a || []).map((x) => ({ ...x, type: catName[x.category_id] || "" })));
    setReviews(Object.fromEntries((r || []).map((x) => [x.article_id, x])));
    setGenres(g || []);
    setLoading(false);
  }, []);

  useEffect(() => { load(); }, [load]);

  const visible = useMemo(() => {
    const q = search.trim().toLowerCase();
    return arts.filter((a) => {
      const rv = reviews[a.id];
      return !q || [a.title, rv?.release_title, rv?.artist_name].some((v) => (v || "").toLowerCase().includes(q));
    });
  }, [arts, reviews, search]);
  const activeGenres = genres.filter((g) => !g.deleted_at);
  const gName = Object.fromEntries(genres.map((g) => [g.slug, g.name]));

  function startEdit(article) {
    const rv = reviews[article.id];
    setError("");
    setEdit({
      article,
      form: rv ? {
        release_title: rv.release_title, artist_name: rv.artist_name, artwork_url: rv.artwork_url || "",
        genres: rv.genres || [], release_date: rv.release_date || "", release_info: rv.release_info || "",
        score: rv.score ?? "", essential: rv.essential, featured: rv.featured,
        related: (rv.related_artists || []).join(", "), spotify: rv.extra?.spotify || "", artwork_credit: rv.extra?.artwork_credit || "", label: rv.extra?.label || "",
      } : { ...EMPTY },
    });
  }
  const set = (k, v) => setEdit((e) => ({ ...e, form: { ...e.form, [k]: v } }));

  async function submit(ev) {
    ev.preventDefault();
    const f = edit.form;
    if (!f.release_title.trim() || !f.artist_name.trim()) return setError("Tên tác phẩm và nghệ sĩ là bắt buộc.");
    let score = null;
    if (String(f.score).trim() !== "") {
      score = Math.round(parseFloat(String(f.score).replace(",", ".")) * 10) / 10;
      if (Number.isNaN(score) || score < 0 || score > 10) return setError("Điểm phải từ 0.0 đến 10.0.");
    }
    const old = reviews[edit.article.id];
    const payload = {
      article_id: edit.article.id,
      release_title: f.release_title.trim(), artist_name: f.artist_name.trim(),
      artwork_url: f.artwork_url.trim() || null, genres: f.genres, release_date: f.release_date || null,
      release_info: f.release_info.trim() || null, score, essential: f.essential, featured: f.featured,
      related_artists: f.related.split(",").map((s) => s.trim()).filter(Boolean),
      extra: { ...(old?.extra || {}), spotify: f.spotify.trim() || undefined, artwork_credit: f.artwork_credit.trim() || undefined, label: f.label.trim() || undefined },
    };
    setSaving(true);
    if (f.featured) {
      // chỉ 1 bài Featured trên trang chủ Reviews
      await supabase.from("reviews").update({ featured: false }).neq("article_id", edit.article.id).eq("featured", true);
    }
    const { error: err } = await supabase.from("reviews").upsert(payload, { onConflict: "article_id" });
    setSaving(false);
    if (err) return setError(err.message);
    recordActivity?.("review_saved", "article", edit.article.id, {
      title: payload.release_title, score, essential: f.essential, featured: f.featured,
      score_changed: old && Number(old.score) !== score ? { from: old.score, to: score } : undefined,
    });
    setEdit(null);
    load();
  }

  async function toggle(article, field) {
    const rv = reviews[article.id];
    if (!rv) return startEdit(article);
    const next = !rv[field];
    if (field === "featured" && next) {
      await supabase.from("reviews").update({ featured: false }).eq("featured", true);
    }
    const { error: err } = await supabase.from("reviews").update({ [field]: next }).eq("article_id", article.id);
    if (err) return setError(err.message);
    recordActivity?.(`review_${field}_${next ? "on" : "off"}`, "article", article.id, { title: rv.release_title });
    load();
  }

  async function addGenre(ev) {
    ev.preventDefault();
    const name = newGenre.trim();
    if (!name) return;
    const slug = name.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
    const sort = Math.max(0, ...genres.map((g) => g.sort_order || 0)) + 10;
    const { error: err } = await supabase.from("review_genres").insert({ slug, name, sort_order: sort });
    if (err) return setError(err.code === "23505" ? "Thể loại này đã có." : err.message);
    recordActivity?.("review_genre_added", "review_genre", null, { slug, name });
    setNewGenre("");
    load();
  }

  async function renameGenre(g) {
    const name = window.prompt("Tên thể loại", g.name);
    if (!name || name.trim() === g.name) return;
    const { error: err } = await supabase.from("review_genres").update({ name: name.trim() }).eq("id", g.id);
    if (err) return setError(err.message);
    load();
  }

  async function toggleGenre(g) {
    const { error: err } = await supabase.from("review_genres").update({ deleted_at: g.deleted_at ? null : new Date().toISOString() }).eq("id", g.id);
    if (err) return setError(err.message);
    load();
  }

  const f = edit?.form;
  return (
    <div className="page">
      <div className="page__header"><h1>Reviews</h1></div>
      <p className="muted small">
        Dữ liệu phê bình cho mọi bài thuộc chuyên mục <strong>Reviews</strong>. <strong>Loại phát hành</strong> = tiểu mục của bài
        (Album / EP / Single / Live / Reissue Reviews — sửa trong Articles, thêm loại ở Categories). Điểm 0.0–10.0, một chữ số thập phân.
        <strong> TNC Essential</strong> do biên tập viên chọn, không tự động theo điểm. <strong>Featured</strong>: 1 bài lớn đầu trang Reviews.
        Bài chưa có dữ liệu Reviews vẫn hiện như bài thường.
      </p>

      {edit && (
        <form className="form" onSubmit={submit} style={{ marginBottom: 20 }}>
          <p><strong>{edit.article.title}</strong> <span className="muted small">· {edit.article.type}</span></p>
          <div className="form-grid">
            <label>Tên tác phẩm (album / EP / single / buổi diễn) *
              <input value={f.release_title} onChange={(e) => set("release_title", e.target.value)} required /></label>
            <label>Nghệ sĩ *
              <input value={f.artist_name} onChange={(e) => set("artist_name", e.target.value)} required /></label>
            <label>Điểm (0.0–10.0) {String(f.score).trim() !== "" && !Number.isNaN(parseFloat(String(f.score).replace(",", "."))) && <span className="muted small">— {scoreLabel(parseFloat(String(f.score).replace(",", ".")))}</span>}
              <input inputMode="decimal" value={f.score} onChange={(e) => set("score", e.target.value)} placeholder="vd 7.8" /></label>
            <label>Ngày phát hành
              <input type="date" value={f.release_date} onChange={(e) => set("release_date", e.target.value)} /></label>
            <label>Thông tin phát hành (hãng, định dạng…)
              <input value={f.release_info} onChange={(e) => set("release_info", e.target.value)} placeholder="vd 12 Trái Lê" /></label>
            <label>Nghệ sĩ liên quan (phẩy ngăn cách — dùng để tìm "bài khác về nghệ sĩ")
              <input value={f.related} onChange={(e) => set("related", e.target.value)} /></label>
            <label>Ảnh bìa vuông chính thức (URL — để trống thì dùng ảnh bìa bài, không cắt)
              <input value={f.artwork_url} onChange={(e) => set("artwork_url", e.target.value)} placeholder="https://i.scdn.co/image/…" /></label>
            <label>Ghi nguồn ảnh bìa vuông
              <input value={f.artwork_credit} onChange={(e) => set("artwork_credit", e.target.value)} placeholder="Ảnh bìa chính thức: <nghệ sĩ/hãng> (Spotify)" /></label>
            <label>Hãng đĩa / phát hành (Label)
              <input value={f.label} onChange={(e) => set("label", e.target.value)} placeholder="vd: M Music Records" /></label>
            <label>Link nghe (Spotify)
              <input value={f.spotify} onChange={(e) => set("spotify", e.target.value)} placeholder="https://open.spotify.com/album/…" /></label>
          </div>
          {f.artwork_url && <img src={f.artwork_url} alt="" style={{ width: 120, height: 120, objectFit: "cover", border: "1px solid #ddd" }} />}
          <div className="toolbar" style={{ flexWrap: "wrap" }}>
            <span className="small"><strong>Thể loại:</strong></span>
            {activeGenres.map((g) => (
              <label key={g.slug} className="checkbox-inline">
                <input type="checkbox" checked={f.genres.includes(g.slug)}
                  onChange={(e) => set("genres", e.target.checked ? [...f.genres, g.slug] : f.genres.filter((x) => x !== g.slug))} />
                {g.name}
              </label>
            ))}
          </div>
          <div className="toolbar">
            <label className="checkbox-inline"><input type="checkbox" checked={f.essential} onChange={(e) => set("essential", e.target.checked)} /> TNC Essential</label>
            <label className="checkbox-inline"><input type="checkbox" checked={f.featured} onChange={(e) => set("featured", e.target.checked)} /> Featured (đầu trang Reviews)</label>
          </div>
          {error && <p className="field-error">{error}</p>}
          <div className="form-actions">
            <button type="button" className="btn btn--ghost" onClick={() => setEdit(null)}>Huỷ</button>
            <button type="submit" className="btn btn--solid" disabled={saving}>{saving ? "Đang lưu…" : "Lưu"}</button>
          </div>
        </form>
      )}

      <div className="toolbar">
        <input type="search" aria-label="Tìm" placeholder="Tìm bài, tác phẩm, nghệ sĩ…" value={search} onChange={(e) => setSearch(e.target.value)} style={{ minWidth: 260 }} />
      </div>
      {!edit && error && <p className="field-error">{error}</p>}
      {loading ? <p className="muted">Đang tải…</p> : (
        <table className="data-table">
          <thead><tr><th></th><th>Tác phẩm · Nghệ sĩ</th><th>Loại</th><th>Thể loại</th><th>Điểm</th><th>Essential</th><th>Featured</th><th></th></tr></thead>
          <tbody>
            {visible.map((a) => {
              const rv = reviews[a.id];
              return (
                <tr key={a.id}>
                  <td>{rv?.artwork_url ? <img src={rv.artwork_url} alt="" style={{ width: 44, height: 44, objectFit: "cover" }} /> : null}</td>
                  <td>
                    {rv ? <><strong><em>{rv.release_title}</em></strong> · {rv.artist_name}</> : <span className="muted">Chưa có dữ liệu Reviews</span>}
                    <div className="muted small"><Link to={`/articles/${a.id}`}>{a.title}</Link>{a.status !== "published" ? ` · ${a.status}` : ""}</div>
                  </td>
                  <td className="small">{a.type}</td>
                  <td className="small">{(rv?.genres || []).map((g) => gName[g] || g).join(" / ")}</td>
                  <td>{rv?.score != null ? <strong title={scoreLabel(Number(rv.score))}>{Number(rv.score).toFixed(1)}</strong> : "—"}</td>
                  <td><input type="checkbox" aria-label="TNC Essential" checked={!!rv?.essential} onChange={() => toggle(a, "essential")} /></td>
                  <td><input type="checkbox" aria-label="Featured" checked={!!rv?.featured} onChange={() => toggle(a, "featured")} /></td>
                  <td><button className="btn btn--ghost btn--sm" onClick={() => startEdit(a)}>{rv ? "Sửa" : "+ Thêm dữ liệu"}</button></td>
                </tr>
              );
            })}
            {visible.length === 0 && <tr><td colSpan={8} className="muted">Không có bài nào.</td></tr>}
          </tbody>
        </table>
      )}

      <h2 style={{ marginTop: 32 }}>Thể loại</h2>
      <p className="muted small">Danh sách lọc "Browse by Genre" trên trang Reviews. Ẩn thì không hiện trên site (dữ liệu bài giữ nguyên).</p>
      <form className="toolbar" onSubmit={addGenre}>
        <input value={newGenre} onChange={(e) => setNewGenre(e.target.value)} placeholder="Thêm thể loại, vd V-pop" />
        <button className="btn btn--solid btn--sm" type="submit">+ Thêm</button>
      </form>
      <div className="toolbar" style={{ flexWrap: "wrap" }}>
        {genres.map((g) => (
          <span key={g.id} className={`btn btn--sm ${g.deleted_at ? "btn--ghost" : ""}`} style={{ opacity: g.deleted_at ? 0.5 : 1 }}>
            {g.name}{" "}
            <button type="button" className="btn btn--ghost btn--sm" onClick={() => renameGenre(g)}>Sửa</button>
            <button type="button" className="btn btn--ghost btn--sm" onClick={() => toggleGenre(g)}>{g.deleted_at ? "Hiện" : "Ẩn"}</button>
          </span>
        ))}
      </div>
    </div>
  );
}
