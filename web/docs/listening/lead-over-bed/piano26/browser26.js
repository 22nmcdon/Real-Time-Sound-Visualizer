// Round 26's browser side of test26.py: the worklet in headless Chromium (CHROME=/opt/pw-browsers/chromium).
//   node browser26.js URL parity SPEC.json OUTDIR   each sequence through the worklet in an OfflineAudioContext, written as .f32
//   node browser26.js URL cost SPEC.json            the worklet in a running AudioContext: its load and its late blocks, by voices
const { chromium } = require("playwright");
const fs = require("fs");
(async () => {
  const [url, mode, specPath, outDir] = process.argv.slice(2);
  const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
  const browser = await chromium.launch({ executablePath: process.env.CHROME || undefined, args: ["--autoplay-policy=no-user-gesture-required", "--enable-blink-features=AudioContextPlaybackStats"] });
  const page = await browser.newPage();
  const errors = []; page.on("pageerror", e => errors.push(String(e))); page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(url);
  if (mode === "page") {
    // Round 33: the page as the owner plays it - every message it posts to the engine recorded, the real keys and controls used.
    await page.evaluate(() => { window.__sent = []; const post = MessagePort.prototype.postMessage;
      MessagePort.prototype.postMessage = function (m, ...r) { try { if (m && m.type) window.__sent.push(JSON.parse(JSON.stringify(m))); } catch (e) {} return post.call(this, m, ...r); }; });
    await page.click("#start"); await page.waitForFunction(() => /Hz/.test(document.getElementById("status").textContent), null, { timeout: 60000 });
    const sent = async () => { const m = await page.evaluate(() => window.__sent.splice(0)); return m.filter(x => x.type !== "stats"); };
    const out = {}; await sent();
    for (let i = 0; i < 9; i++) await page.click("#octdn");
    await page.keyboard.down("n"); await page.waitForTimeout(150); await page.keyboard.up("n"); out.lowKey = await sent();
    for (let i = 0; i < 9; i++) await page.click("#octup");
    await page.keyboard.down("q"); await page.waitForTimeout(150); await page.keyboard.up("q"); out.highKey = await sent();
    for (const k of [21, 108]) { const el = await page.$(`[data-k="${k}"]`); if (!el) { out["screen" + k] = []; continue; } await el.scrollIntoViewIfNeeded(); const b = await el.boundingBox();
      await page.mouse.move(b.x + b.width / 2, b.y + b.height * 0.8); await page.mouse.down(); await page.waitForTimeout(150); await page.mouse.up(); out["screen" + k] = await sent(); }
    for (let i = 0; i < 9; i++) await page.click("#octdn"); for (let i = 0; i < 4; i++) await page.click("#octup");   // C4 again
    await page.keyboard.down("z"); await page.waitForTimeout(300); await sent();
    await page.click('label:has(#point-1)');   // the audience, by the real control
    await page.waitForTimeout(600); out.pointChange = await sent();
    out.liveSwitches = [];   // round 33: this round's switches, pressed with the key still held
    for (const id of ["halo37-2", "room37-1", "shift37-2", "unisons37-3"]) { /* round 37's cards, each alone */ if (await page.$("#" + id)) { await page.click(`label:has(#${id})`); await page.waitForTimeout(300); out.liveSwitches.push(await sent()); } }
    await page.keyboard.up("z"); out.after = await sent();
    // Round 36: Hold - a letter latched sounds past its key-up and stops when pressed again; one still latched stops when Hold is let go
    if (await page.$("#hold")) {   /* round 36 (a page before it has neither) */
      await page.click("#hold"); await sent();
      await page.keyboard.down("x"); await page.keyboard.up("x"); await page.waitForTimeout(200); out.holdOn = await sent();
      await page.keyboard.down("x"); await page.keyboard.up("x"); await page.waitForTimeout(200); out.holdAgain = await sent();
      await page.keyboard.down("c"); await page.keyboard.up("c"); await page.waitForTimeout(100); await sent();
      await page.click("#hold"); await page.waitForTimeout(200); out.holdOff = await sent();
      // Round 36: the chord figure as it starts (the middle chord, pedalled, at 110)
      await page.click("#chordplay"); await page.waitForTimeout(500); out.chord = await sent();
    }
    console.log(JSON.stringify(out));
  } else if (mode === "parity") {
    for (const job of spec.jobs) {
      const data = await page.evaluate(async ({ job, model }) => {
        const bytes = await (await fetch("piano.wasm")).arrayBuffer();
        const frames = Math.round(job.seconds * 44100), ctx = new OfflineAudioContext(2, frames, 44100);
        await ctx.audioWorklet.addModule("worklet.js");
        const node = new AudioWorkletNode(ctx, "study-piano", { numberOfInputs: 0, outputChannelCount: [2],
          processorOptions: { wasm: bytes, model: job.model || model, voices: 0, switches: job.switches || [], sequence: job.sequence, raw: !!job.raw } });
        let err = null; node.onprocessorerror = e => { err = String(e.message || e); };
        node.connect(ctx.destination);
        const buf = await ctx.startRendering(), L = buf.getChannelData(0), R = buf.getChannelData(1), out = new Float32Array(2 * frames);
        for (let i = 0; i < frames; i++) { out[2 * i] = L[i]; out[2 * i + 1] = R[i]; }
        if (err) throw new Error("processor: " + err);
        return Array.from(new Uint8Array(out.buffer));
      }, { job, model: spec.model });
      fs.writeFileSync(`${outDir}/${job.name}.f32`, Buffer.from(Uint8Array.from(data)));
      console.log("rendered", job.name);
    }
  } else {
    const res = await page.evaluate(async ({ spec }) => {
      const bytes = await (await fetch("piano.wasm")).arrayBuffer(), out = [];
      const sleep = ms => new Promise(r => setTimeout(r, ms));
      for (const run of spec.runs) {
        const ctx = new AudioContext({ sampleRate: 44100, latencyHint: run.latency || "interactive" });
        await ctx.audioWorklet.addModule("worklet.js");
        const node = new AudioWorkletNode(ctx, "study-piano", { numberOfInputs: 0, outputChannelCount: [2], processorOptions: { wasm: bytes, model: spec.model, voices: run.voices, switches: run.switches || [] } });
        node.connect(ctx.destination); await ctx.resume();
        const stats = []; node.port.onmessage = m => { if (m.data.type === "stats") stats.push(m.data); };
        const playout = () => { try { const p = ctx.playbackStats; return p ? { underrunEvents: p.underrunEvents, underrunDuration: p.underrunDuration, totalDuration: p.totalDuration } : null; } catch (e) { return null; } };
        const t0 = ctx.currentTime;
        await sleep(2500); node.port.postMessage({ type: "stats" });   // the engine's set-up block, left out of the reading
        const startStats = playout();
        node.port.postMessage({ type: "pedal", value: 1 });
        const keys = []; for (let i = 0; i < run.voices; i++) keys.push(48 + Math.round(i * 40 / Math.max(1, run.voices - 1)));
        const t1 = Date.now(); let n = 0;
        while (run.voices > 0 && Date.now() - t1 < run.seconds * 1000) {   // the keys struck again and again, the pedal down: every voice sounding
          for (const k of keys) node.port.postMessage({ type: "on", key: k, vel: 70 + (n++ % 40) });
          await sleep(120); for (const k of keys) node.port.postMessage({ type: "off", key: k }); await sleep(380);
        }
        if (run.voices === 0) await sleep(run.seconds * 1000);   // the idle engine
        if (run.stall) { for (let i = 0; i < 5; i++) { node.port.postMessage({ type: "spin", ms: 60 }); await sleep(400); } await sleep(2500); }   // the counter's null: five blocks made 60 ms late
        node.port.postMessage({ type: "stats" }); await sleep(300);
        const s = stats[stats.length - 1];
        out.push({ voices: run.voices, label: run.label, baseLatency: ctx.baseLatency, outputLatency: ctx.outputLatency, work: s.work, blocks: s.blocks, over: s.over, worst: s.worst, wall: ctx.currentTime - t0,
                   playoutStart: startStats, playoutEnd: playout(), sampleRate: ctx.sampleRate, clockRes: s.worst });
        await ctx.close();
      }
      return out;
    }, { spec });
    console.log(JSON.stringify(res));
  }
  if (errors.length) console.log("ERRORS " + JSON.stringify(errors));
  await browser.close();
})();
