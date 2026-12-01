import { useCallback, useEffect, useMemo, useState } from "react";
import { supabase } from "../lib/supabaseClient";

// Rev 23 — "Nghệ sĩ BXH": danh sách nghệ sĩ quyết định bài nào vào nhóm ứng
// viên của 3 bảng TNC Selects (bảng chart_artists). Phân loại theo NGHỆ SĨ
// CHÍNH của bài (người đứng tên đầu tiên):
//   Nhạc Việt            → is_vietnamese (tắt = nghệ sĩ nước ngoài)
//   Hip-hop Underground  → is_underground_hiphop
//   Indie                → is_indie
// Routine tự động (thứ Sáu / ngày 1) đọc bảng này mỗi lần chạy, và tự thêm
// nghệ sĩ mới gặp trên bảng xếp hạng (ghi chú "tự thêm — chờ duyệt").
const EMPTY = { name: "", spotify: "", is_vietnamese: true, is_underground_hiphop: false, is_indie: false, note: "" };

const FILTERS = [
  { key: "all", label: "Tất cả" },
  { key: "ug", label: "Hip-hop Underground" },
  { key: "indie", label: "Indie" },
  { key: "foreign", label: "Nước ngoài" },
  { key: "pending", label: "Chờ duyệt" },
];

// Chấp nhận dán link open.spotify.com/artist/<id> hoặc ID 22 ký tự.
function extractSpotifyArtistId(raw) {
  const v = (raw || "").trim();
  if (!v) return null;
  const m = v.match(/artist[/:]([A-Za-z0-9]{22})/);
  if (m) return m[1];
  return /^[A-Za-z0-9]{22}$/.test(v) ? v : null;
}

const isPending = (a) => (a.note || "").includes("chờ duyệt");

