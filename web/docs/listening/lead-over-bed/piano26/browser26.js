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
  if (mode === "parity") {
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
