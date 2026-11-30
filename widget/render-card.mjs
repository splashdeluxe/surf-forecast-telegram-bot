#!/usr/bin/env node
// render-card.mjs <card.html> <out.png> [width=400] [scale=3]
// Renders a surf widget card HTML to a full-height PNG with headless Chromium
// (CDP over the built-in WebSocket). Used by the surf jobs' photo fallback
// while Telegram gates sendWidget. Prints "OK <w>x<h>" on success.
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const [htmlPath, outPath, widthArg, scaleArg] = process.argv.slice(2);
const WIDTH = parseInt(widthArg || "400", 10);
const SCALE = parseFloat(scaleArg || "3");
import { existsSync, readdirSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
function findChrome() {
  if (process.env.CHROME_BIN && existsSync(process.env.CHROME_BIN)) return process.env.CHROME_BIN;
  const cache = join(homedir(), ".cache", "ms-playwright");
  try {
    for (const d of readdirSync(cache).filter((x) => x.startsWith("chromium_headless_shell-")).sort().reverse()) {
      const p = join(cache, d, "chrome-headless-shell-linux64", "chrome-headless-shell");
      if (existsSync(p)) return p;
    }
    for (const d of readdirSync(cache).filter((x) => x.startsWith("chromium-")).sort().reverse()) {
      for (const sub of ["chrome-linux64/chrome", "chrome-linux/chrome"]) {
        const p = join(cache, d, sub);
        if (existsSync(p)) return p;
      }
    }
  } catch { /* no playwright cache */ }
  return "chromium";
}
const CHROME = findChrome();
const PORT = 9300 + (process.pid % 400);

const chrome = spawn(CHROME, [
  "--headless=new", "--disable-gpu", "--no-sandbox",
  `--remote-debugging-port=${PORT}`,
  `--user-data-dir=/tmp/cdp-prof-${process.pid}`,
  "about:blank",
], { stdio: "ignore" });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function main() {
  let target = null;
  for (let i = 0; i < 50 && !target; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/new?${encodeURIComponent(pathToFileURL(htmlPath).href)}`, { method: "PUT" });
      if (res.ok) target = await res.json();
    } catch { /* not up yet */ }
    if (!target) await sleep(200);
  }
  if (!target) throw new Error("could not create CDP target");

  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  let seq = 0;
  const pending = new Map();
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
  };
  const call = (method, params = {}) => new Promise((resolve) => {
    const id = ++seq; pending.set(id, resolve);
    ws.send(JSON.stringify({ id, method, params }));
  });

  await call("Page.enable");
  await call("Runtime.enable");
  await call("Emulation.setDeviceMetricsOverride",
    { width: WIDTH, height: 800, deviceScaleFactor: SCALE, mobile: false });
  await sleep(700); // let fonts/layout/animations settle on a frame
  // True content height = lowest element bottom + the page's bottom inset.
  // (getLayoutMetrics reports the viewport height for these templates.)
  const ev = await call("Runtime.evaluate", {
    expression: `(() => { let max = 0; for (const e of document.body.querySelectorAll('*')) { const r = e.getBoundingClientRect(); if (r.bottom > max) max = r.bottom; } return Math.ceil(max) + 10; })()`,
    returnByValue: true,
  });
  let h = ev.result && ev.result.result && ev.result.result.value;
  if (!h) {
    const metrics = await call("Page.getLayoutMetrics");
    h = Math.ceil(metrics.result.contentSize.height);
  }
  await call("Emulation.setDeviceMetricsOverride",
    { width: WIDTH, height: h, deviceScaleFactor: SCALE, mobile: false });
  await sleep(150);
  const shot = await call("Page.captureScreenshot",
    { format: "png", captureBeyondViewport: true, fromSurface: true });
  writeFileSync(outPath, Buffer.from(shot.result.data, "base64"));
  console.log(`OK ${WIDTH}x${h} @${SCALE}x -> ${outPath}`);
  ws.close();
}

main().catch((e) => { console.error("FAIL", e.message); process.exitCode = 1; })
  .finally(() => { chrome.kill("SIGKILL"); });
