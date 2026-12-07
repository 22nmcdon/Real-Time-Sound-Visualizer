"""Round 10's second part (7 Dec): the hammer from the owner's research (research-hammers.md), beside the first.

    python3 web/docs/listening/lead-over-bed/piano10/hammerR.py      # tables/hr_rr.txt, hr_rr0.txt, hr_rrs.txt
    python3 web/docs/listening/lead-over-bed/piano10/study10b.py     # their voicings, clips and measures, into results10.json

Each variant voiced on its own model (fit10.py), as the first part's were.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import study10 as S
C10, F, H, S7, S8, B7 = S.C10, S.F, S.H, S.S7, S.S8, S.B8.B7
C = C10.C

BEST_R = "r10+hr=rr0b+cs=s1+plate=32+vt=bestr"
R_VARIANTS = [
    ("r10+hr=rr0b+vt=r1", "1b. Voicing as a technician does it", "Each key's felt set by two anchors, its brightness at pp and at ff (2R0's hammer), and a trim across touch on top."),
    ("r10+hr=rrb+vt=r80", "2R. The hammer from the research, with hysteresis", "A0 to B5: Stulov's masses and alpha, each key's felt refitted to Russell and Rossing's f_max at 1 and 4 m/s; the research's strike ratios; re-contact live."),
    ("r10+hr=rr0b+vt=r080", "2R0. The same as a power law", "No hysteresis: the exponent then lands on Russell and Rossing's p_eff (2.2 in the bass), and the onsets are clean."),
    ("r10+hr=rr0sb+vt=rs80", "2S. 2R0 with the voicer's scatter", "Each key's felt 7.5 per cent either way, drawn once (Hall: within 5 to 10 per cent)."),
    (BEST_R, "6R. The best, with the research hammer", "6 with 2R0's hammer in place of 2's, voiced across touch."),
]
def slug(m): return S.slug(m)

def contacts(model, keys=(21, 24, 28, 36, 43, 48, 60)):
    out = {}
    for k in keys:
        c = C10.probe(model, k, 100)["contacts"]; cf = C10.probe(model, k, 127)["contacts"]
        out[str(k)] = {"first_ms": 1000 * (c[0][1] - c[0][0]), "span_ms": 1000 * (c[-1][1] - c[0][0]), "ff_contacts": len(cf)}
    return out

def partials_pp_ff(model, keys=(21, 24)):
    out = {}
    for k in keys:
        for tag, sp in (("pp", 0.5), ("ff", 5.0)):
            y = C10.any_piano(model, [(0.0, 1.5, k, H.vel_of(sp))], 1.5).sum(1); n, top = B7.bandwidth(y, B7.hz(k))
            out["%d-%s" % (k, tag)] = {"partials_40db": n, "highest_hz": top, "l1_less_max_db": S.M4.l1_less_max(y, B7.hz(k), B7.B_law(k))}
    return out

# ---- the nulls ----
_c = contacts("r10", keys=(24,))
assert open(os.path.join(C10.TABLES, "hr_rr0b.txt")).read().count("\n") == 63, "the scoped table stops at B5"
assert _c["24"]["ff_contacts"] >= 1 and _c["24"]["first_ms"] > 1, "the base's C1 touches the string about 4 ms"
assert open(os.path.join(C10.TABLES, "hr_rr0b.txt")).read() != open(os.path.join(C10.TABLES, "hr_rr0sb.txt")).read(), "the scatter changes the table"

def main():
    res = json.load(open(os.path.join(HERE, "results10.json")))
    fits = res["fits"]
    fits["r1"] = F.fit_voicing("r10+hr=rr0b", "r1")
    for name, model in (("r80", "r10+hr=rrb"), ("r080", "r10+hr=rr0b"), ("rs80", "r10+hr=rr0sb")):
        fits[name] = F.fit_voicing(model, name, vels=(80,))
    fits["bestr"] = F.fit_voicing("r10+hr=rr0b+cs=s1+plate=32", "bestr")
    print("fits done", flush=True)
    ph = C.phrase(); lo, lo_s = S7.lows(); oc, oc_s = S7.octaves(); lh, lh_ped, lh_s = S7.left_hand(); tp, tp_s = S8.top_passage()
    S7.C7.AUDIO = C10.AUDIO
    c = res["clips"]
    for m, label, what in R_VARIANTS:
        s = slug(m)
        c["lows-" + s] = S7.clip("lows-" + s, S7.safe(C10.any_piano(m, lo, lo_s), -29), label, "lows", what=what)
        c["oct-" + s] = S7.clip("oct-" + s, S7.safe(C10.any_piano(m, oc, oc_s), -29), label, "oct", what=what)
        c["lh-" + s] = S7.clip("lh-" + s, S7.safe(C10.any_piano(m, lh, lh_s, lh_ped), -23), label, "lh", what=what)
        x = C10.any_piano(m, ph)
        c["alone-" + s] = S7.clip("alone-" + s, C.match(x, -23), label, "alone", what=what)
        c["mono-" + s] = S7.clip("mono-" + s, C.match(S7.fold(x), -23), label + ", in mono", "mono", what="(L + R) / 2 of the clip beside it.")
        c["top-" + s] = S7.clip("top-" + s, S7.safe(C10.any_piano(m, tp, tp_s), -23), label, "top", what=what)
        if m in ("r10+hr=rr0b+vt=r1", BEST_R):
            for dyn, vel in (("pp", 35), ("mf", 70), ("ff", 110)):
                ns, secs = S.middle_run(vel)
                c["mid%s-%s" % (dyn, s)] = S7.clip("mid%s-%s" % (dyn, s), S7.safe(C10.any_piano(m, ns, secs), -29), label, "mid" + dyn, what=what)
        if m != "r10+hr=rr0b+vt=r1":
            for dyn, vel in (("pp", 25), ("ff", 115)):
                ns, secs = S.lows_at(vel)
                c["lows%s-%s" % (dyn, s)] = S7.clip("lows%s-%s" % (dyn, s), S7.safe(C10.any_piano(m, ns, secs), -29), label, "lows" + dyn, what=what)
        if m == BEST_R:
            for k, nm in S.TREBLE.items():
                c["%s-%s" % (nm, s)] = S7.clip("%s-%s" % (nm, s), S7.safe(S.note(m, k, 80, 2.5), -29), label, nm, what=what)
        print("clips", m, flush=True)
    me = res["measures"]
    for m in ("r10+hr=rr0b+vt=r1", BEST_R): me["evenness"][m] = S.evenness(m)
    for m in ("r10+hr=rrb+vt=r80", "r10+hr=rr0b+vt=r080", "r10+hr=rr0sb+vt=rs80"): me["evenness80"][m] = S.evenness(m, vels=(80,))
    for m in ("r10+hr=rrb+vt=r80", "r10+hr=rr0b+vt=r080", "r10+hr=rr0sb+vt=rs80", BEST_R): me["bass"][m] = S.bass(m)
    me["contacts"] = {m: contacts(m) for m in ("r10", "r10+hm=pub", "r10+hr=rrb", "r10+hr=rr0b")}
    me["partials_pp_ff"] = {m: partials_pp_ff(m) for m in ("r10", "r10+hm=pub", "r10+hr=rrb", "r10+hr=rr0b", "r10+hr=rr0sb")}
    me["balance"][BEST_R] = S.balance(BEST_R); me["balance"]["r10+hr=rr0b+vt=r080"] = S.balance("r10+hr=rr0b+vt=r080")
    # The whole-keyboard research hammers, for the clicks they make in the treble (why the renders are scoped to A0-B5).
    tp, tp_s = S8.top_passage(); ph = C.phrase()
    me["clicks_whole"] = {m: {"phrase": S7.clicks_of(C10.any_piano(m, ph), ph), "top": S7.clicks_of(C10.any_piano(m, tp, tp_s), tp)}
                          for m in ("r10+hr=rr+vt=r80", "r10+hr=rr0+vt=r080")}
    print("measures", flush=True)
    for m, _, _ in R_VARIANTS:
        for nm, (notes, secs, ped) in (("phrase", (ph, C.PHRASE_S, ())), ("lh", (lh, lh_s, lh_ped)), ("top", (tp, tp_s, ()))):
            x = C10.any_piano(m, notes, secs, ped); sr = S.M5.side_ratio(x)
            me["stereo"].setdefault(m, {})[nm] = {"worst_side_db_250_5k": max(v for kk, v in sr.items() if 250 <= float(kk) <= 5040),
                                                 "corr": S.M4.corr(x), "mono_loss_db": S.M4.mono_loss(x)}
        me["clicks"][m] = {"phrase": S7.clicks_of(C10.any_piano(m, ph), ph), "lows": S7.clicks_of(C10.any_piano(m, lo, lo_s), lo),
                           "top": S7.clicks_of(C10.any_piano(m, tp, tp_s), tp)}
    print("clicks", json.dumps({m: me["clicks"][m] for m, _, _ in R_VARIANTS}), flush=True)
    import subprocess
    ns = [(0.0, 10.0, 36 + 3 * i, 90) for i in range(16)]
    path = os.path.join(C10.BUILD, "cost.txt"); open(path, "w").write("\n".join("%r %r %d %d" % n for n in ns) + "\n")
    exe = C10.build()
    run = lambda m: min(json.loads(subprocess.run([exe, "cost", C10.full(m), str(C10.FS), "10", path], check=True, capture_output=True, text=True,
                                                  env=C10.env()).stdout)["work"] for _ in range(3))
    base = run("r10"); me["cost_r"] = {"base_per_voice": base / 160}
    for m, _, _ in R_VARIANTS: me["cost_r"][m] = (run(m) - base) / 10
    me["hammer_fit"] = json.load(open(os.path.join(HERE, "hammerR.json")))
    json.dump(res, open(os.path.join(HERE, "results10.json"), "w"), indent=1, default=float)
    print(me["cost_r"], flush=True)

if __name__ == "__main__":
    main()
