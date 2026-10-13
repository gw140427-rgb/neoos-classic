import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "dist");
const port = Number(process.env.PORT || 8080);
const host = process.env.HOST || "0.0.0.0";
const bridgeUrl = (process.env.NEOOS_LINUX_BRIDGE_URL || "http://linux:8081").replace(/\/$/, "");
const token = (process.env.NEOOS_BRIDGE_TOKEN || "").trim();
const maxBody = 16 * 1024;
const maxCommand = 1000;
const mime = { ".html":"text/html; charset=utf-8", ".js":"text/javascript; charset=utf-8", ".css":"text/css; charset=utf-8", ".svg":"image/svg+xml", ".png":"image/png", ".ico":"image/x-icon", ".woff2":"font/woff2" };

function send(res, status, payload, type = "application/json; charset=utf-8") {
  const body = typeof payload === "string" ? payload : JSON.stringify(payload);
  res.writeHead(status, {
    "Content-Type": type, "Content-Length": Buffer.byteLength(body),
    "X-Content-Type-Options": "nosniff", "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'self'; connect-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; base-uri 'self'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
  });
  res.end(body);
}

function sameOrigin(req) {
  try { return Boolean(req.headers.origin) && new URL(req.headers.origin).host === req.headers.host; }
  catch { return false; }
}

async function bridgeHealth() {
  try { return (await fetch(`${bridgeUrl}/health`, { signal: AbortSignal.timeout(2500) })).ok; }
  catch { return false; }
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url || "/", "http://localhost");
  if (url.pathname === "/api/linux/health" && req.method === "GET") {
    const connected = await bridgeHealth();
    const terminalEnabled = connected && token.length >= 32;
    return send(res, 200, {
      connected, terminalEnabled,
      message: !connected ? "Debian 컨테이너에 연결할 수 없습니다" :
        terminalEnabled ? "실제 Debian Linux 연결됨" : "Linux는 연결됐지만 NEOOS_BRIDGE_TOKEN 설정이 필요합니다",
    });
  }

  if (url.pathname === "/api/linux/exec" && req.method === "POST") {
    if (!sameOrigin(req)) return send(res, 403, { ok:false, error:"같은 출처의 로컬 패널 요청만 허용됩니다." });
    if (token.length < 32) return send(res, 503, { ok:false, error:"NEOOS_BRIDGE_TOKEN을 32자 이상으로 설정하세요." });
    let raw = "";
    for await (const chunk of req) {
      raw += chunk;
      if (Buffer.byteLength(raw) > maxBody) return send(res, 413, { ok:false, error:"요청이 너무 큽니다." });
    }
    let data;
    try { data = JSON.parse(raw); } catch { return send(res, 400, { ok:false, error:"JSON 요청을 확인하세요." }); }
    if (typeof data.command !== "string" || !data.command.trim()) return send(res, 400, { ok:false, error:"명령어가 없습니다." });
    if (data.command.length > maxCommand) return send(res, 413, { ok:false, error:"명령어는 1000자 이하여야 합니다." });
    try {
      const response = await fetch(`${bridgeUrl}/exec`, {
        method:"POST", headers:{"Content-Type":"application/json", Authorization:`Bearer ${token}`},
        body:JSON.stringify({command:data.command}), signal:AbortSignal.timeout(10000),
      });
      const result = await response.json();
      return send(res, response.ok ? 200 : response.status, result);
    } catch { return send(res, 502, {ok:false,error:"Linux 브리지 응답이 없습니다. 컨테이너 상태를 확인하세요."}); }
  }

  if (url.pathname.startsWith("/api/")) return send(res, 404, {ok:false,error:"API 경로를 찾을 수 없습니다."});
  if (req.method !== "GET" && req.method !== "HEAD") return send(res, 405, "Method not allowed", "text/plain; charset=utf-8");
  let pathname;
  try { pathname = decodeURIComponent(url.pathname); } catch { return send(res, 400, "Bad Request", "text/plain; charset=utf-8"); }
  let target = path.resolve(root, `.${pathname}`);
  if (!target.startsWith(root + path.sep) && target !== root) return send(res, 403, "Forbidden", "text/plain; charset=utf-8");
  try {
    if (!fs.existsSync(target) || fs.statSync(target).isDirectory()) target = path.join(root, "index.html");
    const body = fs.readFileSync(target);
    res.writeHead(200, {
      "Content-Type":mime[path.extname(target)] || "application/octet-stream", "Content-Length":body.length,
      "X-Content-Type-Options":"nosniff", "Cache-Control":path.basename(target)==="index.html" ? "no-cache":"public, max-age=3600",
      "Content-Security-Policy":"default-src 'self'; connect-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; base-uri 'self'; frame-ancestors 'none'",
      "Referrer-Policy":"no-referrer",
    });
    if (req.method === "HEAD") return res.end();
    return res.end(body);
  } catch { return send(res, 500, "Internal Server Error", "text/plain; charset=utf-8"); }
});

server.listen(port, host, () => console.log(`NeoOS local panel listening on ${host}:${port}; Linux bridge: ${bridgeUrl}`));
