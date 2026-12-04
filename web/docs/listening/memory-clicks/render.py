"""Crossed hands, before and after Memory left the Plane (2 Dec), for the owner's ear.

The owner took the Picture's Memory push on the Plane's old Twist out
(core/include/scope/matrix.h, kStageBundles). After it, core/tests/pieces/
clicks.py counts clicks on Crossed hands with chords where it counted one
before. What they are, measured (see README.md beside this file): the bright
start of a high note, Scan's wave read off the screen at the strike through
Glow's fold, on the notes' own harmonics and rising over about 20 ms, which the
measure counts when it stands eight times over the 80 ms around it. The old
core makes the same starts, some as loud; its loop, which the twist steered,
happened to put fewer of them above that line.

This renders Crossed hands as shipped through the instrument (render_cpp),
the instrument running 2 s before the first note, playing clicks.py's four
passages with chords at legato 1.3 (a line, one key again, wide leaps,
chords; sixteenths at 180 bpm), one after another, on two cores:

  A  the core at testing 8ad59f5, Memory still on the twist;
  B  the core in this checkout.

Then the same two cores on clicks.py's own renders, as the check makes them:
its twelve passages with chords (legato 0.5, 1.0 and 1.3), each from a fresh
instrument with the first note at 0.2 s, joined end to end with a gap. On
these the check counts its clicks (one on A, ten on B); with the instrument
running 2 s first, A and B both count none, which is itself the finding -
where they land depends on where the Picture's loop happens to be. And each
take high-passed at 12 kHz and raised, by one gain across a pair, so the
bursts can be heard alone. clicks.py's own clicks() is counted on the very renders heard,
each click given to the onset before it. Writes results.json, audio/*.mp3
(64 kbps, ffmpeg) and index.html beside this file.

    python3 web/docs/listening/memory-clicks/render.py
"""
import html, json, os, subprocess, sys, tarfile, io, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "core", "tests"))
from pieces import clicks as C  # noqa: E402
from pieces.headroom import bank  # noqa: E402

RATE, OLD = 48000, "8ad59f5"
BUILD = os.path.join(ROOT, "core", "build", "memory-clicks")
PASSAGES = [("line", "A line"), ("same", "One key again"), ("leaps", "Wide leaps"), ("chords", "Chords")]
BPM, LEGATO, FIRST, GAP = 180, 1.3, 2.0, 1.0


def render_exe(tag, include):
    exe = os.path.join(BUILD, "render-" + tag)
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", include, os.path.join(ROOT, "core", "tests", "tools", "render_cpp.cpp"),
                    "-o", exe], check=True)
    return exe


def old_include():
    """The core as it was before the push went, from git, so the page can be made again from any checkout."""
    root = os.path.join(BUILD, "old")
    blob = subprocess.run(["git", "-C", ROOT, "archive", OLD, "core/include"], check=True, capture_output=True).stdout
    tarfile.open(fileobj=io.BytesIO(blob)).extractall(root, filter="data")
    return os.path.join(root, "core", "include")


def events():
    """The four passages one after another, the first note FIRST seconds in; each passage's span."""
    ev, spans, t = [], [], FIRST
    for content, label in PASSAGES:
        e, end = C.passage(BPM, LEGATO, content, start=t)
        ev += e
        spans.append((label, t, end - 0.6))
        t = end - 0.6 + GAP
    ev.sort(key=lambda e: (e[0], e[1][0] == 0x90))
    return ev, spans, t + 0.6


CHECK = C.grid([180], [0.5, 1.0, 1.3], ["line", "same", "leaps", "chords"])
NAMES = dict(PASSAGES)


def check_takes(exe, setup, version):
    """clicks.py's twelve renders as it makes them, each fresh, joined with a gap: the take, its passages, onsets and clicks."""
    parts, spans, onsets, found, at = [], [], [], [], 0.0
    for bpm, legato, content in CHECK:
        ev, end = C.passage(bpm, legato, content)
        x = C.render(exe, setup, version, ev, end, RATE)
        for ch, t, e in C.clicks(x, RATE): found.append((ch, at + t, e))
        onsets += [round(at + t, 6) for t in sorted(set(t for t, m in ev if m[0] == 0x90))]
        spans.append(("%s, legato %.1f" % (NAMES[content], legato), at + 0.2, at + end - 0.6))
        parts += [x, np.zeros((int(0.5 * RATE), 2), np.float32)]
        at += end + 0.5
    return np.concatenate(parts), spans, sorted(onsets), found, at


