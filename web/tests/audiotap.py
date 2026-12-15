"""What reaches the speakers, recorded on the audio thread.

The suites that listened to the running page did it with a ScriptProcessor:
its onaudioprocess runs on the page's main thread, and when that thread is
late - a loaded machine, a long layout, the page's own frame - Chromium drops
the block rather than queue it. A dropped block of a steady tone is a jump in
the recording exactly like a click, and a dropped block of a short note can be
the note (the review of 10 Dec). This records in an AudioWorklet instead: the
processor runs on the audio thread, copies every 128-frame quantum it is given
and posts it, with its frame number, to the page; a MessagePort queues rather
than drops, so a busy main thread only delays the blocks. And because each
block carries its frame, a gap is counted, not guessed: `gaps` is the number
of quanta missing between the first and the last, and a suite that judges
continuity checks it is nought.

Use: add INIT as an init script (before the page's own script, so the hook on
connect() sees the page's first connection to the speakers), then

    page.evaluate("() => window.__tap.ready()")    # the worklet loaded
    page.evaluate("() => window.__tap.start()")
    ... play ...
    rec = page.evaluate("() => window.__tap.stop()")   # {L, R, gaps, frames, first}

Every node the page connects to a context's destination is also connected to
one bus per context, and the bus to the recorder: what is recorded is the sum
the speakers are given, as the speakers sum it. TAP_NODE taps one node of the
page's chain instead (widthtest's clamp), with the same start and stop; with
NODE_INIT in place of INIT, only such nodes are recorded.

The limitations, said where a reader will hit them: the recorder lives in the
context the page made, so a page that closes and makes a new context is
recorded from its new context's first connection on; and two contexts heard at
once are not summed (their frames do not line up) - the loudest is returned.
"""

import json

PROCESSOR = r"""
class TestTap extends AudioWorkletProcessor {
  constructor() {
    super();
    this.on = false;
    this.port.onmessage = (e) => {
      if (e.data === 'on') this.on = true;
      else if (e.data === 'off') { this.on = false; this.port.postMessage({ end: true }); }
    };
  }
  process(inputs) {
    if (this.on) {
      const ch = inputs[0] || [];
      const n = ch[0] ? ch[0].length : 128;
      const L = ch[0] ? ch[0].slice() : new Float32Array(n);
      const R = ch[1] ? ch[1].slice() : L.slice();
      this.port.postMessage({ frame: currentFrame, L, R }, [L.buffer, R.buffer]);
    }
    return true;
  }
}
registerProcessor('test-tap', TestTap);
"""

_INIT = r"""
(() => {
  const SRC = %s, HOOK = %s;
  // A data URL, not a Blob: opened from file:// the page's origin is opaque
  // and addModule refuses blob:null/... (scope.html's loadGeneratorModule).
  const url = 'data:application/javascript,' + encodeURIComponent(SRC);
  const taps = new Map();  // context -> { bus, node, loaded, blocks, ended }
  const real = AudioNode.prototype.connect;
  function tapOf(ctx) {
    let t = taps.get(ctx);
    if (t) return t;
    t = { bus: null, node: null, blocks: [], ended: null };
    t.bus = ctx.createGain();
    t.loaded = ctx.audioWorklet.addModule(url).then(() => {
      // No outputs: a node with none is rendered for itself, pulled or not.
      t.node = new AudioWorkletNode(ctx, 'test-tap', { numberOfInputs: 1, numberOfOutputs: 0, channelCount: 2, channelCountMode: 'explicit' });
      t.node.port.onmessage = (e) => {
        if (e.data.end) { if (t.ended) t.ended(); return; }
        t.blocks.push(e.data);
      };
      real.call(t.bus, t.node);
    });
    taps.set(ctx, t);
    return t;
  }
  AudioNode.prototype.connect = function (dest, ...rest) {
    if (HOOK && dest && dest.context && dest === dest.context.destination && !this.__testTapped) {
      this.__testTapped = true;
      real.call(this, tapOf(dest.context).bus);
    }
    return real.call(this, dest, ...rest);
  };
  window.__tap = {
    // Tap one node of the page's chain rather than the speakers' sum.
    node(n) { const t = tapOf(n.context); real.call(n, t.bus); return t.loaded; },
    ready() { return Promise.all([...taps.values()].map((t) => t.loaded)).then(() => taps.size); },
    async start() {
      await this.ready();
      for (const t of taps.values()) { t.blocks = []; t.node.port.postMessage('on'); }
      return taps.size;
    },
    async stop() {
      const all = [...taps.values()];
      await Promise.all(all.map((t) => new Promise((done) => { t.ended = done; t.node.port.postMessage('off'); })));
      // Each source in the page opens its own context, and two contexts'
      // frames do not line up, so they are not summed: the loudest is
      // returned, which for a check of silence is the strict choice, and
      // `contexts` says how many were heard.
      const energy = (t) => { let e = 0; for (const b of t.blocks) for (const v of b.L) e += v * v; return e; };
      const live = all.filter((t) => t.blocks.length).sort((x, y) => energy(y) - energy(x));
      const blocks = live.length ? live[0].blocks : [];
      let gaps = 0;
      for (let k = 1; k < blocks.length; k++) {
        const step = blocks[k].frame - blocks[k - 1].frame;
        if (step !== blocks[k - 1].L.length) gaps += Math.max(1, Math.round(step / blocks[k - 1].L.length) - 1);
      }
      const L = [], R = [];
      for (const b of blocks) { for (const v of b.L) L.push(v); for (const v of b.R) R.push(v); }
      return { L, R, gaps, blocks: blocks.length, first: blocks.length ? blocks[0].frame : null, contexts: live.length };
    },
  };
})();
"""
INIT = _INIT % (json.dumps(PROCESSOR), "true")
# No hook on the speakers: only the nodes given to __tap.node() are recorded,
# so a node that also reaches the speakers is not counted twice (widthtest).
NODE_INIT = _INIT % (json.dumps(PROCESSOR), "false")
