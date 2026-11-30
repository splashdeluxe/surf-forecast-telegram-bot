#!/usr/bin/env node
// render-anim.mjs <card.html> <out.mp4> [width=400] [scale=2] [seconds=3.5] [fps=12]
// Captures a surf widget card's CSS animations with headless Chromium and
// encodes a seamlessly looping (boomerang) MP4 via ffmpeg, for sendAnimation.
// Prints "OK <w>x<h> <bytes>" on success.
import { spawn, execFileSync } from "node:child_process";
import { writeFileSync, mkdirSync, statSync, rmSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [htmlPath, outPath, widthArg, scaleArg, secArg, fpsArg] = process.argv.slice(2);
const WIDTH = parseInt(widthArg || "400", 10);
const SCALE = parseFloat(scaleArg || "2");
const SECONDS = parseFloat(secArg || "3.5");
const FPS = parseInt(fpsArg || "12", 10);
import { existsSync, readdirSync } from "node:fs";
import { homedir } from "node:os";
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
const PORT = 9700 + (process.pid % 250);
const frameDir = join(tmpdir(), `anim-frames-${process.pid}`);
mkdirSync(frameDir, { recursive: true });

const chrome = spawn(CHROME, [
  "--headless=new", "--disable-gpu", "--no-sandbox",
  `--remote-debugging-port=${PORT}`,
  `--user-data-dir=/tmp/cdp-anim-${process.pid}`,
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
  await sleep(700);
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
  await sleep(200);

  const frames = Math.round(SECONDS * FPS);
  const interval = 1000 / FPS;
  for (let i = 0; i < frames; i++) {
    const t0 = Date.now();
    const shot = await call("Page.captureScreenshot",
      { format: "png", captureBeyondViewport: true, fromSurface: true });
    writeFileSync(join(frameDir, `f${String(i).padStart(3, "0")}.png`),
      Buffer.from(shot.result.data, "base64"));
    const dt = Date.now() - t0;
    if (dt < interval) await sleep(interval - dt);
  }
  ws.close();

  // Boomerang: forward + reversed copy = seamless loop matching the
  // ease-in-out alternate CSS animations.
  execFileSync("ffmpeg", ["-y", "-framerate", String(FPS),
    "-i", join(frameDir, "f%03d.png"),
    "-filter_complex",
    "[0]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,format=yuv420p[v]",
    "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "26",
    "-movflags", "+faststart", outPath], { stdio: "pipe" });
  const bytes = statSync(outPath).size;
  console.log(`OK ${WIDTH * SCALE}x${h * SCALE} ${frames * 2} frames, ${bytes} bytes -> ${outPath}`);
}

main().catch((e) => { console.error("FAIL", e.message); process.exitCode = 1; })
  .finally(() => { chrome.kill("SIGKILL"); rmSync(frameDir, { recursive: true, force: true }); });
