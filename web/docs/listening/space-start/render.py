"""What Space's switch should give when it has nothing to put back (30 Nov).

Space's switch is a view over its values, as the Plane's is (CLAUDE.md, the
rack): off takes Width, Turn, Swing and Offset to rest and keeps them, on puts
them back, and with nothing kept it gives a start - chosen here by measuring,
as web/docs/listening/plane-start/ chose the Plane's.

Four candidates, each a player would hear and see at once:

  width    Width 130: the side up, the middle kept; wider in the ears and on the
           screen, and the mono sum never changes.
  turn     Turn 20 degrees right: the sound panned at constant power and the figure
           leant; the mono sum down a little.
  swing    Swing 0.10 Hz: the turn swinging slowly between the speakers, within 45
           degrees; moving, which with Scan reading the figure can keep a held
           note moving.
  offset   Offset 2 ms: the right channel late, a line opened into an ellipse; a
           comb in mono, its first notch at 250 Hz.

Over every bank preset, each probe as honestytest.py gives it (one note, a
hand at a time in a split, the fifths and the crossed hands' pair), rendered
offline by the core (core/tests/tools/render_cpp.cpp, the instrument itself)
from the bank's setups, with the key at two landings, and measured four ways:

- the heading, as honestytest.py measures it since 30 Nov: both of the
  picture's lanes, their band powers added, so a turn alone does not read as
  movement; a candidate that takes a probe out of its heading on either
  landing is marked;
- heard: the distance between the candidate's heard spectrum and the preset's
  own, held and settled (the last three seconds), both ears' powers added on
  honestytest's forty-eight bands - a linear move changes no band unless the
  loop is reading the figure - and how far each ear's level moved, in dB;
- seen: how far the figure moved, the RMS of the drawn pair's difference over
  the RMS of the preset's own;
- mono: how far the mono sum's level moved, in dB, which is Space's one risk.

Writes results.json beside this file.

Chosen (30 Nov): Width 130. No candidate kept every heading on both landings,
which since 17 Nov is not a rule (a preset answers to its heading as shipped,
and a module it does not contain may take it under the other one). Width took
one probe out, Tines at the radius, the one Settled preset with the Plane's
clip on, whose clipped figure under Scan moves with any change to the figure -
Widths of 110, 115, 120 and 125 took it into Breathing too. The Turn took the
Tine piano out, the swing four presets, and the Offset one, at a cost of 3.6 dB
to the mono sum on average (9.3 at worst). Width moves the figure (0.38 of its
own size) and both ears (0.84 dB), leaves the mono sum as it is (moved 0.07 dB
on average, and only through the loop), and turns the first knob on the line,
so a player sees what the switch did.

    python3 web/docs/listening/space-start/render.py
"""
import base64, json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "listening", "space-start")
EXE = os.path.join(BUILD, "render_cpp")
RATE = 44100
HOLD, AFTER = 10.0, 4.5
N, GAP = 4096, RATE // 4
LANDINGS = [0.9, 1.5]

CANDIDATES = {
    "width": {"spaceWidth": 130},
    "turn": {"spaceTurn": 20},
    "swing": {"spaceSwing": 10},
    "offset": {"spaceOffset": 20},
}
RULES = {
    "Still": lambda m: m["most"] < 0.005,
    "Settled": lambda m: m["early"] >= 0.008 and m["late"] <= 0.015 and m["late"] <= m["early"] / 2,
    "Breathing": lambda m: m["late"] >= 0.019 and m["afterRms"] < 0.005,
}


def bank():
    text = open(os.path.join(CORE, "include", "scope", "presets.h")).read()
    lib = json.loads("".join(re.findall(r'R"preset\((.*?)\)preset"', text, re.S)))
    return [(sec[0], e[0], e[1]) for sec in lib for e in sec[1]]


def probes(name, setup):
    if name == "Crossed hands": return [[48, 67]]
    if name == "Turning fifths": return [[48, 55]]
    if setup.get("layers") == "split": return [[36], [67]]
    return [[60]]


def code(setup):
    return base64.b64encode(json.dumps(dict(setup, v=15)).encode()).decode().rstrip("=")


