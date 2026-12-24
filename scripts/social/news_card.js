#!/usr/bin/env node
/*
 * Thẻ ảnh tin bài cho Facebook — mẫu A (Chủ nhiệm duyệt 23/12/2026).
 * 1080×1350 (4:5): ảnh bìa của bài ở trên · logo TNC (scripts/social/assets/tnc-logo.png)
 * · vạch đỏ · tên chuyên mục · tiêu đề IN HOA đậm, một cụm tô đỏ · credit ảnh nhỏ + thenewculture.net.
 *
 * Dùng:
 *   node scripts/social/news_card.js --slug <slug> [--out <file.png>] [--hl "cụm tô đỏ"]
 *        [--focus "50% 30%"|left|right|top|bottom]  dời khung cắt ảnh (CSS object-position, mặc định center)
 *        [--logo left|right]  góc đặt logo (mặc định right) — dùng khi ảnh gốc có logo/chữ ở góc phải (Marketing 24/12/2026)
 *        [--title "tiêu đề rút gọn cho thẻ"] [--eyebrow "Concert & Sự kiện · Hà Nội"]
 *   In ra JSON {slug, file, title, highlight, credit}. Sau đó:
 *   python3 scripts/social/fb_post.py --slug <slug> --message-file m.txt --at 19:15 --images <file>
 *
 * Quy tắc (PLAYBOOK §6, §7b):
 *  - Ảnh = ảnh bìa ĐÃ MIRROR trên site (og:image) — cùng ảnh hợp lệ của bài; bài chưa có ảnh riêng → thoát lỗi.
 *  - Tiêu đề lấy từ bài (được rút gọn bằng --title nhưng KHÔNG giật tít, không viết kiểu "GI.À").
 *  - Credit ảnh ghi nhỏ ngay trên thẻ (chữ post ảnh không có credit).
 *  - Tô đỏ: --hl nếu có; không thì phần sau dấu ":"; không có thì phần sau dấu phẩy đầu; không có nữa thì ~1/3 cuối.
 */
const fs = require('fs');
const os = require('os');
const path = require('path');
const { chromium } = require('playwright');

const SB = 'https://fbszztwnkyvvrrstpcmr.supabase.co/rest/v1';
const KEY = process.env.SUPABASE_ANON_KEY || 'sb_publishable_bnSPAKzgE95GN5ieou1e5w_70PBxTCQ';
const SITE = 'https://thenewculture.net';
const UA = { 'User-Agent': 'TNCNewsdeskBot/1.0 (social card)' };

function arg(name, def) {
  const i = process.argv.indexOf('--' + name);
  return i > 0 ? process.argv[i + 1] : def;
}
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

async function rest(q) {
  const r = await fetch(`${SB}/${q}`, { headers: { apikey: KEY, Authorization: `Bearer ${KEY}` } });
  if (!r.ok) throw new Error(`REST ${r.status}`);
  return r.json();
}

function splitHighlight(title, hl) {
  if (hl) {
    const i = title.toLowerCase().indexOf(hl.toLowerCase());
    if (i >= 0) return [title.slice(0, i), title.slice(i, i + hl.length), title.slice(i + hl.length)];
  }
  const c = title.indexOf(':');
  if (c > 0 && c < title.length - 8) return [title.slice(0, c + 1) + ' ', title.slice(c + 1).trim(), ''];
  const k1 = title.indexOf(', ');
  if (k1 > 15 && k1 < title.length - 12) return [title.slice(0, k1 + 1) + ' ', title.slice(k1 + 2), ''];
  const w = title.split(/\s+/);
  const k = Math.max(1, Math.round(w.length * 0.66));
  return [w.slice(0, k).join(' ') + ' ', w.slice(k).join(' '), ''];
}

