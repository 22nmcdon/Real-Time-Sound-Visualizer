"""Round 30's sweep (10 Dec): every key, A0 to C8, for the causes behind C5's knock, rather than one key at a time by ear.

    python3 web/docs/listening/lead-over-bed/piano30/sweep30.py          # sweep30.json, about 25 minutes on four cores
    python3 web/docs/listening/lead-over-bed/piano30/sweep30.py --flags  # the flags again from sweep30.json, no rendering

Through round 26's engine natively; the base is round 29's crossfaded hammer (24=2). For each key, at both listening points:
  thud      round 27's: the first 40 ms under 0.7 f0 over the body (0.2-0.4 s), dB - the string solo and the whole sound, at p, mf and f;
  onset     the first 30 ms' loudness over 100-400 ms', the whole sound (what found B6) - at p, mf and f;
  loud      the whole sound's loudness (0-0.8 s), dB, at p, mf and f;
  bright    the whole sound's spectral centroid over f0, in octaves, at mf;
  decay     the fundamental's T60 in the string solo, from its slope 0.15 to 1.9 s, seconds (log10 in the flags), at mf;
  board1-3  the gain at the played fundamental and its 2nd and 3rd partials from the key's own drive place through the board alone,
            each ear, by round 28's impulse (velocity plays no part);
  room1     the same at the fundamental through the room alone, each ear;
  contact   the hammer's first contact, ms, at p, mf and f (round 15's probe; the listening point plays no part).

Each measure's deviation from its own trend: how far a key lies off a straight line fitted to its twelve neighbours (six either side,
itself left out), in units of that measure's robust spread of those deviations over the keyboard (1.4826 times their median absolute
deviation); and its steps: the step to it from the key below, where that is over 3 times the median of the twelve steps around it and
over 2 times the robust spread of all the steps. A key is flagged (the list) for any of:
  cause and effect  its path at the fundamental (board or room, both ears' power) more than 2 spreads off its trend, or a step, with the
                    note's thud (string or whole) or onset more than 0.5 of a spread off theirs the matching way (a dip with more thud,
                    a peak with less);
  heard alone       its loudness, brightness, decay, thud or onset more than 3 spreads off its trend;
  the hammer        a step in its contact time (over 5 per cent).
All at mf (p and f are kept in sweep30.json and drawn). The paths alone, and their 2nd and 3rd partials, flag nothing: drawn, not listed -
a 2-spread rule over every measure flagged 69 keys of 88, most of them chance (with ten measures each two-sided, about 40 would).
The known ones must flag, or the sweep is wrong: C5, C#5, D5 and B6 at the player; the C6 splice on the contact with the hammer as it
was (24=0) and not with the crossfade. The thresholds were set until they did, which is a fit to four keys: B6 sits on them (its room
-2.0 spreads, its onset +1.0), so the list's edge is soft, and a key just under it is not cleared.
"""
import json, os, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano27", "piano28", "piano25", "piano15"): sys.path.insert(0, os.path.join(LOB, d))
import measure27 as M, study28 as S
C25 = S.C25; FS = 44100; KEYS = list(range(21, 109)); VELS = {"p": 40, "mf": 70, "f": 110}
F18 = np.fft.rfftfreq(1 << 18, 1 / FS); TMP = os.path.join(M.TMP, "s30"); os.makedirs(TMP, exist_ok=True)
_n = [0]; _lock = threading.Lock()
def render(model, k, sw, vel=70, secs=1.0):
    with _lock: _n[0] += 1; i = _n[0]
    n = os.path.join(TMP, "n%d.txt" % i); o = os.path.join(TMP, "o%d.f32" % i)
    open(n, "w").write("%r %r %d %d\n" % (M.ON, 0.9, k, vel))
    subprocess.run([M.API, model, str(FS), str(secs), n, o, "128", sw], check=True)
    x = np.fromfile(o, np.float32).reshape(-1, 2).astype(np.float64); os.remove(n); os.remove(o); return x
