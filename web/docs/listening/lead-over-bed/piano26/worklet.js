// Round 26: the study piano's AudioWorklet.
// (Its block timing uses performance.now where the worklet has it and Date.now - whole milliseconds - where it does not, so "late
// blocks" is only a rough count; test26.py reads Chrome's own underrun counter instead.) It runs piano.wasm (api.cpp over engine.cpp, round 25's renderer as a block engine) and
// takes the page's messages: notes, the pedals, the switches, a new engine (the listening point) and, for the tests, a scripted sequence.
//
// The module's bytes come in processorOptions (a worklet cannot fetch), and are compiled here. The engine is made in the constructor,
// which blocks the audio thread for its set-up (the board's modes, the room) - the first block or two after a new engine are late.
// Everything else is a block at a time: messages are applied at the start of the next block (offset 0), so a note starts within 128
// frames (2.9 ms at 44.1 kHz) of its key; a scripted sequence is exact to the sample.

class StudyEngine {
  constructor(bytes, model, sampleRate, voices) {
    const self = this; const u32 = (p, v) => new DataView(self.mem.buffer).setUint32(p, v, true);
    const wasi = {
      environ_get: () => 0, environ_sizes_get: (c, s) => { u32(c, 0); u32(s, 0); return 0; },
      clock_time_get: (id, prec, p) => { new DataView(self.mem.buffer).setBigUint64(p, 0n, true); return 0; },
      fd_close: () => 0, fd_fdstat_get: () => 8, fd_fdstat_set_flags: () => 8, fd_prestat_get: () => 8, fd_prestat_dir_name: () => 8,
      fd_read: () => 8, fd_seek: () => 8, path_open: () => 44,
      fd_write: (fd, iovs, n, written) => {   // the engine prints only if a table is missing: kept, for the page to show
        const dv = new DataView(self.mem.buffer); let total = 0, txt = "";
        for (let i = 0; i < n; i++) { const p = dv.getUint32(iovs + 8 * i, true), l = dv.getUint32(iovs + 8 * i + 4, true); txt += String.fromCharCode(...new Uint8Array(self.mem.buffer, p, l)); total += l; }
        self.log += txt; u32(written, total); return 0;
      },
      proc_exit: (c) => { throw new Error("the engine exited " + c); },
    };
    this.log = "";
    const module = bytes instanceof WebAssembly.Module ? bytes : new WebAssembly.Module(bytes);
    this.inst = new WebAssembly.Instance(module, { wasi_snapshot_preview1: wasi });
    this.ex = this.inst.exports; this.mem = this.ex.memory; this.ex._initialize();
    this.fs = sampleRate; this.reset(model, voices);
  }
  reset(model, voices) {
    // (no TextEncoder in a worklet's scope; the model is ASCII)
    const p = this.ex.scratch(), u8 = new Uint8Array(this.mem.buffer, p, model.length + 1);
    for (let i = 0; i < model.length; i++) u8[i] = model.charCodeAt(i) & 0x7f; u8[model.length] = 0;
    this.ok = this.ex.init(this.fs, voices || 0) === 1;
  }
  // The block's view is kept and remade only when the memory grows or the block's length changes: a new view each block was garbage
  // every 2.9 ms, and the collector's pauses were among the late blocks.
  process(frames) {
    const p = this.ex.process(frames); if (!p) return null;
    if (!this.view || this.view.buffer !== this.mem.buffer || this.viewAt !== p || this.view.length !== 2 * frames) { this.view = new Float32Array(this.mem.buffer, p, 2 * frames); this.viewAt = p; }
    return this.view;
  }
}

// Round 33: headroom. The engine has no output stage of its own, and a forte chord peaks over full scale (ten notes at v127 with the
// pedal, +10 dBFS at the player and up to +18 at the audience, natively), so the page clipped hard. Everything the page plays passes a
// fixed gain of a half (-6 dB, a power of two so it is exact and parity can still be to the bit) and then a peak limiter whose ceiling
// is -1 dBFS. The limiter looks 64 samples ahead: the gain each sample needs (the ceiling over the louder channel's level, or one) goes
// through a running minimum over 64 samples, is let back up over about 150 ms, and is smoothed by a 64-sample mean; the sound is delayed
// 63 samples to meet it. Every sample inside a peak's window gets at most the gain that peak needs, so the mean does too and the
// ceiling holds at every peak, with no step in the gain. Where nothing needs it the gain is one exactly (a mean of ones), so the page
// plays the engine's output times a half to the bit, 63 samples (1.4 ms at 44.1 kHz) late. It acts only on loud chords: a four-note
// chord at v100 at the player peaks near -6 dBFS after the half. A limiter was chosen over a larger fixed cut, which would have left a
// single mf note near -35 dBFS.
class Headroom {
  constructor(sampleRate, gain = 0.5, ceiling = 0.8913, look = 64, release = 0.15) {
    this.gain = gain; this.ceil = ceiling; this.W = look; this.up = 1 - Math.exp(-1 / (release * sampleRate));
    this.dL = new Float64Array(look); this.dR = new Float64Array(look); this.req = new Float64Array(look); this.r = new Float64Array(look);
    this.i = 0; this.held = 1; this.sum = look; this.r.fill(1); this.req.fill(1); this.least = 1;
  }
  // y: interleaved stereo, n frames; L and R the outputs
  run(y, n, L, R) {
    const W = this.W, g = this.gain, c = this.ceil;
    let s = 0; for (let j = 0; j < W; j++) s += this.r[j]; this.sum = s;   // summed afresh each block, so no drift keeps the gain off one
    for (let k = 0; k < n; k++) {
      const l = y[2 * k] * g, r = y[2 * k + 1] * g, a = Math.max(Math.abs(l), Math.abs(r)), need = a > c ? c / a : 1;
      const i = this.i;
      this.dL[i] = l; this.dR[i] = r; this.req[i] = need;
      let m = 1; for (let j = 0; j < W; j++) if (this.req[j] < m) m = this.req[j];   // the least gain over the window
      const h = m < this.held ? m : this.held + (m - this.held) * this.up; this.held = h > 1 - 1e-9 ? 1 : h;
      this.sum += this.held - this.r[i]; this.r[i] = this.held;
      const gain = this.sum === W ? 1 : this.sum / W; if (gain < this.least) this.least = gain;
      this.i = (i + 1) % W;
      // the oldest sample in the delay line is the one W - 1 samples before the newest (i + 1 is overwritten next)
      const o = this.i; L[k] = this.dL[o] * gain; R[k] = this.dR[o] * gain;
    }
  }
}

