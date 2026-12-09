"""Round 25's (2): why our bite (over 2 kHz) builds over 9 ms, and up to 30 ms at E5, where a real string's is there in 2 to 3.

    python3 web/docs/listening/lead-over-bed/piano25/bite25.py     # bite25.json

Each stage between the hammer and the ear is taken out in turn, and the bite read as round 24's diagnosis reads it (diag24.read_note: over
2 kHz, when it first comes within 6 dB of its loudest in the first 50 ms, and its energy's centre), G4 to E5 at mf, at both points:

  - the voice itself, before anything the render adds (the probe2 verb: the bridge force of one voice);
  - the board's own high band fed from the strings' drive instead of its modes (bite25), each mode building over 1/(pi f eta);
  - the sympathetic ring of the undamped strings, G#6 up (halo25), and the room (its early reflections and tail);
  - every pair of those.
"""
import json, os, subprocess, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(LOB, "piano24"))
import common25 as C25
import diag24 as G
FS = C25.FS; KEYS = list(range(67, 77)); AUD = "+mic=audR"; NR = "+-room=studio14+-rm14"
V = [("base", ""), ("board's high band from the strings' drive", "+bite25=1"), ("the sympathetic ring off", "+halo25=-200"), ("the room off", NR),
     ("the ring and the room off", "+halo25=-200" + NR), ("... and the board's high band from the drive", "+halo25=-200+bite25=1" + NR)]
def _j(a):
    ex, mic, k = a; x = C25.any_piano("r25" + ex + mic, [(0.1, 1.2, k, 70)], 1.6); t = G.read_note(x, k)["bands"][2]["timing"]; return a, (t["rise_ms"], t["centre_ms"])
def voice_rise(k, v=70):
    out = os.path.join(C25.BUILD, "bite-%d.f32" % os.getpid())
    subprocess.run([C25.build(), "probe2", C25.full("r25"), str(FS), str(k), str(v), out], check=True, capture_output=True, env=C25.env())
    y = np.fromfile(out, dtype=np.float32).reshape(-1, 4)[:, 3].astype(float); os.remove(out)
    s = int(np.argmax(np.abs(y) > np.abs(y).max() * 1e-3)); t = G.timing(np.concatenate([np.zeros(int(0.03 * FS)), y]), s + int(0.03 * FS), 2000, 16000); return t["rise_ms"], t["centre_ms"]
def main():
    C25.build(); out = {"versions": [], "voice": {}}
    with ProcessPoolExecutor(4) as E: R = dict(E.map(_j, [(ex, mic, k) for _, ex in V for mic in ("", AUD) for k in KEYS]))
    for name, ex in V:
        row = {"name": name, "tokens": ex}
        for pt, mic in (("pl", ""), ("au", AUD)):
            a = np.array([R[(ex, mic, k)] for k in KEYS]); row[pt] = {"rise_med": float(np.median(a[:, 0])), "rise_max": float(a[:, 0].max()), "centre_med": float(np.median(a[:, 1]))}
        out["versions"].append(row)
    for k in KEYS: out["voice"][str(k)] = voice_rise(k)
    r = subprocess.run([C25.build(), "modes", C25.full("r25"), str(FS)], capture_output=True, text=True, env=C25.env(), check=True); d = json.loads(r.stdout)
    f, eta = np.array(d["f"]), np.array(d["eta"]); out["board"] = []
    for lo, hi in ((500, 1000), (1000, 2000), (2000, 4000), (4000, 8000)):
        m = (f >= lo) & (f < hi); tau = 1 / (np.pi * f[m] * eta[m]); out["board"].append([lo, hi, int(m.sum()), float(np.median(eta[m])), float(1000 * np.median(tau))])
    json.dump(out, open(os.path.join(HERE, "bite25.json"), "w"), indent=1); print(json.dumps(out["versions"], indent=0)[:1500])
if __name__ == "__main__": main()