def lufs(x, a, b): return C25.C.lufs(x[int((M.ON + a) * FS):int((M.ON + b) * FS)])
def thud(m, k): return M.lowband(m, k) - M.read(m)["body"]
def band(P, fr, bw=2.5): return float(10 * np.log10(P[(F18 > fr - bw) & (F18 < fr + bw)].mean() + 1e-30))
def peak_near(P, fr, w): s = (F18 > fr * (1 - w)) & (F18 < fr * (1 + w)); return float(F18[s][np.argmax(P[s])])
def f0(k): return 440 * 2 ** ((k - 69) / 12)

def key_solo(model, k, sw, vel):
    """The string solo, 2 s: the thud, the played partials, and the fundamental's decay."""
    x = render(model, k, "15=1," + sw, vel, 2.0); m = x.mean(1); r = {"thud_solo": thud(m, k)}
    if vel == 70:
        seg = m[int(M.ON * FS) + int(0.2 * FS):int(M.ON * FS) + int(0.9 * FS)]; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18)) ** 2
        fp = peak_near(P, f0(k), 0.03); r["fp"] = [fp] + [peak_near(P, n * fp, 0.04) for n in (2, 3)]
        n = int(0.05 * FS); t = np.arange(n) / FS; w = np.hanning(n); ts, e = [], []
        for a in np.arange(M.ON + 0.15, M.ON + 1.85, 0.025):
            s = m[int(a * FS):int(a * FS) + n]; e.append(20 * np.log10(abs(np.sum(s * w * np.exp(-2j * np.pi * fp * t))) + 1e-30)); ts.append(a)
        sl = np.polyfit(ts, e, 1)[0]; r["decay"] = float(min(60.0, -60 / sl)) if sl < 0 else 60.0
    return r
def key_full(model, k, sw, vel):
    x = render(model, k, sw, vel, 1.0); m = x.mean(1); r = {"thud_full": thud(m, k), "onset": lufs(x, 0, 0.03) - lufs(x, 0.1, 0.4), "loud": lufs(x, 0, 0.8)}
    if vel == 70:
        y = x[int(0.1 * FS):int(0.9 * FS)].mean(1); P = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / FS)
        r["bright"] = float(np.log2(np.sum(f * P) / np.sum(P) / f0(k)))
    return r
def key_path(model, k, sw, fp):
    r = {}
    for name, solo, parts in (("board", 1, 3), ("room", 5, 1)):
        x = render(model, k, "15=%d,22=1,%s" % (solo, sw), 70, 4.0)[int(0.1 * FS):]
        for e, ear in enumerate("LR"):
            P = np.abs(np.fft.rfft(x[:, e], 1 << 18)) ** 2
            for n in range(parts): r["%s%d_%s" % (name, n + 1, ear)] = band(P, fp[n])
    return r
def contact(k, vel, ham):
    import common15 as C15
    c = C15.probe("r15+vt=b15+-room=studio14+-rm14+hr=" + ham, k, vel)["contacts"]; return 1000 * (c[0][1] - c[0][0]) if c else float("nan")

def hammer_tables():
    """Round 15's table as it is (lt15) and with round 29's crossfade applied as make_engine.py applies it (K only), for the probe."""
    import common15 as C15
    src = os.path.join(C15.TABLES, "hr_lt15.txt"); lines = [l.split() for l in open(src) if l.strip()]
    hr = {int(p[0]): float(p[1]) for p in lines}; ks = np.log(hr[83] / hr[72]) / 11.0
    with open(os.path.join(C15.TABLES, "hr_x30.txt"), "w") as f:
        for p in lines:
            k = int(p[0]); K = hr[k]
            if k >= 84:
                kb = hr[83] * np.exp(ks * (k - 83)); w = min(max((k - 84) / 7.0, 0.0), 1.0); K = float(np.exp((1 - w) * np.log(kb) + w * np.log(K)))
            f.write(" ".join([p[0], "%.6g" % K] + p[2:]) + "\n")
    return os.path.join(C15.TABLES, "hr_x30.txt")

