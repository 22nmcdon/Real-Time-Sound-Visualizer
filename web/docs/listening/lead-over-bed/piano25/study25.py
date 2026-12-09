"""Round 25's clips and measures (9 Dec): the thump rebuilt as the structure's response, and why the bite comes late.

    python3 web/docs/listening/lead-over-bed/piano25/study25.py     # results25.json and audio/
    python3 web/docs/listening/lead-over-bed/piano25/page25.py      # index.html

The new thump's ladder is set by our own model: at bank gain 1 it stands 22.3 dB under the string's loudest 5 ms in the first 100 ms (round
24's proxy for the string precursor), the median over G4 to E5 at mf at the player; each rung's gain puts that median at -25, -20, -15 and
-10 dB. The Iowa readings (round 24's diag24.json, summary numbers only) are read once more for diagnosis - does the low band now rise across
the register as a real one does? - and set nothing.
"""
import json, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano24", "piano23", "piano22", "piano21", "piano20", "piano19", "piano18", "piano17", "piano16", "piano15", "piano14", "piano13", "piano12", "piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common25 as C25
import study7 as S7
import study16 as S16
import diag24 as G
FS = C25.FS; C = C25.C; RES = os.path.join(HERE, "results25.json"); AUD = "+mic=audR"; BASE = "r25"; ON = 0.1
G1 = -22.3   # the bank at gain 1, dB under the string's onset (above)
def gain(db): return round(10 ** ((db - G1) / 20), 3)
LAD = [(-25, gain(-25)), (-20, gain(-20)), (-15, gain(-15)), (-10, gain(-10))]
NR = "+-room=studio14+-rm14"
VERS = [("base", "", "As it is")] + [("t%d" % -db, "+thump25=%g" % g, "New thump, %d dB under the string's onset" % -db) for db, g in LAD] + [
        ("b1", "+halo25=-200", "The bite: the sympathetic ring off"), ("b2", "+halo25=-200" + NR, "The bite as the board makes it: ring and room off"),
        ("t20b1", "+thump25=%g+halo25=-200" % gain(-20), "New thump (-20) with the sympathetic ring off"),
        ("t20kl", "+thump25=%g+kk=-2.69" % gain(-20), "New thump (-20) with the keybed knock 11 dB lower (round 24's)")]
BLIND = ["base", "t20", "t20b1"]
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
SCAN_KEYS = list(range(55, 97)); SCAN = [(0.5 + i, 0.5, k, 70) for i, k in enumerate(SCAN_KEYS)]; SCAN_S = 0.5 + len(SCAN_KEYS) + 1.5
FIX = [("scan", SCAN, SCAN_S, "The chromatic scan, G3 to C7 at mf, one a second from 0.5 s"),
       ("run", [(0.4 * i, 0.38, k, 70) for i, k in enumerate((69, 71, 72, 73, 74))], 2.6, "A4, B4, C5, C#5, D5, 0.4 s apart"),
       ("mid", fig(60), 3.0, "The mid figure, C4 E4 G4 C5 (C5 last, down at 1.08 s)"), ("top", fig(72), 3.0, "The top figure, C5 E5 G5 C6 (C5 first)")]
def _r(a): m, n, s, p = a; C25.any_piano(m, n, s, list(p)); return 0
def note(m, k, v): return C25.any_piano(m, [(ON, 1.2, k, v)], 1.6)
def _diag(a):
    _, _, m, k, v = a; return a, G.read_note(note(m, k, v), k)
def pk5(x):
    i0 = int(ON * FS); y = x[i0:i0 + int(0.1 * FS)]; n = int(0.005 * FS); mm = len(y) // n; return 10 * np.log10(np.max(np.mean(y[:mm * n].reshape(mm, n) ** 2, 1)) + 1e-30)
def _part(a):   # the new thump on its own (the render less the same with the bank at nought) against the string's onset
    mic, k, v, g = a; s = note("r25+thump25=0+noknock16" + mic, k, v).mean(1); t = note("r25+thump25=%g+noknock16" % g + mic, k, v).mean(1) - s
    return a, pk5(t) - pk5(s)
