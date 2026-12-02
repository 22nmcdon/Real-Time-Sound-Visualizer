"""Round 2's diagnosis (2 Dec): what the owner heard as round 1's onsets cutting or peaking.

    python3 web/docs/listening/orbit-excite/diag.py          diag.json
    python3 web/docs/listening/orbit-excite/diag.py round2   (after study2.py) round 2 through the limiter, into diag.json

For each of round 1's blind clips, against the none clip of its round: the
onset's crest (peak over RMS, the first 50 ms of each note-on), the largest
sample-to-sample step there, whether the dry dips (Orbit's trim), what the
output limiter does at each onset (its gain reduction read every millisecond),
what the -20 dB RMS matching did to the clip, and what the 64 kb/s MP3 did
to it (the decoded file against what was encoded).
"""
import json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import build2
import study as S
C.RENDER.update(build2.build())

FS = C.FS
R1 = json.load(open(os.path.join(HERE, "results.json")))
S.LEVEL.update(R1["levels"])

def onsets(phrase):
    ev, _ = S.PHRASE[phrase]()
    return sorted({round(a, 4) for a, b, n, v in ev})

def run_full(lines, renderer, env):
    """The heard pair, the pair before the limiter, and the limiter's reduction every millisecond (dB, the core's own reading)."""
    tag = "dg%d" % os.getpid()
    paths = {w: os.path.join(C.BUILD, "%s-%s.f32" % (tag, w)) for w in ("heard", "prelimit")}
    out = []
    for l in lines:
        if l[0] == "record" and len(l) == 3:
            out += [["record", "heard", paths["heard"]], ["record", "prelimit", paths["prelimit"]], ["every", 0.001, "limiter"]]
        elif l[0] == "record":
            out += [["record", "heard"], ["record", "prelimit"], ["every", 0]]
        else: out.append(l)
    sp = os.path.join(C.BUILD, tag + ".txt")
    open(sp, "w").write("\n".join(json.dumps(l) for l in out) + "\n")
    full = {k: v for k, v in os.environ.items() if not k.startswith("PROTO_")}
    full.update({k: str(v) for k, v in (env or {}).items()})
    r = subprocess.run([C.RENDER[renderer], sp], check=True, capture_output=True, text=True, env=full)
    red = []
    t = None
    for line in r.stdout.splitlines():
        if line.startswith("at "): t = float(line.split()[1])
        elif line.startswith("limiter "): red.append((t, float(line.split()[1])))
    x = {w: np.fromfile(p, dtype=np.float32).reshape(-1, 2).astype(np.float64) for w, p in paths.items()}
    for p in paths.values(): os.remove(p)
    os.remove(sp)
    return x["heard"], x["prelimit"], np.array(red)