def sweep(model, sw, vels=("p", "mf", "f"), path=True):
    out = {v: {} for v in vels}
    with ThreadPoolExecutor(4) as ex:
        for v in vels:
            sol = list(ex.map(lambda k: key_solo(model, k, sw, VELS[v]), KEYS)); ful = list(ex.map(lambda k: key_full(model, k, sw, VELS[v]), KEYS))
            for k, a, b in zip(KEYS, sol, ful): out[v][k] = {**a, **b}
        if path:
            fps = {k: out["mf"][k]["fp"] for k in KEYS}; pa = list(ex.map(lambda k: key_path(model, k, sw, fps[k]), KEYS))
            for k, a in zip(KEYS, pa): out["mf"][k].update(a)
    return out

# ---- the flags ----
T_TREND, T_STEP, T_STEPABS = 2.0, 3.0, 2.0
def robust(d): d = np.asarray(d); return 1.4826 * np.median(np.abs(d - np.median(d)))
def flags_of(x):
    x = np.asarray(x, float); n = len(x); dev = np.zeros(n)
    for i in range(n):
        j = [q for q in range(max(0, i - 6), min(n, i + 7)) if q != i]; a, b = np.polyfit(j, x[j], 1); dev[i] = x[i] - (a * i + b)
    s = np.diff(x); st = np.zeros(n); sa = robust(s)
    for i in range(1, n):
        j = [q for q in range(max(0, i - 1 - 6), min(n - 1, i - 1 + 7)) if q != i - 1]; med = np.median(np.abs(s[j]))
        st[i] = s[i - 1] if (abs(s[i - 1]) > T_STEP * med and abs(s[i - 1]) > T_STEPABS * sa) else 0.0
    sd = robust(dev); tr = np.where(np.abs(dev) > T_TREND * sd, dev, 0.0)
    return {"dev": dev.tolist(), "trend_sd": float(sd), "trend": tr.tolist(), "step": st.tolist(), "step_sd": float(sa)}
def measures(run, contacts):
    """Every measure as an array over the keys, by name: by velocity where there are three, the ears apart and together."""
    mf = run["mf"]; A = {}
    for v in run:
        for q in ("thud_solo", "thud_full", "onset", "loud"): A["%s_%s" % (q, v)] = [run[v][k][q] for k in KEYS]
    A["bright"] = [mf[k]["bright"] for k in KEYS]; A["decay"] = [float(np.log10(mf[k]["decay"])) for k in KEYS]
    if "board1_L" in mf[KEYS[0]]:
        for q in ("board1", "board2", "board3", "room1"):
            for ear in "LR": A["%s_%s" % (q, ear)] = [mf[k]["%s_%s" % (q, ear)] for k in KEYS]
            A[q] = [float(10 * np.log10(0.5 * (10 ** (a / 10) + 10 ** (b / 10)))) for a, b in zip(A[q + "_L"], A[q + "_R"])]   # what both ears hear
    for v, c in contacts.items(): A["contact_" + v] = [float(np.log(x)) for x in c]   # in log: a splice is a ratio
    return A
# What a key is flagged on. A measure at three velocities flags a key only where two of the three do, the same way (one figure, the
# mf one, reported); the paths flag on both ears' power together (each ear is drawn, not flagged); the hammer's contact on its steps
# only, since a table made in pieces has steps that bend any straight line fitted across them, and its neighbours then read as off it.
T_CAUSE, T_EFFECT, T_ALONE, T_CONTACT = 2.0, 0.5, 3.0, 0.05
def flag_all(A):
    return {name: flags_of(x) for name, x in A.items()}
