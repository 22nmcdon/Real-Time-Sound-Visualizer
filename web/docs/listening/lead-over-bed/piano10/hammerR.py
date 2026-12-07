"""Round 10's research hammer (research-hammers.md): Stulov's backbone refitted to voiced hammers, key by key.

    python3 web/docs/listening/lead-over-bed/piano10/hammerR.py      # tables/hr_rr.txt (and hr_rrs.txt, the scatter), hammerR.json

- Backbone: Stulov's 2008 laws for the mass m(n) and the retarded time alpha(n) of his three-parameter felt,
  F = Q0 (u^p + alpha d(u^p)/dt), n the key from 1 (A0) to 88 (C8).
- Refit: at Russell and Rossing's thirteen keys, A0 to F7, Q0 and p are solved so that the hammer thrown against a rigid
  target - as they measured it - has f_max at 1 and 4 m/s equal to their a v^b. f_max is where f |F(f)| of the force
  pulse peaks: the best-excited frequency of their residual shock spectra (Stulov's unvoiced A0 hammer reads 710 Hz at
  1 m/s this way, against their voiced 763).
- Between and beyond those keys the felt is interpolated as the force at 0.5 mm and at 1 mm, in log (never raw K across
  different p: the research), and K and p solved back from the two forces key by key.
- Strike ratio (research 1e): 0.13 at A0 falling to 0.12 at C5, then down to 1/20 at C8, monotonic.
- On the strings: the whole hammer drives every string of the key, each string meeting the full felt, which is Stulov's
  mass divided by the strings with each string its own felt; contact is kept live two round trips after a separation.
- The scatter (a separate change): each key's K times 1 +- 7.5 per cent, drawn once (Hall: technicians hold stiffness
  within 5 to 10 per cent), on the power-law fit.
- Scoped to A0-B5 for the renders ("b"): above, round 3's voiced treble hammer (see main).
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
RR = [("A0", 1, 763.2, 0.41), ("D1", 6, 732.3, 0.39), ("A1", 13, 639.7, 0.41), ("D2", 18, 746.6, 0.36), ("A2", 25, 723.2, 0.40),
      ("D3", 30, 749.6, 0.44), ("A3", 37, 755.6, 0.46), ("D4", 42, 849.1, 0.40), ("A4", 49, 827.1, 0.46), ("A5", 61, 992.6, 0.48),
      ("A6", 73, 1147.0, 0.50), ("D7", 78, 1261.9, 0.64), ("F7", 81, 1306.9, 0.62)]
def mass(n): return (11.074 - 0.074 * n + 1e-4 * n * n) * 1e-3
def alpha(n): return (259.5 - 0.58 * n + 6.6e-2 * n ** 2 - 1.25e-3 * n ** 3 + 1.172e-5 * n ** 4) * 1e-6
def beta(n):
    if n <= 52: return 0.13 - 0.01 * (n - 1) / 51
    return 0.12 * (0.05 / 0.12) ** ((n - 52) / 36)

def pulse(m, K, p, al, v0, dt=5e-7):
    x, v, upp, F, out = 0.0, v0, 0.0, 0.0, []
    for i in range(400000):
        v -= F / m * dt; x += v * dt
        if x <= 0 and i > 0: break
        up = x ** p if x > 0 else 0.0
        F = max(0.0, K * (up + al * (up - upp) / dt)); upp = up; out.append(F)
    return np.array(out), dt
def fmax(m, K, p, al, v0):
    f, dt = pulse(m, K, p, al, v0); N = 1 << 17
    X = np.abs(np.fft.rfft(f, N)); fr = np.fft.rfftfreq(N, dt); sel = (fr > 50) & (fr < 20000)
    return float(fr[sel][np.argmax((fr * X)[sel])])

def solve(n, a, b, hyst=True):
    """Q0 (N/m^p) and p such that fmax(1) = a and fmax(4) = a 4^b, mass Stulov's, alpha Stulov's or nought."""
    m, al = mass(n), alpha(n) if hyst else 0.0
    def q_for(p):
        lo, hi = 0.0, 40.0                  # log10 K in N/m^p
        for _ in range(26):
            mid = 0.5 * (lo + hi); (lo, hi) = (mid, hi) if fmax(m, 10 ** mid, p, al, 1.0) < a else (lo, mid)
        return 10 ** (0.5 * (lo + hi))
    plo, phi_ = 1.3, 7.0
    for _ in range(12):
        p = 0.5 * (plo + phi_); K = q_for(p)
        (plo, phi_) = (p, phi_) if fmax(m, K, p, al, 4.0) < a * 4 ** b else (plo, p)
    p = 0.5 * (plo + phi_); K = q_for(p)
    return K, p, fmax(m, K, p, al, 1.0), fmax(m, K, p, al, 4.0)

# ---- the nulls ----
# The force law reproduces the research's table (Stulov's A0 at 0.5 mm, 14.5 N); a stiffer felt must read a higher f_max.
assert abs(183 * math.exp(0.045) * 1000 ** 3.715 * 0.0005 ** 3.715 - 14.5) < 0.5, "Stulov's law at A0, 0.5 mm"
assert fmax(0.011, 1e14, 3.0, 2.6e-4, 1.0) > fmax(0.011, 1e13, 3.0, 2.6e-4, 1.0), "a stiffer felt is brighter"

def main():
    out = {}
    for tag, hyst in (("rr", True), ("rr0", False)):
        out[tag] = fit(tag, hyst)
    json.dump(out, open(os.path.join(HERE, "hammerR.json"), "w"), indent=1)

def fit(tag, hyst):
    """tag "rr": Stulov's alpha, p refitted (the research's recommendations 1 and 3); "rr0": a plain power law, alpha nought,
    whose p then lands on Russell and Rossing's p_eff (b = (p - 1) / (p + 1)), which with alpha it cannot."""
    rows = []
    for name, n, a, b in RR:
        K, p, f1, f4 = solve(n, a, b, hyst)
        rows.append({"note": name, "n": n, "K": K, "p": p, "f1": f1, "f4": f4, "a": a, "b": b, "b_got": math.log(f4 / f1) / math.log(4),
                     "b_power_law": (p - 1) / (p + 1), "F05": K * 0.0005 ** p, "F1": K * 0.001 ** p})
        print(name, "p %.2f  f_max %.0f / %.0f Hz (R&R %.0f / %.0f)  b %.2f (R&R %.2f, (p-1)/(p+1) %.2f)  F at 0.5 / 1 mm %.1f / %.1f N" % (
            p, f1, f4, a, a * 4 ** b, rows[-1]["b_got"], b, rows[-1]["b_power_law"], rows[-1]["F05"], rows[-1]["F1"]), flush=True)
    ns = np.array([r["n"] for r in rows]); l05 = np.log([r["F05"] for r in rows]); l1 = np.log([r["F1"] for r in rows])
    rng = np.random.default_rng(10)
    scatter = 1 + 0.075 * (2 * rng.random(88) - 1)
    # Written whole ("rr", "rr0") and scoped to A0-B5 ("rrb", "rr0b"), the keys above keeping round 3's voiced treble hammer:
    # whole, the treble's contact is 0.23 ms, eleven samples, and its onsets trip the core's click rule (34 in the top
    # passage with alpha, 8 without, where the felt is carried past F7, the last key fitted). "rr0sb" is rr0b scattered.
    for name, sc, top in ((tag, np.ones(88), 108), (tag + "b", np.ones(88), 83)) + (((tag + "sb", scatter, 83),) if not hyst else ()):
        with open(os.path.join(HERE, "tables", "hr_%s.txt" % name), "w") as f:
            for n in range(1, top - 19):
                # inside the fitted keys, interpolated; past F7, the last two keys' trend carried on
                F05 = math.exp(np.interp(n, ns, l05) if n <= ns[-1] else l05[-1] + (l05[-1] - l05[-2]) / (ns[-1] - ns[-2]) * (n - ns[-1]))
                F1 = math.exp(np.interp(n, ns, l1) if n <= ns[-1] else l1[-1] + (l1[-1] - l1[-2]) / (ns[-1] - ns[-2]) * (n - ns[-1]))
                p = math.log(F1 / F05) / math.log(2); K = F1 / 0.001 ** p
                f.write("%d %.6g %.4f %.4g %.5f %.5f\n" % (n + 20, K * sc[n - 1], p, alpha(n) if hyst else 0.0, mass(n), beta(n)))
    return {"fit": rows, "scatter": scatter.tolist()}

if __name__ == "__main__":
    main()