def main():
    R = json.load(open(RES)) if os.path.exists(RES) else {}; me = R.setdefault("measures", {}); clips = R.setdefault("clips", {})
    def save(): json.dump(R, open(RES, "w"), indent=1, default=float)
    C25.build(); S7.C7.AUDIO = C25.AUDIO
    def put(cid, x, label, what, target=-29):
        if cid not in clips or not os.path.exists(os.path.join(HERE, clips[cid]["audio"])): clips[cid] = S7.clip(cid, S7.safe(x, target), label, "note", what=what)
    cn, cs, cped = S16.chords_short(); ph = C.phrase(); VD = {v: ex for v, ex, _ in VERS}
    jobs = [(BASE + ex + mic, n, s, ()) for _, ex, _ in VERS for _, n, s, _ in FIX for mic in ("", AUD)]
    jobs += [(BASE + VD[v] + mic, nn, ss, pp) for v in BLIND for mic in ("", AUD) for nn, ss, pp in ((ph, C.PHRASE_S, ()), (cn, cs, tuple(cped)))]
    with ProcessPoolExecutor(4) as E: list(E.map(_r, jobs))
    for fx, n, s, what in FIX:
        for pt, mic in (("pl", ""), ("au", AUD)):
            for v, ex, lab in VERS: put("%s-%s-%s" % (fx, v, pt), C25.any_piano(BASE + ex + mic, n, s), lab, what, -23 if fx == "scan" else -29)
    for v in BLIND:
        for pt, mic in (("pl", ""), ("au", AUD)):
            put("bl-ph-%s-%s" % (v, pt), C25.any_piano(BASE + VD[v] + mic, ph), v, "The phrase", -23); put("bl-ch-%s-%s" % (v, pt), C25.any_piano(BASE + VD[v] + mic, cn, cs, cped), v, "The four chords, pedalled", -23)
    R["vers"] = VERS; R["ladder"] = LAD; R["scan"] = [[nm(k), t] for t, _, k, _ in SCAN]; save(); print("clips", flush=True)
    # The measures: every version read as round 24's diagnosis reads (G3 to C7, mf and ff, both points), the new thump on its own by rung,
    # and the nulls.
    with ProcessPoolExecutor(4) as E:
        D = {"%s|%s|%d|%d" % (v, pt, k, vel): r for (v, pt, m, k, vel), r in E.map(_diag, [(v, pt, BASE + ex + mic, k, vel) for v, ex, _ in VERS for pt, mic in (("pl", ""), ("au", AUD)) for k in SCAN_KEYS for vel in (70, 110)])}
        P = {"%s|%d|%d|%g" % ("au" if mic else "pl", k, vel, g): x for (mic, k, vel, g), x in E.map(_part, [(mic, k, vel, g) for mic in ("", AUD) for k in SCAN_KEYS for vel in (35, 70, 110) for _, g in LAD])}
    for d in D.values():
        for b in d["bands"]: b["timing"].pop("env_db", None)
    me["diag"] = D; me["part"] = P
    nl = {}
    # (not against nolow16: the render's switches are found by substring, so "+nolow16" also sets round 11's "+nolow", which silences the
    # board's modes under 150 Hz - rounds 16 to 24's thump part held their share too, up to 1.6 dB at C5 at the player; the page says so)
    a, b = note("r25+thump25=0", 72, 70), note("r25+thumpdb22=-400", 72, 70); nl["the bank at nought is the old thump at -400 dB, C5: largest difference"] = float(np.abs(a - b).max())
    g = gain(-20); s = note("r25+thump25=0+noknock16", 72, 70).mean(1)
    t1 = note("r25+thump25=%g+noknock16" % g, 72, 70).mean(1) - s; t2 = note("r25+thump25=%g+noknock16" % (2 * g), 72, 70).mean(1) - s
    nl["the bank doubled: its part moves, dB"] = pk5(t2) - pk5(t1)
    x = note("r25+thump25=%g" % g, 60, 70).mean(1); y = note("r25+thump25=%g" % g, 84, 70).mean(1)
    def peakhz(z):
        i0 = int(ON * FS); seg = z[i0:i0 + int(0.2 * FS)]; P_ = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 16)); f = np.fft.rfftfreq(1 << 16, 1 / FS); m = (f > 60) & (f < 400); return float(f[m][np.argmax(P_[m])])
    sx = note("r25+thump25=0", 60, 70).mean(1); sy = note("r25+thump25=0", 84, 70).mean(1)
    nl["the bank's own peak under 400 Hz at C4 and at C6, Hz (the same whatever the key)"] = [peakhz(x - sx), peakhz(y - sy)]
    me["nulls"] = nl; save(); print(json.dumps(nl), flush=True)
if __name__ == "__main__": main()