def mp3_roundtrip(y):
    wav = os.path.join(C.BUILD, "rt%d.wav" % os.getpid()); mp3 = wav[:-4] + ".mp3"; back = wav[:-4] + ".f32"
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "64k", mp3], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-f", "f32le", "-ac", "2", "-ar", str(FS), back], check=True)
    z = np.fromfile(back, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    for p in (wav, mp3, back): os.remove(p)
    # The encoder's delay: align by cross-correlation on the first second.
    a, b = y[:FS, 0], z[:FS + 4000, 0]
    lag = int(np.argmax(np.correlate(b, a, "valid"))) if len(b) > len(a) else 0
    z = z[lag:lag + len(y)]
    return np.pad(z, ((0, len(y) - len(z)), (0, 0)))

def db(v): return round(20 * np.log10(max(v, 1e-9)), 2)

def onset_stats(x, ts, win=0.050):
    """Over every onset's first `win` seconds: the largest peak, its crest (peak over that window's RMS), the largest step."""
    pk, crest, step = 0, -99, 0
    for t in ts:
        seg = x[int(t * FS):int((t + win) * FS)]
        p = np.abs(seg).max(); rms = np.sqrt(np.mean(seg ** 2))
        pk = max(pk, p); crest = max(crest, db(p / max(rms, 1e-12)))
        step = max(step, np.abs(np.diff(x[int(t * FS) - 2:int((t + win) * FS)], axis=0)).max())
    return pk, crest, step

def body_rms(x, ts, a=0.15, b=0.40):
    """The notes' bodies: from 150 to 400 ms after each onset, past any burst."""
    return np.sqrt(np.mean(np.concatenate([x[int((t + a) * FS):int((t + b) * FS)] for t in ts]) ** 2))

PRE = 3.0  # the limiter starts from a state of its own and takes about 3 s of silence to leave it

def clip_diag(sound, phrase, ring, colour, env, renderer="proto"):
    L, end = S.script(sound, phrase, ring, colour)
    rend = renderer if env else "stock"
    heard, pre, red = run_full([[l[0], round(l[1] + PRE, 4)] if l[0] == "to" else l for l in L], rend, env)
    heard, pre = heard[int(PRE * FS):], pre[int(PRE * FS):]
    red = red[red[:, 0] >= PRE] - [PRE, 0]
    ts = onsets(phrase)
    g = S.gain_for(pre, end)
    g_rms = 10 ** ((-20 - C.loud(pre, 0.2, end)) / 20)
    y = np.clip(pre * g, -1, 1)
    z = mp3_roundtrip(y)
    pk, crest, step = onset_stats(pre, ts)
    _, crest_y, step_y = onset_stats(y, ts)
    # the MP3: its error in the 20 ms before each onset (pre-echo) and over the first 50 ms, against the signal there
    pre_echo = max(db(np.sqrt(np.mean((z - y)[int((t - .02) * FS):int(t * FS)] ** 2)) + 1e-12) for t in ts)
    err50 = max(db(np.sqrt(np.mean((z - y)[int(t * FS):int((t + .05) * FS)] ** 2)) /
                   max(np.sqrt(np.mean(y[int(t * FS):int((t + .05) * FS)] ** 2)), 1e-12)) for t in ts)
    # the limiter: its deepest reduction within 60 ms of each onset, and anywhere
    lim_on = min([red[(red[:, 0] >= t) & (red[:, 0] < t + 0.06), 1].min() for t in ts] + [0]) if len(red) else 0
    return dict(peak=db(pk), crest=crest, step=db(step), crest_matched=crest_y, step_matched=db(step_y),
                body=db(body_rms(pre, ts)), body_matched=db(body_rms(y, ts)), first5=db(max(np.sqrt(np.mean(pre[int(t * FS):int((t + .005) * FS)] ** 2)) for t in ts)),
                gain=db(g), gain_rms_only=db(g_rms), capped=bool(g < g_rms * 0.999), peak_matched=db(np.abs(y).max()),
                clipped=int((np.abs(pre * g) > 1).sum()),
                mp3_peak=db(np.abs(z).max()), mp3_over=int((np.abs(z) >= 0.999).sum()), mp3_preecho=pre_echo, mp3_err50=err50,
                limiter_onset=round(lim_on, 2), limiter_any=round(float(red[:, 1].min()), 2) if len(red) else 0,
                heard_peak=db(np.abs(heard).max()))

def round2():
    """Round 2's candidates as the instrument would play them: the limiter at each onset, and the peak before it."""
    import build2, study2 as T
    R2 = json.load(open(os.path.join(HERE, "results2.json")))
    T.LEVEL.update(R2["levels"]); T.TRIMB.update(R2["trimb"])
    out = {}
    for i, row in enumerate(T.ROWS):
        for k in T.ORDER:
            d = clip_diag(*row, T.env_of(k), renderer="proto2")
            out["%d %s" % (i, k)] = {x: d[x] for x in ("peak", "crest", "limiter_onset", "heard_peak", "first5")}
            print(i, k, out["%d %s" % (i, k)], flush=True)
    d = json.load(open(os.path.join(HERE, "diag.json")))
    d["round2"] = out
    json.dump(d, open(os.path.join(HERE, "diag.json"), "w"), indent=1)

def main():
    if sys.argv[1:] == ["round2"]: return round2()
    out = {"blind": {}, "dry": {}}
    for i, (snd, phr, ring, col) in enumerate(S.BLIND):
        rows = {}
        for letter, kind in R1["letters"][str(i)]:
            rows[kind] = dict(clip_diag(snd, phr, ring, col, S.env_for(kind, snd)), letter=letter)
            print(i, letter, kind, rows[kind], flush=True)
        out["blind"][str(i)] = rows
        out["dry"][str(i)] = clip_diag(snd, phr, 0, 50, None)
    json.dump(out, open(os.path.join(HERE, "diag.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
