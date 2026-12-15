// Capturas de tela do Cadify via Chrome DevTools Protocol (Edge headless).
import { spawn } from "node:child_process";
import { writeFileSync, mkdirSync, readFileSync } from "node:fs";

const EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
const OUT = process.argv[2];
const SPEC = JSON.parse(readFileSync(process.argv[3], "utf8"));
const PORT = 9333;
const WEB = "http://localhost:5173";
const API = "http://127.0.0.1:8000/api";
const PW = "DemoCadify2026";
mkdirSync(OUT, { recursive: true });

const edge = spawn(EDGE, ["--headless=new", "--disable-gpu", "--hide-scrollbars", `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${OUT}/../edgeprof_shots`, "--no-first-run", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function getJSON(url, method = "GET") {
  for (let i = 0; i < 50; i++) {
    try { const r = await fetch(url, { method }); return await r.json(); } catch { await sleep(200); }
  }
  throw new Error("CDP indisponível");
}

async function session() {
  const t = await getJSON(`http://127.0.0.1:${PORT}/json/new?about:blank`, "PUT");
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener("open", r, { once: true }));
  let id = 0; const pend = new Map();
  ws.addEventListener("message", (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pend.has(m.id)) { const { res, rej } = pend.get(m.id); pend.delete(m.id); m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result); }
  });
  const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pend.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
  return { send, close: () => ws.close(), targetId: t.id };
}

async function evaluate(s, expr) {
  const r = await s.send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails));
  return r.result.value;
}

for (const shot of SPEC) {
  const s = await session();
  const w = shot.w || 1440, h = shot.h || 900, mobile = w < 768;
  await s.send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: shot.scale || 2, mobile });
  await s.send("Page.enable");
  await s.send("Page.navigate", { url: `${WEB}/login` });
  await sleep(1500);
  await evaluate(s, "localStorage.clear(); true");
  if (shot.user) {
    await evaluate(s, `fetch(${JSON.stringify(API + "/token/")}, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({username:${JSON.stringify(shot.user)}, password:${JSON.stringify(PW)}})}).then(r=>r.json()).then(t=>{localStorage.setItem('access_token',t.access);localStorage.setItem('refresh_token',t.refresh);return fetch(${JSON.stringify(API + "/usuarios/me/")},{headers:{Authorization:'Bearer '+t.access}})}).then(r=>r.json()).then(u=>{localStorage.setItem('user_profile',JSON.stringify(u));return u.username})`);
  }
  await s.send("Page.navigate", { url: WEB + (shot.path || "/login") });
  await sleep(shot.wait || 3000);
  if (shot.js) { await evaluate(s, shot.js); await sleep(shot.after || 1200); }
  let clip;
  if (shot.full) {
    const H = await evaluate(s, "Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)");
    const hh = Math.min(H, shot.maxh || 3000);
    await s.send("Emulation.setDeviceMetricsOverride", { width: w, height: hh, deviceScaleFactor: shot.scale || 2, mobile });
    await sleep(800);
  }
  const r = await s.send("Page.captureScreenshot", { format: "png" });
  writeFileSync(`${OUT}/${shot.name}.png`, Buffer.from(r.data, "base64"));
  console.log("ok", shot.name);
  await fetch(`http://127.0.0.1:${PORT}/json/close/${s.targetId}`).catch(() => {});
  s.close();
}
edge.kill();
process.exit(0);