def render(setup, notes, at, tag):
    lanes, heard = os.path.join(BUILD, "l-%s.f32" % tag), os.path.join(BUILD, "h-%s.f32" % tag)
    script = os.path.join(BUILD, "s-%s.txt" % tag)
    lines = ([["make", RATE, code(setup)], ["record", "lanes", lanes], ["record", "heard", heard], ["to", at]]
             + [["midi", 0x90, n, 100] for n in notes] + [["to", at + HOLD]] + [["midi", 0x80, n, 0] for n in notes]
             + [["to", at + HOLD + AFTER + 0.1], ["record", "lanes"], ["record", "heard"]])
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([EXE, script], check=True, capture_output=True)
    l = np.fromfile(lanes, dtype=np.float32).reshape(-1, 6).astype(np.float64)
    h = np.fromfile(heard, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    for p in (lanes, heard, script): os.remove(p)
    on = int(round(at * RATE))
    return l[on:], h[on:]


_f = np.arange(N // 2) * 44100 / N
BAND = np.full(N // 2, -1)
BAND[1:] = np.where(_f[1:] >= 40, np.minimum(47, np.floor(np.log2(np.maximum(_f[1:], 1e-9) / 40) * 5)), -1)
HANN = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / (N - 1))


def spectrum(x, y):
    p = np.abs(np.fft.fft(x * HANN)[:N // 2]) ** 2 + np.abs(np.fft.fft(y * HANN)[:N // 2]) ** 2
    b = np.bincount(BAND[BAND >= 0].astype(int), weights=p[BAND >= 0], minlength=48)
    t = b.sum()
    return np.sqrt(b / t) if t > 0 else b


def mean(xs): return sum(xs) / len(xs) if xs else 0.0


def summary(lanes):
    """honestytest.py's readings and summary, both lanes since 30 Nov."""
    l, r = lanes[:, 0] + lanes[:, 2], lanes[:, 1] + lanes[:, 3]
    out = []
    for k in range(1, int(RATE * (HOLD + AFTER)) // GAP + 1):
        end, t = k * GAP, k * GAP / RATE
        if end - N - GAP < 0: continue
        w, v = l[end - N - GAP:end], r[end - N - GAP:end]
        move = float(np.sqrt(((spectrum(w[GAP:], v[GAP:]) - spectrum(w[:N], v[:N])) ** 2).sum()))
        out.append({"t": t, "phase": "held" if t <= HOLD else "after", "move": move,
                    "rms": float(np.sqrt(((w[GAP:] ** 2 + v[GAP:] ** 2) / 2).mean()))})
    held = [s for s in out if s["phase"] == "held"]
    after = [s for s in out if s["phase"] == "after" and s["t"] >= HOLD + 2.5]
    return {"early": mean([s["move"] for s in held if 0.3 <= s["t"] < 2.0]),
            "late": mean([s["move"] for s in held if s["t"] >= HOLD - 3.0]),
            "most": max([s["move"] for s in held if s["t"] >= 0.5] or [0.0]),
            "afterRms": mean([s["rms"] for s in after])}


def compare(dry, wet):
    (dl, dh), (wl, wh) = dry, wet
    a, b = int((HOLD - 3) * RATE), int(HOLD * RATE)
    d, w = dh[a:b], wh[a:b]
    dist = mean([float(np.linalg.norm(spectrum(w[k:k + N, 0], w[k:k + N, 1]) - spectrum(d[k:k + N, 0], d[k:k + N, 1])))
                 for k in range(0, len(d) - N, RATE // 4)])
    db = lambda x: 10 * math.log10(max(1e-24, float(np.mean(x ** 2))))
    level = [db(w[:, c]) - db(d[:, c]) for c in (0, 1)]
    mono = db((w[:, 0] + w[:, 1]) / 2) - db((d[:, 0] + d[:, 1]) / 2)
    df, wf = (dl[a:b, 0:2] + dl[a:b, 2:4]), (wl[a:b, 0:2] + wl[a:b, 2:4])
    seen = float(np.sqrt(np.mean(np.sum((wf - df) ** 2, axis=1))) / max(1e-12, np.sqrt(np.mean(np.sum(df ** 2, axis=1)))))
    return {"heard": round(dist, 4), "levelDbL": round(level[0], 2), "levelDbR": round(level[1], 2),
            "monoDb": round(mono, 2), "seen": round(seen, 4)}


def job(args):
    heading, name, setup, notes, cand, k = args
    s = dict(setup, **(CANDIDATES[cand] if cand else {}))
    return render(s, notes, LANDINGS[k], "%s-%s-%s-%d" % (re.sub(r"\W", "", name), "-".join(map(str, notes)), cand or "off", k))


def main():
    os.makedirs(BUILD, exist_ok=True)
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(CORE, "include"), "-I", os.path.join(CORE, "tests", "tools"),
                    os.path.join(CORE, "tests", "tools", "render_cpp.cpp"), "-o", EXE], check=True)
    rows = [(h, n, s, notes) for h, n, s in bank() for notes in probes(n, s)]
    jobs = [(h, n, s, notes, c, k) for h, n, s, notes in rows for c in [None] + list(CANDIDATES) for k in range(len(LANDINGS))]
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(job, jobs))
    renders = {(j[1], tuple(j[3]), j[4], j[5]): g for j, g in zip(jobs, got)}
    results = {"candidates": CANDIDATES, "probes": []}
    for heading, name, setup, notes in rows:
        probe = {"heading": heading, "name": name, "notes": notes, "runs": {}}
        for cand in [None] + list(CANDIDATES):
            ms = [summary(renders[(name, tuple(notes), cand, k)][0]) for k in range(len(LANDINGS))]
            verdicts = [[h for h, rule in RULES.items() if rule(m)] for m in ms]
            run = {"late": [round(m["late"], 4) for m in ms], "verdicts": verdicts, "keeps": all(v == [heading] for v in verdicts)}
            if cand: run.update(compare(renders[(name, tuple(notes), None, 0)], renders[(name, tuple(notes), cand, 0)]))
            probe["runs"][cand or "off"] = run
        print(heading, name, notes, json.dumps({k: {kk: vv for kk, vv in r.items() if kk != "verdicts"} for k, r in probe["runs"].items()}))
        results["probes"].append(probe)
    def score(cand):
        runs = [p["runs"][cand] for p in results["probes"]]
        return {"keepsEveryHeading": all(r["keeps"] for r in runs),
                "lost": ["%s %s" % (p["name"], p["notes"]) for p in results["probes"] if not p["runs"][cand]["keeps"]],
                "heard": round(mean([r["heard"] for r in runs]), 4),
                "levelDb": round(mean([(abs(r["levelDbL"]) + abs(r["levelDbR"])) / 2 for r in runs]), 2),
                "monoDb": round(mean([r["monoDb"] for r in runs]), 2), "worstMonoDb": round(min(r["monoDb"] for r in runs), 2),
                "seen": round(mean([r["seen"] for r in runs]), 4)}
    results["scores"] = {c: score(c) for c in CANDIDATES}
    results["offKeeps"] = all(p["runs"]["off"]["keeps"] for p in results["probes"])
    with open(os.path.join(HERE, "results.json"), "w") as f: json.dump(results, f, indent=1)
    print(json.dumps(results["scores"], indent=1), "off keeps:", results["offKeeps"])


if __name__ == "__main__":
    main()
