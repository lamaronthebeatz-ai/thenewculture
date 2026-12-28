import { useCallback, useEffect, useMemo, useState } from "react";
import { supabase } from "../lib/supabaseClient";

// 28/12/2026 — "Lịch diễn": bảng public.events. Site hiển thị ở khối trang chủ
// "Lịch diễn trong tuần", trang lich-dien.html và trang su-kien-<slug>.html.
// Buổi diễn gắn bài viết (article) thì bấm tên vào thẳng bài; chưa có bài thì
// vào trang thông tin buổi diễn. Poster: dán link ảnh chính thức (trang bán vé /
// ban tổ chức) — lần build sau site tự lưu ảnh về.
const TYPES = ["Concert", "Lễ hội", "Countdown", "Lễ trao giải", "Hòa nhạc", "Live show", "Biểu diễn ngoài trời", "Showcase"];
const STATUS = [
  { v: "scheduled", l: "Bình thường" },
  { v: "sold_out", l: "Hết vé" },
  { v: "postponed", l: "Hoãn" },
  { v: "cancelled", l: "Đã hủy" },
];
const EMPTY = {
  title: "", slug: "", event_type: "Concert", artists: "", venue: "", city: "", date: "", time: "19:30", end_date: "", end_time: "",
  time_tbc: false, summary: "", description: "", price_text: "", tickets: "", article_slug: "", poster_url: "", poster_credit: "",
  source_url: "", status: "scheduled", is_published: true,
};

function slugify(s) {
  return (s || "")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d").replace(/Đ/g, "D")
    .toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 80);
}
// Giờ Việt Nam (+07) <-> ISO
const toIso = (d, t) => (d ? `${d}T${t || "00:00"}:00+07:00` : null);
function fromIso(iso) {
  if (!iso) return ["", ""];
  const x = new Date(new Date(iso).getTime() + 7 * 3600 * 1000).toISOString();
  return [x.slice(0, 10), x.slice(11, 16)];
}
// "Ticketbox | https://..." mỗi dòng 1 kênh
function parseTickets(txt) {
  return (txt || "").split("\n").map((l) => l.trim()).filter(Boolean).map((l) => {
    const m = l.match(/^(.*?)\s*[|–-]\s*(https?:\/\/\S+)$/) || l.match(/^()(https?:\/\/\S+)$/);
    if (!m) return null;
    let vendor = m[1].trim();
    if (!vendor) {
      try { vendor = new URL(m[2]).hostname.replace(/^www\./, "").split(".")[0]; } catch { vendor = "Mua vé"; }
      vendor = vendor.charAt(0).toUpperCase() + vendor.slice(1);
    }
    return { vendor, url: m[2] };
  }).filter(Boolean);
}
const fmtDay = (iso) => {
  const [d, t] = fromIso(iso);
  return d ? `${d.slice(8, 10)}/${d.slice(5, 7)}/${d.slice(0, 4)} ${t}` : "";
};

