"""Round 32: A2's fix - the board's peak at 219.9 Hz (A2's second partial, A3's fundamental) cut at the point, and A2's and A3's plain
levels re-solved to their neighbours' loudness on a short note (the trill's 0.16 s; a solve over 0.8 s left trill steps of 4 dB), so their trims (and with them their attacks) come back up.

    python3 web/docs/listening/lead-over-bed/piano32/a2fix32.py     # a2fix32.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano30")); import study32 as T, sweep30 as W
CUT = {"player": (-12.0, 219.9, 25.0), "audience": (-5.0, 219.9, 25.0)}
def loud(model, k, sw):   # a short note's loudness, as the trill hears it: 0.16 s held, its first 0.16 s
    x = W.render(model, k, sw, 70, 0.6); i = int(T.M.ON * W.FS); return T.C25.C.lufs(x[i:i + int(0.16 * W.FS)]) if False else T.S.C25.C.lufs(x[i:i + int(0.16 * W.FS)])
def main():
    out = {}
    for pt, model in (("player", T.M.MODEL), ("audience", T.M.AUD)):
        c = CUT[pt]; base = T.BASE + ",33=%g,34=%g,35=%g" % c; g = {45: 0.0, 57: 0.0}
        ref = {45: 0.5 * (loud(model, 44, base) + loud(model, 46, base)), 57: 0.5 * (loud(model, 56, base) + loud(model, 58, base))}
        for _ in range(3):
            sw = base + ",36=%.3f,37=%.3f" % (g[45], g[57])
            for k in (45, 57): g[k] += ref[k] - loud(model, k, sw)
        sw = base + ",36=%.3f,37=%.3f" % (g[45], g[57]); r = {"switches": sw, "cut": c, "levels": {"A2": g[45], "A3": g[57]}}
        for name, s2 in (("base", T.BASE), ("fix", sw)):
            m = {}
            for k in (44, 45, 46, 56, 57, 58):
                a = W.key_full(model, k, s2, 70); x = W.render(model, k, "15=1," + s2, 70, 1.0).mean(1)
                m[T.M.nm(k)] = {"thud_solo": T.M.lowband(x, k) - T.M.read(x)["body"], "onset": a["onset"], "loud": a["loud"], "bright": a["bright"]}
            m["trill"] = {p: T.S.trill(model, s2, a, b)["mean |step|"] for p, (a, b) in (("G#2-A2", (44, 45)), ("A2-A#2", (45, 46)), ("G#3-A3", (56, 57)), ("A3-A#3", (57, 58)))}
            r[name] = m
            print(pt, name, " ".join("%s thud %.1f onset %.1f loud %.1f" % (k, v["thud_solo"], v["onset"], v["loud"]) for k, v in m.items() if k != "trill"), {p: round(v, 1) for p, v in m["trill"].items()}, flush=True)
        out[pt] = r
    json.dump(out, open(os.path.join(HERE, "a2fix32.json"), "w"), indent=1, default=float)
if __name__ == "__main__": main()