def counted(found, onsets):
    per = {}
    for ch, t, e in found:
        o = max([o for o in onsets if o <= t + 1e-9], default=None)
        if o is not None: per.setdefault(o, []).append({"channel": ch, "at": round(t, 4), "rms": round(e, 5)})
    return {"clicks": len(found), "loudest": round(max([c[2] for c in found], default=0), 5),
            "byOnset": {"%.4f" % k: v for k, v in sorted(per.items())}}


def highpass(x, cut=12000):
    spec = np.fft.rfft(x, axis=0)
    spec[np.fft.rfftfreq(len(x), 1 / RATE) < cut] = 0
    return np.fft.irfft(spec, len(x), axis=0)


def mp3(x, gain, name):
    wav = os.path.join(BUILD, name + ".wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(x * gain, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "64k",
                    os.path.join(HERE, "audio", name + ".mp3")], check=True)


def main():
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs(os.path.join(HERE, "audio"), exist_ok=True)
    sounds, version = bank()
    setup = dict(sounds)["Crossed hands"]
    ev, spans, end = events()
    onsets = sorted(set(round(t, 6) for t, m in ev if m[0] == 0x90))
    cores = {"A": ("Before: Memory on the twist", render_exe("old", old_include())),
             "B": ("After: Memory leaves the Plane alone", render_exe("new", os.path.join(ROOT, "core", "include")))}
    sets = {"run": {"passages": [{"label": l, "from": round(a, 4), "to": round(b, 4)} for l, a, b in spans],
                    "onsets": onsets, "end": end, "takes": {}}}
    takes = {"run": {}, "check": {}}
    for key, (label, exe) in cores.items():
        x = C.render(exe, setup, version, ev, end, RATE)
        takes["run"][key] = x
        sets["run"]["takes"][key] = dict(counted(C.clicks(x, RATE), onsets), label=label)
        y, cspans, consets, cfound, cend = check_takes(exe, setup, version)
        takes["check"][key] = y
        sets.setdefault("check", {"passages": [{"label": l, "from": round(a, 4), "to": round(b, 4)} for l, a, b in cspans],
                                  "onsets": consets, "end": cend, "takes": {}})
        sets["check"]["takes"][key] = dict(counted(cfound, consets), label=label)
        for s in ("run", "check"):
            t = sets[s]["takes"][key]
            print("%-5s %s %-40s %d clicks, the loudest %.4f" % (s, key, label, t["clicks"], t["loudest"]))
    results = {"bpm": BPM, "legato": LEGATO, "first": FIRST, "sets": sets}
    for s, pair in takes.items():
        gain = 0.9 / max(float(np.abs(t).max()) for t in pair.values())
        high = {k: highpass(v.astype(float)) for k, v in pair.items()}
        hgain = 0.9 / max(float(np.abs(t).max()) for t in high.values())
        sets[s]["gain"], sets[s]["highGain"] = round(gain, 4), round(hgain, 2)
        for k in pair:
            mp3(pair[k], gain, "%s-%s" % (s, k.lower()))
            mp3(high[k], hgain, "%s-%s-above-12k" % (s, k.lower()))
    with open(os.path.join(HERE, "results.json"), "w") as f: json.dump(results, f, indent=1)
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f: f.write(page(results))
    print("wrote results.json, index.html and eight MP3s in", HERE)


def timeline(results, take, end):
    """One take's passages, its onsets as ticks, and a mark with the count where clicks() counted any."""
    w, h, left, right = 900, 74, 10, 10
    t0 = results["passages"][0]["from"] - 0.2
    x = lambda t: left + (t - t0) / (end - t0) * (w - left - right)
    out = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s: onsets and clicks">' % (w, h, html.escape(take["label"]))]
    for p in results["passages"]:
        out.append('<rect x="%.1f" y="14" width="%.1f" height="30" class="span"/>' % (x(p["from"]), x(p["to"]) - x(p["from"])))
        if len(results["passages"]) <= 4: out.append('<text x="%.1f" y="10" class="lab">%s</text>' % (x(p["from"]), html.escape(p["label"])))
    for o in results["onsets"]:
        out.append('<line x1="%.1f" x2="%.1f" y1="18" y2="40" class="tick"/>' % (x(o), x(o)))
    for at, found in take["byOnset"].items():
        cx = x(float(at))
        out.append('<circle cx="%.1f" cy="56" r="7" class="hit"/><text x="%.1f" y="60" class="num">%d</text>' % (cx, cx, len(found)))
    out.append("</svg>")
    return "".join(out)


def rows(results, s):
    return "".join('<tr><th>%s</th><td><audio controls preload="none" src="audio/%s-%s.mp3"></audio></td>'
                   '<td><audio controls preload="none" src="audio/%s-%s-above-12k.mp3"></audio></td>'
                   '<td class="num">%d</td><td class="num">%.4f</td></tr>'
                   % ("<b>%s</b> %s" % (k, html.escape(t["label"])), s, k.lower(), s, k.lower(), t["clicks"], t["loudest"])
                   for k, t in results["sets"][s]["takes"].items())


