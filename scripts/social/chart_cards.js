#!/usr/bin/env node
/*
 * Ảnh bảng xếp hạng TNC Selects cho Facebook (1080×1350, tỉ lệ 4:5 — chiếm
 * nhiều diện tích nhất trên news feed điện thoại).
 *
 * Mỗi bảng 1 ảnh: Top 5 (hạng, ▲▼/MỚI, ảnh thumbnail YouTube, tên bài, nghệ sĩ)
 * + đường dẫn bảng đầy đủ. Dữ liệu đọc thẳng cột ranking của bài đã đăng
 * (REST Supabase, publishable key — dữ liệu công khai).
 *
 * Dùng:
 *   node scripts/social/chart_cards.js <thư mục ra> [slug ...]
 *     không truyền slug → bảng tuần mới nhất của Nhạc Việt, Underground, Indie
 *     (bảng tháng: truyền slug, vd tnc-selects-viet-thang-12-2026)
 * In ra JSON: [{slug, label, file}]
 *
 * Dùng Playwright có sẵn trong môi trường (require('playwright')).
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const SB = 'https://fbszztwnkyvvrrstpcmr.supabase.co/rest/v1';
const KEY = process.env.SUPABASE_ANON_KEY || 'sb_publishable_bnSPAKzgE95GN5ieou1e5w_70PBxTCQ';
const CHARTS = [
  { key: 'viet', label: 'Nhạc Việt', file: 'bxh-nhac-viet', re: /^tnc-selects-viet-tuan-\d{4}-\d{2}-\d{2}$/ },
  { key: 'underground', label: 'Hip-hop Underground', file: 'bxh-underground', re: /^tnc-selects-(underground-)?tuan-\d{4}-\d{2}-\d{2}$/ },
  { key: 'indie', label: 'Indie', file: 'bxh-indie', re: /^tnc-selects-indie-tuan-\d{4}-\d{2}-\d{2}$/ },
  { key: 'thang-viet', label: 'Nhạc Việt', file: 'bxh-thang-nhac-viet', re: /^tnc-selects-viet-thang-\d{1,2}-\d{4}$/ },
  { key: 'thang-underground', label: 'Hip-hop Underground', file: 'bxh-thang-underground', re: /^tnc-selects-(underground-)?thang-\d{1,2}-\d{4}$/ },
  { key: 'thang-indie', label: 'Indie', file: 'bxh-thang-indie', re: /^tnc-selects-indie-thang-\d{1,2}-\d{4}$/ },
];

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function move(it) {
  const st = (it.status || '').toLowerCase();
  if (st === 'new') return '<span class="mv mv-new">MỚI</span>';
  if (st === 're') return '<span class="mv mv-re">TRỞ LẠI</span>';
  if (Number.isInteger(it.last_week) && Number.isInteger(it.rank)) {
    const d = it.last_week - it.rank;
    if (d > 0) return `<span class="mv mv-up">▲${d}</span>`;
    if (d < 0) return `<span class="mv mv-down">▼${-d}</span>`;
    return '<span class="mv mv-same">–</span>';
  }
  return '';
}

function weekRange(title) {
  const m = title.match(/TUẦN\s+(.+)$/i) || title.match(/THÁNG\s+(.+)$/i);
  return m ? m[1].trim() : '';
}

function html(article, chart) {
  const rows = (article.ranking || []).slice(0, 5).map((it) => {
    const img = it.youtube ? `<img src="https://i.ytimg.com/vi/${esc(it.youtube)}/mqdefault.jpg">` : '<div class="ph"></div>';
    return `<div class="row${it.rank === 1 ? ' first' : ''}">
      <div class="num">${String(it.rank).padStart(2, '0')}</div>
      <div class="thumb">${img}</div>
      <div class="txt"><div class="song">${esc(it.song)}</div><div class="artist">${esc(it.artist)}</div></div>
      <div class="badge">${move(it)}</div>
    </div>`;
  }).join('');
  const period = chart.key.startsWith('thang') ? 'THÁNG' : 'TUẦN';
  return `<!doctype html><html lang="vi" style="--h1:${chart.label.length > 12 ? 76 : 112}px"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500..800&family=Inter:wght@500..900&family=IBM+Plex+Mono:wght@500;600&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:#0d0d0d;color:#f4f1ea;font-family:Inter,sans-serif;padding:72px 72px 60px;display:flex;flex-direction:column;overflow:hidden}
.top{display:flex;justify-content:space-between;align-items:center;font-family:'IBM Plex Mono',monospace;font-size:26px;letter-spacing:.12em;color:#bdb8ad}
.brand{color:#f4f1ea;font-family:Inter;font-weight:900;letter-spacing:.02em;font-size:30px}
h1{font-family:Newsreader,serif;font-weight:700;font-size:var(--h1,112px);line-height:.95;letter-spacing:-.02em;margin-top:44px;text-transform:uppercase}
h1 span{color:#E11D0F}
.sub{font-family:'IBM Plex Mono',monospace;font-size:28px;color:#bdb8ad;margin-top:20px;letter-spacing:.06em}
.list{margin-top:36px;flex:1;min-height:0;display:flex;flex-direction:column;gap:16px}
.row{display:grid;grid-template-columns:104px 168px 1fr auto;align-items:center;gap:26px;border-top:2px solid #2c2c2c;padding-top:18px}
.row.first{border-top:4px solid #E11D0F}
.num{font-family:Newsreader,serif;font-weight:700;font-size:80px;color:#E11D0F;letter-spacing:-.04em;line-height:1}
.thumb{width:168px;height:95px;overflow:hidden;background:#222}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.ph{width:100%;height:100%;background:linear-gradient(135deg,#2a2a2a,#111)}
.song{font-family:Newsreader,serif;font-weight:600;font-size:40px;line-height:1.08;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.artist{font-family:'IBM Plex Mono',monospace;font-size:25px;color:#bdb8ad;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:560px}
.mv{font-family:'IBM Plex Mono',monospace;font-weight:600;font-size:24px;padding:6px 12px;border-radius:4px;white-space:nowrap}
.mv-new{background:#E11D0F;color:#fff}.mv-re{background:#f4f1ea;color:#0d0d0d}
.mv-up{color:#3ecf6a}.mv-down{color:#ff6b5e}.mv-same{color:#8a857c}
.foot{display:flex;justify-content:space-between;align-items:flex-end;font-family:'IBM Plex Mono',monospace;font-size:24px;color:#8a857c;border-top:2px solid #2c2c2c;padding-top:22px;margin-top:22px}
.foot b{color:#f4f1ea;font-weight:600}
.foot span{white-space:nowrap}
</style></head><body>
<div class="top"><span class="brand">THE NEW CULTURE</span><span>TNC SELECTS · ${period}</span></div>
<h1>Top 5<br><span>${esc(chart.label)}</span></h1>
<div class="sub">${esc(weekRange(article.title))} · Spotify + YouTube</div>
<div class="list">${rows}</div>
<div class="foot"><span>Bảng đầy đủ: <b>thenewculture.pages.dev/${chart.file}</b></span></div>
</body></html>`;
}

async function fetchJson(url) {
  const r = await fetch(url, { headers: { apikey: KEY, Authorization: `Bearer ${KEY}` } });
  if (!r.ok) throw new Error(`HTTP ${r.status} ${url}`);
  return r.json();
}

(async () => {
  const out = process.argv[2];
  if (!out) { console.error('Dùng: node chart_cards.js <thư mục ra> [slug ...]'); process.exit(2); }
  fs.mkdirSync(out, { recursive: true });
  const rows = await fetchJson(`${SB}/articles?select=slug,title,published_at,ranking&slug=like.tnc-selects*&status=eq.published&deleted_at=is.null&order=published_at.desc`);
  let picks = [];
  const want = process.argv.slice(3);
  if (want.length) {
    for (const s of want) {
      const a = rows.find((r) => r.slug === s);
      const c = CHARTS.find((c) => c.re.test(s));
      if (!a || !c) throw new Error(`Không tìm thấy bảng ${s}`);
      picks.push([a, c]);
    }
  } else {
    for (const c of CHARTS.slice(0, 3)) {
      const a = rows.find((r) => c.re.test(r.slug) && (r.ranking || []).length);
      if (a) picks.push([a, c]);
    }
  }
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  const result = [];
  for (const [a, c] of picks) {
    await page.setContent(html(a, c), { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const file = path.join(out, `${a.slug}.png`);
    await page.screenshot({ path: file, type: 'png' });
    result.push({ slug: a.slug, label: c.label, file });
  }
  await browser.close();
  console.log(JSON.stringify(result, null, 1));
})().catch((e) => { console.error(e.message || e); process.exit(1); });