if (typeof registerProcessor === "function") {
  class StudyPiano extends AudioWorkletProcessor {
    constructor(options) {
      super();
      const o = options.processorOptions;
      this.voices = o.voices; this.model = o.model; this.queue = []; this.work = 0; this.blocks = 0; this.over = 0; this.worst = 0;
      this.clock = typeof performance !== "undefined" && performance.now ? () => performance.now() : () => Date.now();
      this.engine = new StudyEngine(o.wasm, o.model, sampleRate, o.voices);
      this.headroom = o.raw ? null : new Headroom(sampleRate);
      for (const [id, v] of o.switches || []) this.engine.ex.setSwitch(id, v);
      this.timed = []; this.frame = 0;   // round 33: scripted switches ("switch", time, id, value), each applied at the first block starting at or after its time
      for (const e of o.sequence || []) {   // a scripted sequence, in seconds, as the offline renderer reads one (the parity test)
        if (e[0] === "note") this.engine.ex.addNote(e[1], e[2], e[3], e[4]); else if (e[0] === "switch") this.timed.push(e); else this.engine.ex.addPedal(e[1], e[2], e[3]);
      }
      this.port.onmessage = (m) => this.queue.push(m.data);
      this.port.postMessage({ type: "ready", ok: this.engine.ok, log: this.engine.log });
    }
    apply(m) {
      const x = this.engine.ex;
      if (m.type === "on") x.noteOn(m.key, m.vel, 0);
      else if (m.type === "off") x.noteOff(m.key, 0);
      else if (m.type === "pedal") x.pedal(m.value, 0);
      else if (m.type === "soft") x.unaCorda(m.on ? 1 : 0, 0);
      else if (m.type === "switch") x.setSwitch(m.id, m.value);
      else if (m.type === "engine") {   // the listening point: a new engine, its notes gone; the switches sent again
        if (m.voices) this.voices = m.voices;
        this.model = m.model; this.engine.reset(m.model, this.voices);
        for (const [id, v] of m.switches || []) x.setSwitch(id, v);
        this.port.postMessage({ type: "ready", ok: this.engine.ok, log: this.engine.log });
      } else if (m.type === "spin") { const t = this.clock(); while (this.clock() - t < m.ms) {} }   // the tests' null: a block made late on purpose
      else if (m.type === "stats") { this.port.postMessage({ type: "stats", work: this.work, blocks: this.blocks, over: this.over, worst: this.worst }); this.work = 0; this.blocks = 0; this.over = 0; this.worst = 0; }
    }
    process(inputs, outputs) {
      // At most four voices start in a block (each costs its set-up, about 0.1 ms natively and more here): a chord of sixteen from a
      // MIDI keyboard is spread over four blocks, 8.7 ms, rather than making one block late. Everything else is applied at once.
      let starts = 0;
      while (this.queue.length) { const m = this.queue[0]; if (m.type === "on" && starts >= 4) break; if (m.type === "on") starts++; this.apply(this.queue.shift()); }
      const out = outputs[0], n = out[0].length, t0 = this.clock();
      for (const e of this.timed) if (e[1] <= this.frame / sampleRate && e[1] > (this.frame - n) / sampleRate) this.engine.ex.setSwitch(e[2], e[3]);
      this.frame += n;
      const y = this.engine.process(n);
      if (y) { const L = out[0], R = out[1] || out[0]; if (this.headroom) this.headroom.run(y, n, L, R); else for (let i = 0; i < n; i++) { L[i] = y[2 * i]; R[i] = y[2 * i + 1]; } }
      const dt = this.clock() - t0; this.work += dt; this.blocks++; if (dt > 1000 * n / sampleRate) this.over++; if (dt > this.worst) this.worst = dt;
      return true;
    }
  }
  registerProcessor("study-piano", StudyPiano);
}
if (typeof module !== "undefined") module.exports = { StudyEngine, Headroom };
