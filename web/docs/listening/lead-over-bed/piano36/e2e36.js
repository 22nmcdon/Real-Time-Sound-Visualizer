// Round 36: the page as the owner plays it, recorded - a card pressed through its own label, Hear set through its own control, a key
// played through the page's own keys, and the worklet's output taken at the node the page connects to the speakers.
//   node e2e36.js URL SPEC.json OUTDIR      SPEC: [{name, clicks:[label ids], key:"q", holdMs, recordMs}]
const { chromium } = require("playwright"); const fs = require("fs");
(async () => {
  const [url, specPath, outDir] = process.argv.slice(2); const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
  const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--autoplay-policy=no-user-gesture-required"] });
  const page = await browser.newPage();
  await page.addInitScript(() => {
    // tap the worklet's output where the page connects it to the speakers: a ScriptProcessor beside the destination, recording on demand
    window.__rec = null; const conn = AudioNode.prototype.connect;
    AudioNode.prototype.connect = function (dst, ...r) {
      const out = conn.call(this, dst, ...r);
      if (typeof AudioWorkletNode !== "undefined" && this instanceof AudioWorkletNode && dst instanceof AudioDestinationNode && !this.__tapped) {
        this.__tapped = true; const sp = this.context.createScriptProcessor(4096, 2, 2);
        sp.onaudioprocess = e => { if (window.__rec) { window.__rec.l.push(...e.inputBuffer.getChannelData(0)); window.__rec.r.push(...e.inputBuffer.getChannelData(1)); } };
        conn.call(this, sp); conn.call(sp, this.context.destination); window.__sr = this.context.sampleRate;
      }
      return out;
    };
  });
  await page.goto(url); await page.click("#start");
  await page.waitForFunction(() => /Hz/.test(document.getElementById("status").textContent), null, { timeout: 60000 });
  await page.waitForTimeout(1500);
  for (const s of spec) {
    for (const id of s.clicks) await page.click(`label:has(#${id})`);
    await page.waitForTimeout(400);
    await page.evaluate(() => { window.__rec = { l: [], r: [] }; });
    await page.keyboard.down(s.key); await page.waitForTimeout(s.holdMs); await page.keyboard.up(s.key);
    await page.waitForTimeout(s.recordMs - s.holdMs);
    const rec = await page.evaluate(() => { const r = window.__rec; window.__rec = null; return { l: r.l, r: r.r, sr: window.__sr }; });
    const f = new Float32Array(rec.l.length * 2); for (let i = 0; i < rec.l.length; i++) { f[2 * i] = rec.l[i]; f[2 * i + 1] = rec.r[i]; }
    fs.writeFileSync(`${outDir}/${s.name}.f32`, Buffer.from(f.buffer)); fs.writeFileSync(`${outDir}/${s.name}.sr`, String(rec.sr));
    await page.waitForTimeout(1500);
  }
  await browser.close();
})();
