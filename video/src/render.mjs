// node video/src/render.mjs OUT.mp4 MUSIC.wav   or   node video/src/render.mjs --stills DIR 1 5.5 14
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import "./timeline.js";
const FPS = 30, PAGES = 3, args = process.argv.slice(2), stills = args[0] === "--stills";
const profile = mkdtempSync(join(tmpdir(), "ek-chrome-"));
const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run", "--allow-file-access-from-files", "--hide-scrollbars", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const browserUrl = await new Promise((ok, no) => { let s = ""; chrome.stderr.on("data", d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) ok(m[0]); }); chrome.on("exit", () => no(Error(s))); });
const ws = new WebSocket(browserUrl); await new Promise(r => ws.onopen = r);
let id = 0; const wait = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (wait.has(m.id)) { const [ok, no] = wait.get(m.id); wait.delete(m.id); m.error ? no(Error(m.error.message)) : ok(m.result); } };
const call = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, [ok, no]); ws.send(JSON.stringify({ id, method, params, sessionId })); });
async function page() {
  const { targetId } = await call("Target.createTarget", { url: new URL("film.html", import.meta.url).href, newWindow: true });
  const { sessionId } = await call("Target.attachToTarget", { targetId, flatten: true });
  await call("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, sessionId);
  const run = async expression => { const r = await call("Runtime.evaluate", { expression, awaitPromise: true }, sessionId); if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description); };
  await run(`new Promise(r => document.readyState === "complete" ? r() : addEventListener("load", r)).then(() => Promise.all(['400 40px "Source Sans 3"', '600 40px "Source Sans 3"', '400 40px "Source Code Pro"'].map(f => document.fonts.load(f))))`);
  return async t => { await run(`seek(${t})`); return Buffer.from((await call("Page.captureScreenshot", { format: "jpeg", quality: 95 }, sessionId)).data, "base64"); };
}
try {
  if (stills) { const shot = await page(); for (const t of args.slice(2)) writeFileSync(join(args[1], `f${String(t).padStart(5, "0")}.jpg`), await shot(+t)); }
  else {
    const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-", "-i", args[1], "-af", "alimiter=limit=0.6:level=false,loudnorm=I=-16:TP=-3:LRA=9", "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", String(TL.end), args[0]], { stdio: ["pipe", "inherit", "inherit"] });
    const shots = await Promise.all(Array.from({ length: PAGES }, page)), total = TL.end * FPS;
    for (let i = 0; i < total; i += PAGES) for (const b of await Promise.all(shots.map((s, k) => i + k < total ? s((i + k) / FPS) : null))) if (b && !ff.stdin.write(b)) await new Promise(r => ff.stdin.once("drain", r));
    ff.stdin.end(); await new Promise((ok, no) => ff.on("close", c => c ? no(Error(`ffmpeg ${c}`)) : ok()));
  }
} finally { const gone = new Promise(r => chrome.once("exit", r)); chrome.kill(); await gone; rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); }
