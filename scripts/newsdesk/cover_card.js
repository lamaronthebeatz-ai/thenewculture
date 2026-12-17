#!/usr/bin/env node
/* Ảnh bìa ĐỒ HỌA TNC (1600×900) — bậc ảnh cuối, do TNC tự thiết kế nên không vướng quyền tác giả.
 * node scripts/newsdesk/cover_card.js <out.jpg> <json spec>
 * spec: {"kicker":"Tin tức · Concert & Sự kiện","title":"…","subject":"Tên nghệ sĩ/sự kiện","date":"17/12/2026","art":"<url ảnh chính chủ tuỳ chọn>"}
 * "art" (tuỳ chọn): artwork/poster CHÍNH CHỦ của đúng tác phẩm — đặt nguyên vẹn bên phải, không cắt, không chữ đè lên ảnh.
 */
const { chromium } = require('playwright');
const [out, raw] = process.argv.slice(2);
const s = JSON.parse(raw);
const esc = t => String(t || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const art = s.art ? `<div class="art"><img src="${esc(s.art)}"></div>` : '';
const html = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500..800&family=Inter:wght@500..900&display=swap" rel="stylesheet">
<style>*{margin:0;padding:0;box-sizing:border-box}
body{width:1600px;height:900px;background:#0d0d0d;color:#f4f1ea;font-family:Inter,sans-serif;display:flex;overflow:hidden}
.main{flex:1;padding:84px 90px 70px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;font-size:24px;letter-spacing:.14em;text-transform:uppercase;color:#bdb8ad}
.brand{color:#f4f1ea;font-weight:900;letter-spacing:.04em;font-size:28px;text-transform:none}
.bar{width:96px;height:8px;background:#E11D0F;margin:56px 0 34px}
.subj{font-size:30px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#E11D0F;margin-bottom:22px}
h1{font-family:Newsreader,serif;font-weight:700;font-size:var(--h,84px);line-height:1.02;letter-spacing:-.015em;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden}
.foot{margin-top:auto;display:flex;justify-content:space-between;font-size:22px;color:#8a857c;border-top:2px solid #2c2c2c;padding-top:22px}
.art{width:900px;height:900px;flex:none;background:#151515;display:flex;align-items:center;justify-content:center}
.art img{max-width:100%;max-height:100%;object-fit:contain}
body.has-art .main{padding-right:60px}
</style></head><body class="${s.art ? 'has-art' : ''}"><div class="main">
<div class="top"><span class="brand">The New Culture</span><span>${esc(s.kicker)}</span></div>
<div class="bar"></div>${s.subject ? `<div class="subj">${esc(s.subject)}</div>` : ''}
<h1>${esc(s.title)}</h1>
<div class="foot"><span>thenewculture.net</span><span>${esc(s.date)}</span></div></div>${art}</body></html>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 900 } });
  await p.setContent(html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(art => {  // co chữ tít cho vừa khung
    const h = document.querySelector('h1'); let px = art ? 66 : 84;
    h.style.setProperty('--h', px + 'px');
    while (h.scrollHeight > h.clientHeight + 2 && px > 44) { px -= 4; h.style.setProperty('--h', px + 'px'); }
  }, !!s.art);
  await p.screenshot({ path: out, type: 'jpeg', quality: 88 });
  await b.close();
})();
