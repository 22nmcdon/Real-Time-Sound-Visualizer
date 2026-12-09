"""Round 28's measures: the ladder of fixes for C5's and C#5's knock, in the board's path, each read three ways.

    python3 web/docs/listening/lead-over-bed/piano28/fill28.py     # the dip fill (fill28.json), from our own board model
    python3 web/docs/listening/lead-over-bed/piano28/study28.py    # study28.json

Through round 26's engine natively. The versions:
  - the base; round 27's lift-the-fundamental (16=8) and trims-from-the-neighbours (16=1), for comparison;
  - rung 1: C5 and C#5 drive the board from B4's and D5's places (16=16), with a plain gain on each (17, 18) that brings its loudness
    level with B4's and D5's mean - solved here, at mf, by the loudness measure below;
  - rung 2: the dip fill at each point (19-21, fill28.json), every key, no change to the drive points;
  - rung 3: both, rung 1's gains solved again with the fill on.

Read for each:
  - the thud over its own body (round 27's table): the first 40 ms under 0.7 f0 over the 0.2 to 0.4 s body, A4 to E5 at mf, in the string
    solo and in the whole sound, at the player and the audience;
  - the trill: B4-C5, C5-D5, C#5-D5 and C#5-C5 alternating at 6 notes a second for 2.4 s at mf, the whole sound; each note's loudness (its
    K-weighted energy over its own span, as C.lufs reads a clip) and the step at each change of note, its mean size by direction;
  - the "EP" test: each note's fundamental over its next three partials (2 to 4, their power summed), in its body (0.2 to 0.4 s), the whole
    sound at the player - a note turned fundamental-heavy reads high against B4's and D5's.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano27")); sys.path.insert(0, os.path.join(LOB, "piano25"))
import measure27 as M
import common25 as C25
FS = 44100; KEYS = list(range(69, 77)); FILL = json.load(open(os.path.join(HERE, "fill28.json")))
def fill_sw(pt):
    f = FILL[pt]["fill"]; return "" if not f["centre_hz"] else ",19=%.3f,20=%.2f,21=%.3f" % (f["gain_db"], f["centre_hz"], f["q"])
def note(model, k, sw, vel=70, secs=1.0):
    n = os.path.join(M.TMP, "n28-%d-%d.txt" % (k, vel)); open(n, "w").write("%r %r %d %d\n" % (M.ON, 0.9, k, vel)); o = os.path.join(M.TMP, "o28.f32")
    import subprocess; subprocess.run([M.API, model, str(FS), str(secs), n, o, "128", sw], check=True); return np.fromfile(o, np.float32).reshape(-1, 2).astype(np.float64)
def loud(x): return C25.C.lufs(x[int(M.ON * FS):int((M.ON + 0.8) * FS)])
def solve_level(model, base_sw):
    """C5's and C#5's plain gains (dB) that bring their loudness level with B4's and D5's mean, the rest of the version as it is."""
    ref = 0.5 * (loud(note(model, 71, base_sw)) + loud(note(model, 74, base_sw))); g = {}
    for k, sid in ((72, 17), (73, 18)):
        d = 0.0
        for _ in range(3): d += ref - loud(note(model, k, base_sw + ",%d=%.3f" % (sid, d)))
        g[k] = d
    return g
def thud_over_body(model, sw, solo):
    out = {}
    for k in KEYS:
        x = note(model, k, ("15=1," if solo else "") + sw).mean(1); out[M.nm(k)] = M.lowband(np.concatenate([x]), k) - M.read(x)["body"]
    return out
def trill(model, sw, a, b, vel=70):
    rate = 6.0; ev = []; t = M.ON
    for i in range(int(2.4 * rate)): ev.append((t, 1 / rate * 0.95, a if i % 2 == 0 else b, vel)); t += 1 / rate
    n = os.path.join(M.TMP, "tr28.txt"); open(n, "w").write("".join("%r %r %d %d\n" % e for e in ev)); o = os.path.join(M.TMP, "tr28.f32")
    import subprocess; subprocess.run([M.API, model, str(FS), "3.2", n, o, "128", sw], check=True); x = np.fromfile(o, np.float32).reshape(-1, 2).astype(np.float64)
    lv = [C25.C.lufs(x[int(s * FS):int((s + 1 / rate) * FS)]) for s, _, _, _ in ev]
    up = [lv[i + 1] - lv[i] for i in range(1, len(lv) - 1, 2)]; down = [lv[i + 1] - lv[i] for i in range(2, len(lv) - 1, 2)]   # skip the first note
    return {"%s to %s" % (M.nm(b), M.nm(a)): float(np.mean(down)), "%s to %s" % (M.nm(a), M.nm(b)): float(np.mean(up)), "mean |step|": float(np.mean(np.abs(up + down)))}
def ep(model, sw):
    out = {}
    for k in KEYS:
        x = note(model, k, sw).mean(1); f0 = 440 * 2 ** ((k - 69) / 12); seg = x[int((M.ON + 0.2) * FS):int((M.ON + 0.4) * FS)]
        P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 16)) ** 2; f = np.fft.rfftfreq(1 << 16, 1 / FS)
        band = lambda m: P[(f >= (m - 0.12) * f0) & (f < (m + 0.12) * f0)].sum()
        out[M.nm(k)] = float(10 * np.log10(band(1) / (band(2) + band(3) + band(4)) + 1e-30))
    return out
def main():
    R = {"fill": {pt: {k: v for k, v in FILL[pt]["fill"].items() if k not in ("grid", "shortfall")} for pt in FILL}, "versions": {}}
    for pt, model in (("player", M.MODEL), ("audience", M.AUD)):
        fs_ = fill_sw(pt); g1 = solve_level(model, "16=16"); g3 = solve_level(model, "16=16" + fs_)
        V = [("base", "16=0"), ("lift the fundamental (round 27)", "16=8"), ("trims from the neighbours (round 27)", "16=1"),
             ("rung 1: neighbours' places + level", "16=16,17=%.3f,18=%.3f" % (g1[72], g1[73])), ("rung 2: the dip fill", "16=0" + fs_),
             ("rung 3: both", "16=16,17=%.3f,18=%.3f" % (g3[72], g3[73]) + fs_)]
        R["levels_" + pt] = {"rung 1": g1, "rung 3": g3}
        for name, sw in V:
            r = {"switches": sw, "thud_solo": thud_over_body(model, sw, True), "thud_full": thud_over_body(model, sw, False),
                 "trill": {p: trill(model, sw, a, b) for p, (a, b) in (("B4-C5", (71, 72)), ("C5-D5", (72, 74)), ("C#5-D5", (73, 74)), ("C#5-C5", (73, 72)))},
                 "ep": ep(model, sw) if pt == "player" else None,
                 "loud": {M.nm(k): loud(note(model, k, sw)) for k in (71, 72, 73, 74)}}
            R["versions"]["%s|%s" % (name, pt)] = r
            print(pt, "%-38s" % name, "thud/body solo C5 %.1f C#5 %.1f (B4 %.1f D5 %.1f)" % tuple(r["thud_solo"][n] for n in ("C5", "C#5", "B4", "D5")),
                  "| trill |step| %s" % {p: round(v["mean |step|"], 1) for p, v in r["trill"].items()}, flush=True)
    json.dump(R, open(os.path.join(HERE, "study28.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()
