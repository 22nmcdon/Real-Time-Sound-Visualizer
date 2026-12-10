"""Round 30's measures (10 Dec): B6's knock, the listener averaged over a small area, and the room drawn from other seeds.

    python3 web/docs/listening/lead-over-bed/piano30/study30.py     # study30.json, about 40 minutes

The base is round 29's crossfaded hammer (switch 24=2), which the owner accepted. Through round 26's engine natively. Read:
  - B6 (round 27's method): the thud over its own body, G6 to D7, the string solo and the whole sound, at both points; the gain at
    each key's fundamental from its own drive place, per ear, through the board alone (the string solo) and through the room alone,
    by round 28's impulse; the onset over the tail (the first 30 ms' loudness over 100-400 ms') with each part of the sound left out;
    and the room's response, per ear, in 5 Hz steps across B6's played fundamental;
  - the listener averaged over a sphere of 5 cm and of 10 cm radius (plate30.py's tables): round 27's thud table at C5, C#5 and B6
    with their neighbours, round 28's trill steps (with A#6-B6 and B6-C7) and EP test, and every key A0 to C8's loudness and
    spectral centroid against the point's own base;
  - the room's tail drawn from other seeds (switch 25): each key's onset over its tail against its six neighbours', A0 to C8.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano27", "piano28", "piano25"): sys.path.insert(0, os.path.join(LOB, d))
import measure27 as M, study28 as S
C25 = S.C25; FS = 44100; BASE = "24=2"; F = np.fft.rfftfreq(1 << 18, 1 / FS)
POINTS = (("player", M.MODEL, "playerR"), ("audience", M.AUD, "audR"))
TREBLE = list(range(91, 99)); MID = list(range(69, 77))
def lufs(x, a, b): return C25.C.lufs(x[int((M.ON + a) * FS):int((M.ON + b) * FS)])
def ontail(x): return lufs(x, 0, 0.03) - lufs(x, 0.1, 0.4)
def tob(model, k, sw, solo):
    x = S.note(model, k, ("15=1," if solo else "") + sw).mean(1); return M.lowband(x, k) - M.read(x)["body"]
def cen(x):
    y = x[int(0.1 * FS):int(0.9 * FS)].mean(1); P = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / FS); return float(np.sum(f * P) / np.sum(P))
def local(a): return np.array([a[i] - np.median(np.r_[a[max(0, i - 3):i], a[i + 1:i + 4]]) for i in range(len(a))])
def band_at(P, fr, bw): return float(10 * np.log10(P[(F > fr - bw) & (F < fr + bw)].mean() + 1e-30))
def played(k):   # the string's own fundamental as it sounds (stretched and stiff), from the string solo's body
    x = S.note(M.MODEL, k, "15=1," + BASE).mean(1); seg = x[int(0.2 * FS):int(0.9 * FS)]; f0 = 440 * 2 ** ((k - 69) / 12)
    P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18)) ** 2; w = (F > f0 * 0.97) & (F < f0 * 1.03); return float(F[w][np.argmax(P[w])])
def path(model, k, solo, fp):   # the gain at the played fundamental from the key's own drive place, per ear, 2 s of round 28's impulse
    x = S.note(model, k, "15=%d,22=1,%s" % (solo, BASE), secs=4.0)[int(0.1 * FS):]
    return [band_at(np.abs(np.fft.rfft(x[:, e], 1 << 18)) ** 2, fp, 2.5) for e in (0, 1)]
def b6(R):
    fp = {k: played(k) for k in TREBLE}; R["played_hz"] = {M.nm(k): fp[k] for k in TREBLE}; out = {}
    for pt, model, _ in POINTS:
        r = {"thud_solo": {M.nm(k): tob(model, k, BASE, True) for k in TREBLE}, "thud_full": {M.nm(k): tob(model, k, BASE, False) for k in TREBLE}}
        for name, solo in (("board", 1), ("room", 5)):
            g = {k: path(model, k, solo, fp[k]) for k in TREBLE}
            for e, ear in enumerate("LR"):
                v = np.array([g[k][e] for k in TREBLE]); r["path_%s_%s" % (name, ear)] = {M.nm(k): float(a - np.median(v)) for k, a in zip(TREBLE, v)}
        x = S.note(model, 95, "15=5,22=1," + BASE, secs=4.0)[int(0.1 * FS):]
        r["room_round_B6"] = {"hz": list(range(1950, 2026, 5))}
        for e, ear in enumerate("LR"):
            P = np.abs(np.fft.rfft(x[:, e], 1 << 18)) ** 2; r["room_round_B6"][ear] = [band_at(P, q, 2.5) for q in range(1950, 2026, 5)]
        if pt == "player":
            r["ontail_parts"] = {}
            for name, sw in (("whole", ""), ("thump off", "0=2"), ("knock off", "2=0"), ("ring off", "4=1"), ("room off", "5=1"), ("early reflections off", "6=1"), ("tail off", "7=1"), ("string alone", "15=1")):
                r["ontail_parts"][name] = {M.nm(k): ontail(S.note(model, k, (sw + "," if sw else "") + BASE, vel=80)) for k in range(89, 99)}
        out[pt] = r
        print(pt, "B6: room L %+.1f R %+.1f, board L %+.1f R %+.1f (each over G6-D7's median)" % (r["path_room_L"]["B6"], r["path_room_R"]["B6"], r["path_board_L"]["B6"], r["path_board_R"]["B6"]), flush=True)
    R["b6"] = out
TRILLS = (("B4-C5", (71, 72)), ("C5-D5", (72, 74)), ("C#5-D5", (73, 74)), ("C#5-C5", (73, 72)), ("A#6-B6", (94, 95)), ("B6-C7", (95, 96)))
def averaged(R):
    out = {}
    for pt, model, mic in POINTS:
        base = {k: S.note(model, k, BASE) for k in range(21, 109)}
        fill = S.fill_sw("player" if pt == "player" else "audience")
        for size in ("", "A5", "A10"):
            m = model.replace("mic=" + mic, "mic=" + mic[:-1] + size) if size else model
            r = {"model_mic": mic[:-1] + size if size else mic,
                 "thud_solo": {M.nm(k): tob(m, k, BASE, True) for k in MID + TREBLE}, "thud_full": {M.nm(k): tob(m, k, BASE, False) for k in MID + TREBLE},
                 "trill": {p: S.trill(m, BASE, a, b) for p, (a, b) in TRILLS}, "ep": S.ep(m, BASE)}
            if size:
                reg = {}
                for k in range(21, 109):
                    a = base[k]; b = S.note(m, k, BASE); reg[M.nm(k)] = [S.loud(b) - S.loud(a), 100 * (cen(b) / cen(a) - 1)]
                r["register"] = reg
            else:
                r["with_fill"] = {"thud_solo": {M.nm(k): tob(m, k, BASE + fill, True) for k in MID}, "thud_full": {M.nm(k): tob(m, k, BASE + fill, False) for k in MID}}
            out["%s|%s" % (pt, size or "point")] = r
            ts = r["thud_solo"]; rest = np.median([ts[M.nm(k)] for k in MID if k not in (72, 73)])
            print(pt, size or "point", "thud solo C5 %+.1f C#5 %+.1f over the rest" % (ts["C5"] - rest, ts["C#5"] - rest), "| trills", {p: round(v["mean |step|"], 1) for p, v in r["trill"].items()}, flush=True)
    R["averaged"] = out
SEEDS = (0, 1, 3, 9, 11, 24, 41, 46, 50, 52)
def seeds(R):
    out = {}
    for seed in SEEDS:
        v = np.array([ontail(S.note(M.MODEL, k, "%s,25=%d" % (BASE, seed), vel=80)) for k in range(21, 109)]); l = local(v)
        out[seed] = {"ontail": v.tolist(), "local_sd": float(l.std()), "over3": int((l > 3).sum()), "B6": float(l[95 - 21]), "C5": float(l[72 - 21]), "treble_sd": float(l[79 - 21:].std())}
        print("seed", seed, "local sd %.2f over +3 dB %d B6 %+.1f" % (out[seed]["local_sd"], out[seed]["over3"], out[seed]["B6"]), flush=True)
    R["seeds_player"] = out
def main():
    R = {"base": BASE}; b6(R); averaged(R); seeds(R)
    json.dump(R, open(os.path.join(HERE, "study30.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()