def lines(results, s):
    st = results["sets"][s]
    return "".join("<p><b>%s</b>: %s</p>%s" % (k, html.escape(t["label"]), timeline(st, t, st["end"])) for k, t in st["takes"].items())


def page(results):
    head = """<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Crossed hands' bright starts</title>
<!-- Made by render.py beside this file (2 Dec): Crossed hands on the core before and after the Picture's Memory
     left the Plane, and the same high-passed. Nothing here is in the bank: the owner judges by ear. -->
<style>
  :root { --cream: #faf6f0; --paper: #fffcf7; --charcoal: #241f1d; --text: #3a332f; --text-soft: #6b615a;
          --line: #e4d9cc; --gold: #b08d57; --rust: #a4553f; }
  body { background: var(--cream); color: var(--text); font: 16px/1.5 system-ui, sans-serif; margin: 0; padding: 24px 16px; }
  main { max-width: 980px; margin: 0 auto; }
  h1 { color: var(--charcoal); font-size: 1.6rem; margin: 0 0 4px; }
  h2 { color: var(--charcoal); font-size: 1.15rem; margin: 28px 0 8px; }
  p { margin: 8px 0; }
  .soft { color: var(--text-soft); }
  table { border-collapse: collapse; width: 100%; background: var(--paper); border: 1px solid var(--line); }
  th, td { padding: 8px 10px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: middle; }
  th { font-weight: 600; color: var(--charcoal); font-size: 0.9rem; }
  audio { width: 100%; min-width: 150px; height: 32px; }
  .scroll { overflow-x: auto; }
  td.num { font-variant-numeric: tabular-nums; }
  svg { width: 100%; height: auto; display: block; background: var(--paper); border: 1px solid var(--line); margin: 4px 0 14px; }
  svg .span { fill: var(--cream); stroke: var(--line); }
  svg .lab { font-size: 11px; fill: var(--text-soft); }
  svg .tick { stroke: var(--text-soft); stroke-width: 1; }
  svg .hit { fill: var(--rust); }
  svg .num { font-size: 10px; fill: var(--paper); text-anchor: middle; font-weight: 600; }
</style>
</head>
"""
    table = lambda s: ('<div class="scroll"><table><thead><tr><th></th><th>As heard</th><th>Above 12 kHz, raised</th>'
                       '<th>Counted</th><th>Loudest</th></tr></thead><tbody>%s</tbody></table></div>' % rows(results, s))
    return head + """<body>
<main>
  <h1>Crossed hands' bright starts</h1>
  <p class="soft">2 Dec. Since the Picture's Memory stopped pushing the Plane, the click check counts ten clicks on
    Crossed hands where it counted one before. <b>A</b> is before the change and <b>B</b> after; nothing else differs.
    Listen for clicks: does either one click?</p>
  <p class="soft">In each table the right-hand column is the same take with everything under 12 kHz taken away and
    the rest raised (A and B by one gain), so the bright starts can be heard alone. A grey tick is a note starting;
    a rust mark is where the check counted clicks, with how many, at the note before it.</p>

  <h2>Played after the instrument has run for 2 s</h2>
  <p class="soft">The check's four passages with chords, one after another: a line, one key again, wide leaps and
    chords, sixteenths at %d bpm, each key held %.1f of a step.</p>
  %s
  %s

  <h2>As the check plays them</h2>
  <p class="soft">The check's own twelve passages (each of the four at three lengths of note), each from a freshly
    started instrument, joined end to end: the line, one key again, wide leaps and chords with each key held half a step, then the
    four held a whole step, then held 1.3 steps. This is where it counts its clicks.</p>
  %s
  %s

  <h2>What they are</h2>
  <p>The bright start of a note, mostly the high ones in the leaps. The upper hand reads its wave off the screen
    (Scan at 100), struck harder as the key goes down (Strike), and the Picture's Glow folds it, so a high note
    starts with more of its top harmonics and loses them over its first few tens of milliseconds. The energy sits
    on the notes' own harmonics, and it rises over about 20 ms rather than in one sample. A makes the same starts,
    some of them louder; the check counts one only where it stands well above what is around it, and where they
    land depends on where the Picture's loop happens to be: after a 2 s run, neither counts any.</p>
  <p class="soft">Every number is in <code>results.json</code>; the measurements behind this paragraph are in
    <code>README.md</code>.</p>
</main>
</body>
</html>
""" % (BPM, LEGATO, table("run"), lines(results, "run"), table("check"), lines(results, "check"))

if __name__ == "__main__":
    main()