def flagged(F):
    """Each key's flags: {key name: [[rule, measure, how far (spreads, or the contact's log step)]]}."""
    out = {}; z = lambda q, i: F[q]["dev"][i] / (F[q]["trend_sd"] or 1)
    def add(i, *m): out.setdefault(M.nm(KEYS[i]), []).append(list(m))
    for i in range(len(KEYS)):
        for path in ("board1", "room1"):
            if path not in F: continue
            zp = z(path, i); stp = F[path]["step"][i]; why = "%+.1f" % zp
            if stp and abs(zp) <= T_CAUSE: zp = float(np.sign(stp)) * (T_CAUSE + 0.01); why = "a step of %+.1f dB" % stp
            if abs(zp) > T_CAUSE:
                eff = [e for e in ("thud_solo_mf", "thud_full_mf", "onset_mf") if -np.sign(zp) * z(e, i) > T_EFFECT]
                if eff: add(i, "cause and effect", path, why + " -> " + ", ".join("%s %+.1f" % (e[:-3], z(e, i)) for e in eff))
        for q in ("loud_mf", "bright", "decay", "thud_solo_mf", "thud_full_mf", "onset_mf"):
            if abs(z(q, i)) > T_ALONE: add(i, "heard alone", q.replace("_mf", ""), "%+.1f" % z(q, i))
        st = F["contact_mf"]["step"][i] if "contact_mf" in F else 0
        if st and abs(st) > T_CONTACT: add(i, "the hammer", "contact", "a step of %+.0f%%" % (100 * (np.exp(st) - 1)))
    return out