export default function ChartArtistsManager() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [form, setForm] = useState(null); // null | {...EMPTY, id?}
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    const { data, error: err } = await supabase
      .from("chart_artists")
      .select("id, name, spotify_artist_id, is_vietnamese, is_underground_hiphop, is_indie, active, note, updated_at")
      .order("name");
    if (err) setError(err.message);
    setRows(data || []);
    setLoading(false);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const visible = useMemo(() => {
    const q = search.trim().toLowerCase();
    return rows.filter((a) => {
      if (q && !a.name.toLowerCase().includes(q)) return false;
      if (filter === "ug") return a.is_underground_hiphop;
      if (filter === "indie") return a.is_indie;
      if (filter === "foreign") return !a.is_vietnamese;
      if (filter === "pending") return isPending(a);
      return true;
    });
  }, [rows, filter, search]);

  const counts = useMemo(
    () => ({
      ug: rows.filter((a) => a.is_underground_hiphop && a.active).length,
      indie: rows.filter((a) => a.is_indie && a.active).length,
      pending: rows.filter(isPending).length,
    }),
    [rows]
  );

  // Bật/tắt 1 cờ ngay trên bảng — cập nhật lạc quan, lỗi thì tải lại.
  async function toggle(row, field) {
    const next = !row[field];
    setRows((prev) => prev.map((r) => (r.id === row.id ? { ...r, [field]: next } : r)));
    const { error: err } = await supabase.from("chart_artists").update({ [field]: next }).eq("id", row.id);
    if (err) {
      setError(err.message);
      load();
    }
  }

  async function approve(row) {
    const note = (row.note || "").replace(/;?\s*(đề xuất ban đầu — )?chờ ban biên tập duyệt|;?\s*tự thêm — chờ duyệt/g, "").trim() || null;
    const { error: err } = await supabase.from("chart_artists").update({ note }).eq("id", row.id);
    if (err) return setError(err.message);
    setRows((prev) => prev.map((r) => (r.id === row.id ? { ...r, note } : r)));
  }

  function startEdit(row) {
    setForm({
      id: row.id,
      name: row.name,
      spotify: row.spotify_artist_id || "",
      is_vietnamese: row.is_vietnamese,
      is_underground_hiphop: row.is_underground_hiphop,
      is_indie: row.is_indie,
      note: row.note || "",
    });
  }

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (!form.name.trim()) return setError("Tên nghệ sĩ là bắt buộc.");
    const sid = form.spotify.trim() ? extractSpotifyArtistId(form.spotify) : null;
    if (form.spotify.trim() && !sid) return setError("Spotify: dán link open.spotify.com/artist/... hoặc ID 22 ký tự.");
    const payload = {
      name: form.name.trim(),
      spotify_artist_id: sid,
      is_vietnamese: form.is_vietnamese,
      is_underground_hiphop: form.is_underground_hiphop,
      is_indie: form.is_indie,
      note: form.note.trim() || null,
    };
    setSaving(true);
    const q = form.id
      ? supabase.from("chart_artists").update(payload).eq("id", form.id)
      : supabase.from("chart_artists").insert(payload);
    const { error: err } = await q;
    setSaving(false);
    if (err) return setError(err.code === "23505" ? "Nghệ sĩ này đã có trong danh sách." : err.message);
    setForm(null);
    load();
  }

  async function remove(row) {
    if (!window.confirm(`Xoá "${row.name}" khỏi danh sách nghệ sĩ BXH?`)) return;
    const { error: err } = await supabase.from("chart_artists").delete().eq("id", row.id);
    if (err) return setError(err.message);
    load();
  }

  return (
    <div className="page">
      <div className="page__header">
        <h1>Nghệ sĩ BXH</h1>
        {!form && (
          <button className="btn btn--solid" onClick={() => setForm({ ...EMPTY })}>
            + Nghệ sĩ
          </button>
        )}
      </div>
      <p className="muted small">
        Quyết định bài nào được xét vào 3 bảng TNC Selects, theo <strong>nghệ sĩ chính</strong> của bài.
        <strong> Nhạc Việt</strong>: mọi nghệ sĩ Việt (bỏ chọn nếu là nghệ sĩ nước ngoài) ·
        <strong> Hip-hop Underground</strong>: rapper/nghệ sĩ hip-hop độc lập, không thuộc hãng lớn, không đi lên từ show
        truyền hình lớn · <strong>Indie</strong>: nghệ sĩ/ban nhạc indie. Điểm mỗi bảng = 50% thị phần lượt nghe Spotify
        + 50% thị phần lượt xem YouTube trong nhóm ứng viên. Bảng tuần chạy tối thứ Sáu, bảng tháng ngày 1.
      </p>

      {form && (
        <form className="form" onSubmit={submit} style={{ marginBottom: 20 }}>
          <div className="form-grid">
            <label>
              Tên nghệ sĩ *
              <input value={form.name} onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))} required />
            </label>
            <label>
              Spotify (link hoặc ID nghệ sĩ)
              <input
                value={form.spotify}
                onChange={(e) => setForm((f) => ({ ...f, spotify: e.target.value }))}
                placeholder="https://open.spotify.com/artist/..."
              />
            </label>
          </div>
          <div className="toolbar">
            <label className="checkbox-inline">
              <input type="checkbox" checked={form.is_vietnamese} onChange={(e) => setForm((f) => ({ ...f, is_vietnamese: e.target.checked }))} />
              Nghệ sĩ Việt (bảng Nhạc Việt)
            </label>
            <label className="checkbox-inline">
              <input type="checkbox" checked={form.is_underground_hiphop} onChange={(e) => setForm((f) => ({ ...f, is_underground_hiphop: e.target.checked }))} />
              Hip-hop Underground
            </label>
            <label className="checkbox-inline">
              <input type="checkbox" checked={form.is_indie} onChange={(e) => setForm((f) => ({ ...f, is_indie: e.target.checked }))} />
              Indie
            </label>
          </div>
          <label>
            Ghi chú
            <input value={form.note} onChange={(e) => setForm((f) => ({ ...f, note: e.target.value }))} />
          </label>
          {error && <p className="field-error">{error}</p>}
          <div className="form-actions">
            <button type="button" className="btn btn--ghost" onClick={() => setForm(null)}>
              Huỷ
            </button>
            <button type="submit" className="btn btn--solid" disabled={saving}>
              {saving ? "Đang lưu…" : "Lưu"}
            </button>
          </div>
        </form>
      )}

      <div className="toolbar">
        {FILTERS.map((f) => (
          <button
            key={f.key}
            type="button"
            className={`btn btn--sm ${filter === f.key ? "btn--solid" : "btn--ghost"}`}
            onClick={() => setFilter(f.key)}
          >
            {f.label}
            {f.key === "ug" && ` (${counts.ug})`}
            {f.key === "indie" && ` (${counts.indie})`}
            {f.key === "pending" && ` (${counts.pending})`}
          </button>
        ))}
        <input
          type="search"
          aria-label="Tìm nghệ sĩ"
          placeholder="Tìm nghệ sĩ…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={{ minWidth: 200 }}
        />
      </div>
      {!form && error && <p className="field-error">{error}</p>}

      {loading ? (
        <p className="muted">Đang tải…</p>
      ) : (
        <table className="data-table">
          <thead>
            <tr>
              <th>Nghệ sĩ</th>
              <th title="Bỏ chọn nếu là nghệ sĩ nước ngoài">Việt</th>
              <th>Underground</th>
              <th>Indie</th>
              <th>Hoạt động</th>
              <th>Ghi chú</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {visible.map((a) => (
              <tr key={a.id} className={a.active ? "" : "is-deleted"}>
                <td>
                  <strong>{a.name}</strong>
                  {a.spotify_artist_id ? (
                    <a className="muted small" href={`https://open.spotify.com/artist/${a.spotify_artist_id}`} target="_blank" rel="noreferrer">
                      {" "}
                      Spotify ↗
                    </a>
                  ) : (
                    <span className="muted small"> (chưa có Spotify ID)</span>
                  )}
                </td>
                <td>
                  <input type="checkbox" aria-label={`${a.name}: nghệ sĩ Việt`} checked={a.is_vietnamese} onChange={() => toggle(a, "is_vietnamese")} />
                </td>
                <td>
                  <input type="checkbox" aria-label={`${a.name}: Hip-hop Underground`} checked={a.is_underground_hiphop} onChange={() => toggle(a, "is_underground_hiphop")} />
                </td>
                <td>
                  <input type="checkbox" aria-label={`${a.name}: Indie`} checked={a.is_indie} onChange={() => toggle(a, "is_indie")} />
                </td>
                <td>
                  <input type="checkbox" aria-label={`${a.name}: đang dùng`} checked={a.active} onChange={() => toggle(a, "active")} />
                </td>
                <td className="muted small">{a.note}</td>
                <td style={{ whiteSpace: "nowrap" }}>
                  {isPending(a) && (
                    <button className="btn btn--ghost btn--sm" onClick={() => approve(a)}>
                      Duyệt
                    </button>
                  )}{" "}
                  <button className="btn btn--ghost btn--sm" onClick={() => startEdit(a)}>
                    Sửa
                  </button>{" "}
                  <button className="btn btn--ghost btn--sm" onClick={() => remove(a)}>
                    Xoá
                  </button>
                </td>
              </tr>
            ))}
            {visible.length === 0 && (
              <tr>
                <td colSpan={7} className="muted">
                  Không có nghệ sĩ nào khớp bộ lọc.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      )}
    </div>
  );
}
