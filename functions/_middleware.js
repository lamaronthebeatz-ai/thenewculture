// Tên miền chính: thenewculture.net (12/12/2026).
// Mọi truy cập qua thenewculture.pages.dev hoặc www.thenewculture.net → 301 về tên miền chính,
// giữ nguyên đường dẫn + query (link cũ trên Facebook/Google không gãy, Google chuyển thứ hạng).
// Bản xem trước theo nhánh (<hash>.thenewculture.pages.dev) không bị chuyển.
const CANON = "thenewculture.net";
const OLD = new Set(["thenewculture.pages.dev", "www.thenewculture.net"]);

export async function onRequest(ctx) {
  const url = new URL(ctx.request.url);
  if (OLD.has(url.hostname)) {
    url.hostname = CANON;
    url.protocol = "https:";
    url.port = "";
    return Response.redirect(url.toString(), 301);
  }
  return ctx.next();
}
