"""Round 34: one smooth hammer law (switch 49), written as the table hr_s34 that plays.

    python3 web/docs/listening/lead-over-bed/piano34/hammer34.py [ALPHA]   # tables/hr_s34.txt, hammer34.json (rebuilds the engine)

The base's hammer (round 15's hr_lt15, with topHard multiplying K above C5 by up to 32 and topLight swapping in another mass) steps in its
contact time at the string-count breaks (G#1, C#3) and at round 15's splice (C6), which round 29's switch 24 crossfades and re-levels
key by key. Here every key follows the same design curves:
  - its effective contact at v80 (impulse over peak force, first 10 ms): a cubic in key through the new base's (log), so the brightness stays where
    the owner liked it (the lowest octave included), without the steps;
  - its felt exponent p: a quadratic through the table's;
  - its mass: a quadratic through the mass that plays today (the table's, with topLight's blend);
  - its strike ratio: a cubic through the table's;
  - its felt's hysteresis alpha (Stulov's F = K (u^p + alpha d(u^p)/dt)): one value for every key (the argument; 0 is the table's);
  - its K: solved so that its effective contact meets the curve - the same rule at every key, three passes of the engine itself (its
    first contact read from the voice's hammer force, the review's voice dump).
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano33")); import measure33 as M
PASSES = 9
S = "/tmp/claude-0/s/881650502438/scratchpad/r33"; B34 = "24=2,28=2,39=2,40=2"; KEYS = list(range(21, 109))
def first_contact(args):
    k, sw, vel = args; d = os.path.join(S, "hd"); os.makedirs(d, exist_ok=True); tag = "%d_%d_%d" % (k, vel, os.getpid())
    n = os.path.join(d, "n%s.txt" % tag); open(n, "w").write("0.1 0.5 %d %d\n" % (k, vel)); vf = os.path.join(d, "v%s.f32" % tag)
    subprocess.run([S + "/dump/apidump", M.MODEL, "48000", "0.4", n, os.path.join(d, "o%s.f32" % tag), "128", sw], check=True, env=dict(os.environ, VOICEDUMP=vf))
    F = np.fromfile(vf, np.float32).reshape(-1, 3)[:, 1].astype(float); on = np.nonzero(F > 0)[0]
    if not len(on): return 0.0, 0.0
    # The hammer's effective duration: its impulse over its peak force, over the first 10 ms from its first touch. The first contact's own
    # length is not continuous in K in the bass (a wave back from the agraffe can strike the hammer again before it leaves, and two contacts
    # merge or part: A1's 4.0 ms against G#1's 2.3 on the base), so no smooth K can follow it; the effective duration can.
    seg = F[on[0]:on[0] + 480]; return float(seg.sum() / seg.max() / 48000 * 1000), float(F.max())
def measure(sw, vel=80):
    from multiprocessing import Pool
    with Pool(4) as p: return dict(zip(KEYS, p.map(first_contact, [(k, sw, vel) for k in KEYS])))
def rebuild():
    subprocess.run([sys.executable, os.path.join(LOB, "piano26", "build.py")], check=True, capture_output=True)
    subprocess.run([S + "/mkdump.sh"], check=True, capture_output=True)
def hammerMass(k):
    return float(np.clip(np.interp(k, [36, 60, 96], [4.9e-3, 2.97e-3, 2.2e-3]), 2.0e-3, 7.0e-3))
def main(alpha):
    T = np.loadtxt(os.path.join(LOB, "piano25", "tables", "hr_lt15.txt")); k = T[:, 0]; x = (k - 64.5) / 43.5
    played_m = np.array([m * (1 - min(1, (kk - 72) / 24)) + hammerMass(kk) * min(1, (kk - 72) / 24) if kk > 72 else m for kk, m in zip(k, T[:, 4])])
    played_K = np.array([K * 10 ** (1.5 * (kk - 72) / 36) if kk > 72 else K for kk, K in zip(k, T[:, 1])])
    base = measure(B34); tau0 = np.array([base[kk][0] for kk in KEYS])
    tau_law = np.exp(np.polyval(np.polyfit(x, np.log(tau0), 3), x))
    p_law = np.polyval(np.polyfit(x, T[:, 2], 2), x); m_law = np.polyval(np.polyfit(x, played_m, 2), x); s_law = np.polyval(np.polyfit(x, T[:, 5], 3), x)
    F1 = np.log10(played_K * 1e-3 ** T[:, 2]); K = 10 ** np.polyval(np.polyfit(x, F1, 3), x) / 1e-3 ** p_law
    hist = []
    for it in range(PASSES):
        np.savetxt(os.path.join(HERE, "tables", "hr_s34.txt"), np.column_stack([k, K, p_law, np.full_like(k, alpha), m_law, s_law]), fmt=["%d", "%.6g", "%.5f", "%.3g", "%.6f", "%.5f"])
        rebuild(); got = measure(B34 + ",49=1"); tau = np.array([got[kk][0] for kk in KEYS])
        err = np.log(tau / tau_law); hist.append(float(np.abs(err).max())); print("pass %d: largest contact error %.1f%% at %s" % (it, 100 * (np.exp(np.abs(err).max()) - 1), M.nm(KEYS[int(np.argmax(np.abs(err)))])), flush=True)
        if it == PASSES - 1: break
        K = K * (tau / tau_law) ** (0.5 * (p_law + 1))   # half the step: a first contact is not quite a power of K near the string-count breaks
    steps = lambda t: float(np.max(np.abs(np.diff(np.log(t)))))
    out = {"alpha": alpha, "passes_largest_error": hist, "contact_law_ms": dict(zip(map(M.nm, KEYS), tau_law.tolist())),
           "contact_base_ms": dict(zip(map(M.nm, KEYS), tau0.tolist())), "contact_new_ms": dict(zip(map(M.nm, KEYS), tau.tolist())),
           "largest_neighbour_step_base": steps(tau0), "largest_neighbour_step_new": steps(tau),
           "peak_base_N": {M.nm(kk): base[kk][1] for kk in KEYS}, "peak_new_N": {M.nm(kk): got[kk][1] for kk in KEYS}}
    json.dump(out, open(os.path.join(HERE, "hammer34.json"), "w"), indent=1)
    print("largest neighbour step in first contact: base %.0f%%, new %.0f%%" % (100 * (np.exp(out["largest_neighbour_step_base"]) - 1), 100 * (np.exp(out["largest_neighbour_step_new"]) - 1)))
    for kk in (21, 24, 31, 32, 33, 47, 48, 49, 60, 72, 83, 84, 85, 96, 108):
        print("%-4s base %.2f ms %.1f N | new %.2f ms %.1f N" % (M.nm(kk), base[kk][0], base[kk][1], got[kk][0], got[kk][1]))
if __name__ == "__main__": main(float(sys.argv[1]) if len(sys.argv) > 1 else 0.0)