def main():
    J = os.path.join(HERE, "sweep30.json")
    if "--flags" not in sys.argv:
        tab = hammer_tables(); R = {"runs": {}, "contacts": {}}
        try:
            for ham, name in (("x30", "crossfaded"), ("lt15", "as is")):
                R["contacts"][name] = {v: [contact(k, VELS[v], ham) for k in KEYS] for v in VELS}
        finally: os.remove(tab)
        for pt, model, mic in (("player", M.MODEL, "playerR"), ("audience", M.AUD, "audR")):
            R["runs"][pt] = sweep(model, "24=2"); print(pt, "base done", flush=True)
            R["runs"][pt + "|as is"] = sweep(model, "24=0", ("mf",), path=False); print(pt, "as is done", flush=True)
            for size in ("A5", "A10"):
                R["runs"]["%s|%s" % (pt, size)] = sweep(model.replace("mic=" + mic, "mic=" + mic[:-1] + size), "24=2", ("mf",)); print(pt, size, "done", flush=True)
        json.dump(R, open(J, "w"), default=float)
    R = json.load(open(J)); R["runs"] = {n: {v: {int(k): d for k, d in r.items()} for v, r in run.items()} for n, run in R["runs"].items()}
    out = {"thresholds": {"step": T_STEP, "step_abs": T_STEPABS, "cause": T_CAUSE, "effect": T_EFFECT, "alone": T_ALONE, "contact": T_CONTACT}, "points": {}}
    for pt in ("player", "audience"):
        base = R["runs"][pt]; Ab = measures(base, R["contacts"]["crossfaded"]); Fb = flag_all(Ab); fb = flagged(Fb)
        out["points"][pt] = {"measures": Ab, "flags": Fb, "flagged": fb}
        # the hammer as it was: the same base with its mf keys and its contacts swapped in
        asis = {"mf": R["runs"][pt + "|as is"]["mf"]}
        for k in KEYS: asis["mf"][k].update({q: base["mf"][k][q] for q in base["mf"][k] if q not in asis["mf"][k]})
        Aa = {q: v for q, v in measures(asis, R["contacts"]["as is"]).items()}; fa = flagged(flag_all(Aa)); out["points"][pt]["flagged_as_is"] = fa
        for size in ("A5", "A10"):
            run = R["runs"]["%s|%s" % (pt, size)]; As = {q: v for q, v in measures(run, {"mf": R["contacts"]["crossfaded"]["mf"]}).items()}
            fs_ = flagged(flag_all(As)); cmp = {q: Ab[q] for q in As}; fb2 = flagged(flag_all(cmp))
            pairs = lambda f: {(k, m[0], m[1]) for k, ms in f.items() for m in ms}
            out["points"][pt]["averaged_" + size] = {"flagged": fs_, "cleared": sorted(pairs(fb2) - pairs(fs_)), "added": sorted(pairs(fs_) - pairs(fb2)), "flags_base_same_measures": len(pairs(fb2)), "flags": len(pairs(fs_))}
        print(pt, "flagged keys:", len(fb), " ".join("%s(%s)" % (k, ",".join(sorted({m[1] for m in v}))) for k, v in sorted(fb.items(), key=lambda kv: [M.nm(q) for q in KEYS].index(kv[0]))))
    want = {"player": ["C5", "C#5", "D5", "B6"]}
    ok = all(k in out["points"]["player"]["flagged"] for k in want["player"])
    hammer = lambda f, k: [m for m in f.get(k, []) if m[0] == "the hammer"]   # the measures that see a hammer: its contact and the tone it gives
    splice_asis = [k for k in ("B5", "C6", "C#6", "D6", "D#6", "E6") if hammer(out["points"]["player"]["flagged_as_is"], k)]
    splice_x = [k for k in ("B5", "C6", "C#6", "D6", "D#6", "E6") if hammer(out["points"]["player"]["flagged"], k)]
    out["check"] = {"known_flag_at_player": {k: out["points"]["player"]["flagged"].get(k, []) for k in want["player"]}, "known_ok": ok,
                    "splice_contact_flags_as_is": splice_asis, "splice_contact_flags_crossfaded": splice_x}
    # its null: the same flags with each key's effects (thud, onset) taken from the key an octave up, so a path's dip is judged against
    # another note's thud - C5, C#5 and D5 must then not flag on cause and effect
    Fp = flag_all(measures(R["runs"]["player"], R["contacts"]["crossfaded"]))
    Fe = {q: dict(f) for q, f in Fp.items()}
    for q in ("thud_solo_mf", "thud_full_mf", "onset_mf"): Fe[q]["dev"] = list(np.roll(Fp[q]["dev"], -12))
    nul = flagged(Fe); out["check"]["effects_an_octave_away"] = {k: [m for m in nul.get(k, []) if m[0] == "cause and effect"] for k in ("C5", "C#5", "D5", "B6")}
    print("effects taken an octave away (a finding, not the null):", out["check"]["effects_an_octave_away"])
    # the null: the paths taken an octave away (each key judged by another key's board and room) - the four must then not flag on cause and effect
    Fq = {q: dict(f) for q, f in Fp.items()}
    for q in ("board1", "room1"): Fq[q]["dev"] = list(np.roll(Fp[q]["dev"], -12)); Fq[q]["step"] = list(np.roll(Fp[q]["step"], -12))
    nul = flagged(Fq); out["check"]["null_paths_an_octave_away"] = {k: [m for m in nul.get(k, []) if m[0] == "cause and effect"] for k in ("C5", "C#5", "D5", "B6")}
    out["check"]["null_ok"] = not any(out["check"]["null_paths_an_octave_away"].values())
    print("null (paths an octave away): cause-and-effect flags on the four:", out["check"]["null_paths_an_octave_away"])
    zs = sorted(((Fp["board1"]["dev"][i] / Fp["board1"]["trend_sd"], M.nm(k)) for i, k in enumerate(KEYS))); out["check"]["deepest_board_dips_player"] = [[n, round(v, 2)] for v, n in zs[:8]]
    print("deepest board dips at the player (spreads):", out["check"]["deepest_board_dips_player"])
    for pt in ("player", "audience"):
        for size in ("A5", "A10"): a_ = out["points"][pt]["averaged_" + size]; print(pt, size, "flags %d against %d: clears %d, adds %d" % (a_["flags"], a_["flags_base_same_measures"], len(a_["cleared"]), len(a_["added"])), "cleared", a_["cleared"], "added", a_["added"])
    print("known:", ok, {k: out["points"]["player"]["flagged"].get(k, []) for k in want["player"]})
    print("splice flags (the hammer), as is:", splice_asis, "crossfaded:", splice_x)
    json.dump(out, open(os.path.join(HERE, "flags30.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()