function shortCredit(c) {
  c = (c || '').replace(/\s*\(https?:\/\/[^)]*\)\s*/g, ' ').replace(/\s+/g, ' ').trim();
  c = c.replace(/\s*["“][^"”]*["”]\s*/g, ' ').replace(/\s+([—,])/g, ' $1').replace(/\s+/g, ' ').trim();
  if (!c) return '';
  if (!/^Ảnh/i.test(c)) c = 'Ảnh: ' + c;
  return c.length > 110 ? c.slice(0, 107).replace(/\s+\S*$/, '') + '…' : c;
}

(async () => {
  const slug = arg('slug');
  if (!slug) { console.error('Thiếu --slug'); process.exit(2); }
  const rows = await rest(`articles?select=title,cover_credit,category_id&slug=eq.${encodeURIComponent(slug)}&deleted_at=is.null`);
  if (!rows.length) { console.error('Không thấy bài'); process.exit(2); }
  const a = rows[0];
  let eyebrow = arg('eyebrow');
  if (!eyebrow && a.category_id) {
    const c = await rest(`categories?select=name&id=eq.${a.category_id}`);
    eyebrow = c[0] ? c[0].name : '';
  }
  // ảnh bìa đã mirror trên site
  const html = await (await fetch(`${SITE}/article-${slug}.html`, { headers: UA })).text();
  const m = html.match(/property="og:image" content="([^"]+)"/);
  if (!m || /og-default/.test(m[1])) { console.error('LỖI: bài chưa có ảnh bìa riêng trên site — dùng post link'); process.exit(3); }
  const img = Buffer.from(await (await fetch(m[1], { headers: UA })).arrayBuffer());
  const imgUri = `data:${img[0] === 0x89 ? 'image/png' : 'image/jpeg'};base64,${img.toString('base64')}`;
  const logo = fs.readFileSync(path.join(__dirname, 'assets', 'tnc-logo.png')).toString('base64');

  let n = 0;
  const title = arg('title', a.title).replace(/"/g, () => (n++ % 2 ? '”' : '“'));
  const [p1, p2, p3] = splitHighlight(title, arg('hl'));
  const FOCUS = (arg('focus', 'center') || 'center').replace(/[^\w% .-]/g, '');
  const LSIDE = arg('logo', 'right') === 'left' ? 'left' : 'right';
  const credit = shortCredit(a.cover_credit);
  const page = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;800;900&display=swap" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:#fff;font-family:Inter,Arial,sans-serif;color:#0B0B0B;position:relative;overflow:hidden}
.ph{height:760px;position:relative;background:#000}
.ph img.c{width:100%;height:100%;object-fit:cover;object-position:${FOCUS};display:block}
.scrim{position:absolute;top:0;${LSIDE}:0;width:620px;height:300px;background:radial-gradient(ellipse at ${LSIDE === 'left' ? '15%' : '85%'} 18%,rgba(0,0,0,.55),rgba(0,0,0,.25) 45%,rgba(0,0,0,0) 72%)}
.logo{position:absolute;top:34px;${LSIDE}:40px}
.logo img{display:block;width:290px;height:auto;filter:drop-shadow(0 2px 6px rgba(0,0,0,.7)) drop-shadow(0 0 2px rgba(0,0,0,.6))}
.bar{height:10px;background:#E11D0F}
.txt{position:absolute;top:770px;left:0;right:0;bottom:90px;padding:40px 60px 0;display:flex;flex-direction:column}
.eb{font:800 22px/1 Inter,Arial;letter-spacing:3px;color:#E11D0F;text-transform:uppercase;margin-bottom:22px}
h1{font-weight:900;font-size:68px;line-height:1.12;text-transform:uppercase;letter-spacing:-.5px;border-left:10px solid #E11D0F;padding-left:28px}
h1 em{font-style:normal;color:#E11D0F}
.ft{position:absolute;left:60px;right:60px;bottom:34px;display:flex;justify-content:space-between;align-items:flex-end;gap:30px;font:500 18px/1.3 Inter,Arial;color:#6b6b6b}
.ft b{color:#0B0B0B;font-weight:800;letter-spacing:1px;white-space:nowrap}
</style></head><body>
<div class="ph"><img class="c" src="${imgUri}"><div class="scrim"></div><div class="logo"><img src="data:image/png;base64,${logo}"></div></div>
<div class="bar"></div>
<div class="txt">${eyebrow ? `<div class="eb">${esc(eyebrow)}</div>` : ''}<h1 id="h">${esc(p1)}<em>${esc(p2)}</em>${esc(p3)}</h1></div>
<div class="ft"><span>${esc(credit)}</span><b>THENEWCULTURE.NET</b></div>
</body></html>`;

  const out = arg('out', path.join(os.tmpdir(), `card-${slug}.png`));
  const browser = await chromium.launch();
  const p = await browser.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.setContent(page, { waitUntil: 'networkidle' }).catch(() => {});
  await p.evaluate(() => document.fonts.ready);
  // co chữ cho vừa khung tiêu đề (68px → tối thiểu 38px)
  const size = await p.evaluate(() => {
    const h = document.getElementById('h'), box = document.querySelector('.txt');
    const eb = document.querySelector('.eb');
    const avail = box.clientHeight - 40 - (eb ? eb.offsetHeight + 22 : 0);
    let s = 68;
    while (s > 38 && h.offsetHeight > avail) { s -= 2; h.style.fontSize = s + 'px'; }
    return { s, overflow: h.offsetHeight > avail };
  });
  await p.screenshot({ path: out });
  await browser.close();
  if (size.overflow) console.error('CẢNH BÁO: tiêu đề quá dài cho thẻ — dùng --title để rút gọn (giữ đúng nghĩa)');
  console.log(JSON.stringify({ slug, file: out, title, highlight: p2, font_px: size.s, overflow: size.overflow, credit }, null, 0));
})().catch((e) => { console.error('LỖI', e.message); process.exit(1); });
