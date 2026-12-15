"""The speakers' tap against a loaded machine (10 Dec, the review's B0).

audiotap.py says why the suites that judge what the running page sounds like
moved from a ScriptProcessor to an AudioWorklet: the ScriptProcessor's blocks
are handed to the main thread, and when the main thread is late Chromium drops
them, and a dropped block in a steady tone looks exactly like a click. This
holds the new tap to that, on a signal with nothing in it to find: a sine at
a quarter of full scale, whose largest step from one sample to the next is
2 pi f A / rate. Any step larger than that is the recording's, not the
sound's.

- Under load - four processes spinning on the machine's cores, as `stress -c
  4` does, and the page's main thread held busy 150 ms in every 160 - the
  worklet tap records the sine with no step past its bound and no gap in its
  frames.
- The null: the old ScriptProcessor tap, recording the same sine in the same
  page at the same time, shows a step past the bound - the click it invents.
  If it ever stops doing so on this machine, the null says so rather than
  the check passing on a load too light to show anything.
- Unloaded, the worklet tap is as clean, and its worst step is within five
  per cent of the bound: the bound is the sine's, not loose. The old tap is
  not clean even unloaded on the container - it showed a step of 0.39 on a
  sine whose largest is 0.016 when this was written - so that is printed,
  not checked: nothing that is not loaded can be promised of it.

Serial: it makes the load it measures under, and would put it on its
neighbours.
"""
import math, multiprocessing, os, sys, tempfile, time
from playwright.sync_api import sync_playwright
import audiotap

CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1194/chrome-linux/chrome")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)
def null(name, ok, detail=""): check("null: " + name, ok, detail)

F, A = 441.0, 0.25

# The old tap, as mutetest had it until 10 Dec: a ScriptProcessor of 4096 on
# the node that reaches the speakers, its blocks pushed on the main thread.
OLD = """
window.__old = []; window.__oldOn = false;
window.__oldTap = (node) => {
  const ctx = node.context, sp = ctx.createScriptProcessor(4096, 2, 2);
  sp.onaudioprocess = (e) => { if (window.__oldOn) window.__old.push(Array.from(e.inputBuffer.getChannelData(0))); };
  node.connect(sp); sp.connect(ctx.destination);
};
"""

PLAY = """async ([f, a]) => {
  const ctx = new AudioContext();
  const osc = ctx.createOscillator(), g = ctx.createGain();
  osc.frequency.value = f; g.gain.value = a;
  osc.connect(g); g.connect(ctx.destination);
  window.__oldTap(g);
  osc.start();
  await ctx.resume();
  await window.__tap.ready();
  window.__ctx = ctx;
  return ctx.sampleRate;
}"""

def spin(stop):
    while not stop.is_set(): pass

def worst_step(xs):
    # NaN-honest by construction: a NaN step is reported as infinite.
    w = 0.0
    for a, b in zip(xs, xs[1:]):
        d = abs(b - a)
        if d != d: return float("inf")
        if d > w: w = d
    return w

def record(p, seconds, busy):
    p.evaluate("() => { window.__old = []; window.__oldOn = true; }")
    p.evaluate("() => window.__tap.start()")
    if busy:
        p.evaluate("""() => { window.__busy = setInterval(() => { const t = performance.now(); while (performance.now() - t < 150); }, 160); }""")
    p.wait_for_timeout(int(seconds * 1000))
    if busy: p.evaluate("() => clearInterval(window.__busy)")
    p.evaluate("() => { window.__oldOn = false; }")
    new = p.evaluate("() => window.__tap.stop()")
    old = [v for blk in p.evaluate("() => window.__old") for v in blk]
    return new, old

with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    page_path = os.path.join(tmp, "blank.html")
    with open(page_path, "w") as f: f.write("<!doctype html><title>tap</title>")
    b = pw.chromium.launch(executable_path=CHROME, args=["--autoplay-policy=no-user-gesture-required"])
    p = b.new_page()
    p.add_init_script(audiotap.INIT)
    p.add_init_script(OLD)
    p.goto("file://" + page_path)
    rate = p.evaluate(PLAY, [F, A])
    bound = 2 * math.pi * F * A / rate * 1.02
    p.wait_for_timeout(500)

    print("\n--- unloaded: the sine as it is ---")
    new, old = record(p, 2.0, busy=False)
    check("the worklet tap records the sine with no step past its own, and no gap",
          new["gaps"] == 0 and len(new["L"]) > rate and worst_step(new["L"]) <= bound,
          "%d samples, %d gaps, worst step %.4f against %.4f" % (len(new["L"]), new["gaps"], worst_step(new["L"]), bound))
    check("and the bound is the sine's, not loose: its worst step is within five per cent of it",
          worst_step(new["L"]) > bound / 1.02 * 0.95, "%.5f against %.5f" % (worst_step(new["L"]), bound / 1.02))
    print("    (the old tap, unloaded, beside it: worst step %.4f in %d samples - on this container it drops"
          " blocks with nothing in its way, 10 Dec)" % (worst_step(old), len(old)))

    print("\n--- loaded: four cores spun and the main thread held ---")
    stop = multiprocessing.Event()
    spinners = [multiprocessing.Process(target=spin, args=(stop,), daemon=True) for _ in range(4)]
    for s in spinners: s.start()
    try:
        new, old = record(p, 6.0, busy=True)
    finally:
        stop.set()
        for s in spinners: s.join(5)
    check("under load the worklet tap still records the sine whole: no step past its own, no gap in its frames",
          new["gaps"] == 0 and len(new["L"]) > 4 * rate and worst_step(new["L"]) <= bound,
          "%d samples, %d gaps, worst step %.4f against %.4f" % (len(new["L"]), new["gaps"], worst_step(new["L"]), bound))
    null("the old ScriptProcessor tap, beside it under the same load, records a step the sine does not have",
         worst_step(old) > bound, "%d samples (%.1f s), worst step %.4f against %.4f" % (len(old), len(old) / rate, worst_step(old), bound))
    b.close()

print()
if fails: print("FAILED: " + ", ".join(fails)); sys.exit(1)
print("the tap holds")