export default function EventsManager() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [form, setForm] = useState(null);
  const [saving, setSaving] = useState(false);
  const [showPast, setShowPast] = useState(false);
  const [search, setSearch] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    const { data, error: err } = await supabase
      .from("events")
      .select("*, articles(slug,title)")
      .is("deleted_at", null)
      .order("starts_at");
    if (err) setError(err.message);
    setRows(data || []);
    setLoading(false);
  }, []);
  useEffect(() => { load(); }, [load]);

  const visible = useMemo(() => {
    const now = Date.now() - 86400000;
    const q = search.trim().toLowerCase();
    return rows.filter((r) => {
      const last = new Date(r.ends_at || r.starts_at).getTime();
      if (!showPast && last < now) return false;
      if (q && !`${r.title} ${r.city} ${r.venue} ${(r.artists || []).join(" ")}`.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [rows, showPast, search]);

  function startEdit(r) {
    const [d, t] = fromIso(r.starts_at);
    const [ed, et] = fromIso(r.ends_at);
    setForm({
      id: r.id, title: r.title, slug: r.slug, event_type: r.event_type, artists: (r.artists || []).join(", "),
      venue: r.venue || "", city: r.city || "", date: d, time: t, end_date: ed, end_time: et, time_tbc: r.time_tbc,
      summary: r.summary || "", description: r.description || "", price_text: r.price_text || "",
      tickets: (r.ticket_links || []).map((x) => `${x.vendor} | ${x.url}`).join("\n"),
      article_slug: r.articles?.slug || "", poster_url: r.poster_url || "", poster_credit: r.poster_credit || "",
      source_url: r.source_url || "", status: r.status, is_published: r.is_published,
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  const set = (k) => (e) => {
    const v = e.target.type === "checkbox" ? e.target.checked : e.target.value;
    setForm((f) => ({ ...f, [k]: v, ...(k === "title" && !f.id ? { slug: slugify(v) } : {}) }));
  };

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (!form.title.trim() || !form.date) return setError("Tên buổi diễn và ngày là bắt buộc.");
    const slug = slugify(form.slug || form.title);
    let article_id = null;
    if (form.article_slug.trim()) {
      const s = form.article_slug.trim().replace(/^.*article-/, "").replace(/\.html.*$/, "");
      const { data: a } = await supabase.from("articles").select("id").eq("slug", s).is("deleted_at", null).maybeSingle();
      if (!a) return setError(`Không tìm thấy bài có slug "${s}".`);
      article_id = a.id;
    }
    const payload = {
      title: form.title.trim(), slug, event_type: form.event_type,
      artists: form.artists.split(",").map((x) => x.trim()).filter(Boolean),
      venue: form.venue.trim() || null, city: form.city.trim() || null,
      starts_at: toIso(form.date, form.time_tbc ? "00:00" : form.time),
      ends_at: form.end_date ? toIso(form.end_date, form.end_time || "23:59") : null,
      time_tbc: form.time_tbc, summary: form.summary.trim() || null, description: form.description.trim() || null,
      price_text: form.price_text.trim() || null, ticket_links: parseTickets(form.tickets), article_id,
      poster_url: form.poster_url.trim() || null, poster_credit: form.poster_credit.trim() || null,
      source_url: form.source_url.trim() || null, status: form.status, is_published: form.is_published,
      updated_at: new Date().toISOString(),
    };
    setSaving(true);
    const q = form.id ? supabase.from("events").update(payload).eq("id", form.id) : supabase.from("events").insert(payload);
    const { error: err } = await q;
    setSaving(false);
    if (err) return setError(err.code === "23505" ? "Slug đã tồn tại — đổi slug khác." : err.message);
    setForm(null);
    load();
  }

  async function remove(r) {
    if (!window.confirm(`Ẩn "${r.title}" khỏi lịch diễn?`)) return;
    const { error: err } = await supabase.from("events").update({ deleted_at: new Date().toISOString() }).eq("id", r.id);
    if (err) return setError(err.message);
    load();
  }

  return (
    <div className="page">
      <div className="page__header">
        <h1>Lịch diễn</h1>
        {!form && <button className="btn btn--solid" onClick={() => setForm({ ...EMPTY })}>+ Buổi diễn</button>}
      </div>
      <p className="muted small">
        Hiển thị ở khối <strong>Lịch diễn trong tuần</strong> (trang chủ), trang <strong>Lịch diễn</strong> và trang thông tin
        từng buổi. Có <strong>bài viết</strong> thì bấm tên vào thẳng bài; chưa có bài thì vào trang thông tin (nên viết phần
        mô tả). <strong>Poster</strong>: dán link ảnh poster chính thức từ trang bán vé/ban tổ chức — site tự lưu ảnh ở lần build
        sau. Kênh vé: mỗi dòng <code>Tên kênh | link</code>. Thay đổi hiện trên site sau lần build kế tiếp.
      </p>

      {form && (
        <form className="form" onSubmit={submit} style={{ marginBottom: 20 }}>
          <div className="form-grid">
            <label>Tên buổi diễn *<input value={form.title} onChange={set("title")} required /></label>
            <label>Slug (đường dẫn)<input value={form.slug} onChange={set("slug")} placeholder="tu-dong-theo-ten" /></label>
            <label>Loại
              <select value={form.event_type} onChange={set("event_type")}>
                {[...new Set([...TYPES, form.event_type])].map((t) => <option key={t}>{t}</option>)}
              </select>
            </label>
            <label>Tình trạng
              <select value={form.status} onChange={set("status")}>
                {STATUS.map((s) => <option key={s.v} value={s.v}>{s.l}</option>)}
              </select>
            </label>
            <label>Ngày *<input type="date" value={form.date} onChange={set("date")} required /></label>
            <label>Giờ bắt đầu<input type="time" value={form.time} onChange={set("time")} disabled={form.time_tbc} /></label>
            <label>Ngày kết thúc (nếu nhiều ngày / qua đêm)<input type="date" value={form.end_date} onChange={set("end_date")} /></label>
            <label>Giờ kết thúc<input type="time" value={form.end_time} onChange={set("end_time")} /></label>
            <label>Địa điểm<input value={form.venue} onChange={set("venue")} placeholder="Sân vận động Quốc gia Mỹ Đình" /></label>
            <label>Thành phố<input value={form.city} onChange={set("city")} placeholder="Hà Nội / TP.HCM / Đà Nẵng…" /></label>
            <label>Giá vé<input value={form.price_text} onChange={set("price_text")} placeholder="Từ 800.000 đồng / Miễn phí" /></label>
            <label>Bài viết TNC (slug hoặc link)<input value={form.article_slug} onChange={set("article_slug")} /></label>
            <label>Poster (link ảnh)<input value={form.poster_url} onChange={set("poster_url")} placeholder="https://…" /></label>
            <label>Ghi nguồn poster<input value={form.poster_credit} onChange={set("poster_credit")} placeholder="Poster: Ban tổ chức (Ticketbox)" /></label>
            <label>Nguồn đối chiếu (link)<input value={form.source_url} onChange={set("source_url")} /></label>
          </div>
          <div className="toolbar">
            <label className="checkbox-inline"><input type="checkbox" checked={form.time_tbc} onChange={set("time_tbc")} /> Giờ chưa công bố</label>
            <label className="checkbox-inline"><input type="checkbox" checked={form.is_published} onChange={set("is_published")} /> Hiện trên site</label>
          </div>
          <label>Nghệ sĩ (cách nhau bằng dấu phẩy)<input value={form.artists} onChange={set("artists")} /></label>
          <label>Kênh bán vé (mỗi dòng: Tên kênh | link)
            <textarea rows={3} value={form.tickets} onChange={set("tickets")} placeholder={"Ticketbox | https://ticketbox.vn/...\n1Zone | https://ticket.1zone.vn/..."} />
          </label>
          <label>Tóm tắt (1–2 câu, hiện ở danh sách)<textarea rows={2} value={form.summary} onChange={set("summary")} /></label>
          <label>Nội dung trang buổi diễn (Markdown)<textarea rows={6} value={form.description} onChange={set("description")} /></label>
          {form.poster_url && <img src={form.poster_url} alt="" style={{ maxWidth: 360, display: "block", margin: "8px 0" }} />}
          {error && <p className="field-error">{error}</p>}
          <div className="form-actions">
            <button type="button" className="btn btn--ghost" onClick={() => setForm(null)}>Huỷ</button>
            <button type="submit" className="btn btn--solid" disabled={saving}>{saving ? "Đang lưu…" : "Lưu"}</button>
          </div>
        </form>
      )}

      <div className="toolbar">
        <button type="button" className={`btn btn--sm ${showPast ? "btn--ghost" : "btn--solid"}`} onClick={() => setShowPast(false)}>Sắp diễn ra</button>
        <button type="button" className={`btn btn--sm ${showPast ? "btn--solid" : "btn--ghost"}`} onClick={() => setShowPast(true)}>Tất cả (gồm đã qua)</button>
        <input type="search" aria-label="Tìm buổi diễn" placeholder="Tìm tên, nghệ sĩ, thành phố…" value={search} onChange={(e) => setSearch(e.target.value)} style={{ minWidth: 220 }} />
      </div>
      {!form && error && <p className="field-error">{error}</p>}

      {loading ? <p className="muted">Đang tải…</p> : (
        <table className="data-table">
          <thead>
            <tr><th>Thời gian</th><th>Buổi diễn</th><th>Địa điểm</th><th>Vé</th><th>Bài / Poster</th><th></th></tr>
          </thead>
          <tbody>
            {visible.map((r) => (
              <tr key={r.id} className={r.is_published ? "" : "is-deleted"}>
                <td style={{ whiteSpace: "nowrap" }}>{fmtDay(r.starts_at)}{r.time_tbc && <span className="muted small"> (giờ chưa CB)</span>}</td>
                <td>
                  <span className="muted small">{r.event_type}{r.status !== "scheduled" && ` · ${STATUS.find((s) => s.v === r.status)?.l}`}</span><br />
                  <strong>{r.title}</strong>
                </td>
                <td className="small">{[r.venue, r.city].filter(Boolean).join(", ")}</td>
                <td className="small">
                  {(r.ticket_links || []).map((t) => <a key={t.url} href={t.url} target="_blank" rel="noreferrer">{t.vendor} ↗ </a>)}
                  {r.price_text && <div className="muted">{r.price_text}</div>}
                </td>
                <td className="small">{r.articles ? "✓ Có bài" : <span className="muted">Chưa có bài</span>}{r.poster_url ? " · Poster ✓" : ""}</td>
                <td style={{ whiteSpace: "nowrap" }}>
                  <a className="btn btn--ghost btn--sm" href={`https://thenewculture.net/su-kien-${r.slug}`} target="_blank" rel="noreferrer">Xem</a>{" "}
                  <button className="btn btn--ghost btn--sm" onClick={() => startEdit(r)}>Sửa</button>{" "}
                  <button className="btn btn--ghost btn--sm" onClick={() => remove(r)}>Ẩn</button>
                </td>
              </tr>
            ))}
            {visible.length === 0 && <tr><td colSpan={6} className="muted">Chưa có buổi diễn nào.</td></tr>}
          </tbody>
        </table>
      )}
    </div>
  );
}
