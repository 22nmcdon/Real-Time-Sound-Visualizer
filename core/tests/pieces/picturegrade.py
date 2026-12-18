"""The Picture amount, graded through its whole travel (the loop rule's first
test, web/docs/decisions/loop-rule.md, "Graded"; a release blocker since
16 Dec): every tenth of the knob moves the sound, and the tenths are even
enough that an automation lane drawn from 0 to 100 sounds like a ramp, not a
switch.

How it is heard: each unsplit Breathing preset as it ships, a chord (C3 G3 C4
E4) struck at 100 and held, rendered on the core at every tenth of the
Picture amount from 0 to 100. The sound from four to ten seconds - the loop
has filled the screen and is reading it back by then - is reduced to the
suite's spectrum, forty-eight fifth-of-an-octave bands each as its share of
the whole (honesty_cpp's), averaged over half-overlapping windows of 8192.
Two sounds are as far apart as the sum of their bands' differences.

Why a floor: a loop that reads its own picture is partly chaotic, so the same
chord at the same amount, struck one 128-frame block later, is not the same
sound (11 Nov's study: at 60 a note 2.7 ms late was as far from itself as
from the stage off). A step of the knob that moves the sound less than that
is not a step a listener can follow. Each amount is therefore also rendered
with the chord a block late, and its distance from the take on time is that
amount's floor.

What is held, for each preset:
- every tenth moves the sound further than the floor at either end of it;
- no tenth moves it more than STEP_SPREAD times the median tenth;
- the distance from Picture 0 stays within RAMP_OFF of the whole distance
  of the straight line from 0 to 100, so the lane is heard as a ramp.

The null for the first is a core with the push clamped at 75, the review's
finding (the top quarter dead); for the other two, today's core until the
mapping is reshaped.
"""
import json, os, shutil, subprocess

import numpy as np

from pieces.kit import BUILD, HERE, INCLUDE

RATE = 48000
CHORD = (48, 55, 60, 64)
PRESETS = ("Harmonic tone", "Slow pad", "Turning fifths", "Tidal glass")
AMOUNTS = list(range(0, 101, 10))
FROM, TO, WIN = 4.0, 10.0, 8192
STEP_SPREAD = 2.5   # the largest tenth against the median tenth
RAMP_OFF = 0.15     # off the straight line, as a share of the distance at 100


def bands(x):
    n = len(x)
    a = np.fft.rfft(x * np.hanning(n))
    f = np.arange(len(a)) * RATE / n
    m = f >= 40
    b = np.zeros(48)
    np.add.at(b, np.minimum(47, np.floor(np.log2(f[m] / 40) * 5).astype(int)), np.abs(a[m]) ** 2)
    return np.sqrt(b / b.sum())


def spectrum(x):
    """Both channels summed, four to ten seconds after the chord."""
    s = x[int(FROM * RATE):int(TO * RATE)].sum(axis=1)
    return np.mean([bands(s[i:i + WIN]) for i in range(0, len(s) - WIN, WIN // 2)], axis=0)


def clamped():
    """render_cpp against a copy of the core whose Picture push stops at 75."""
    root = os.path.join(BUILD, "picturegrade-clamped")
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    path = os.path.join(root, "include", "scope", "matrix.h")
    text = open(path, encoding="utf-8").read()
    head = "  void setStageAmount(double amount, double amountB) {\n"
    assert text.count(head) == 1, "Matrix::setStageAmount is not where the null expects"
    text = text.replace(head, head + "    amount = std::fmin(amount, 0.75); amountB = std::fmin(amountB, 0.75);\n")
    open(path, "w", encoding="utf-8").write(text)
    exe = os.path.join(root, "render")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(HERE, "tools", "render_cpp.cpp"), "-o", exe], check=True)
    return exe


def sweep(kit, code, tool):
    """Each amount's spectrum on time, and its floor (the same a block late)."""
    out = os.path.join(BUILD, "picturegrade-heard.f32")
    script = os.path.join(BUILD, "picturegrade.txt")

    def heard(amount, late):
        lines = [["make", RATE, code, {"pictureAmount": amount}], ["record", "heard", out]]
        if late: lines.append(["to", late])
        lines += [["midi", 0x90, n, 100] for n in CHORD] + [["to", TO + late], ["record", "heard"]]
        with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
        subprocess.run([tool, script], check=True, capture_output=True)
        x = np.fromfile(out, dtype="<f4").reshape(-1, 2).astype(float)
        return spectrum(x[int(round(late * RATE)):])

    on = {a: heard(a, 0) for a in AMOUNTS}
    floor = {a: float(np.abs(heard(a, 128 / RATE) - on[a]).sum()) for a in AMOUNTS}
    return on, floor


def judge(on, floor):
    d0 = [float(np.abs(on[a] - on[0]).sum()) for a in AMOUNTS]
    steps = [float(np.abs(on[b] - on[a]).sum()) for a, b in zip(AMOUNTS, AMOUNTS[1:])]
    under = [(b, s, max(floor[a], floor[b])) for a, b, s in zip(AMOUNTS, AMOUNTS[1:], steps) if not s > max(floor[a], floor[b])]
    spread = max(steps) / float(np.median(steps))
    off = max(abs(d - a / 100 * d0[-1]) for a, d in zip(AMOUNTS, d0)) / d0[-1] if d0[-1] > 0 else float("inf")
    return {"d0": d0, "steps": steps, "under": under, "spread": spread, "off": off}


def shown(v):
    return " ".join("%d:%.3f" % (a, x) for a, x in zip(AMOUNTS[1:] if len(v) == 10 else AMOUNTS, v))


def run(kit):
    check, null = kit.check, kit.null
    tool = kit.build("render_cpp")
    codes = kit.preset_codes()
    dead = clamped()
    for name in PRESETS:
        j = judge(*sweep(kit, codes[name], tool))
        check("%s: every tenth of the Picture amount moves the held chord further than playing it a block late does" % name,
              not j["under"], "under the floor at " + (", ".join("%d (%.3f against %.3f)" % u for u in j["under"]) or "none"))
        check("%s: and no tenth moves it more than %.1f times the median tenth" % (name, STEP_SPREAD),
              j["spread"] <= STEP_SPREAD, "%.2f; the tenths %s" % (j["spread"], shown(j["steps"])))
        check("%s: and a lane from 0 to 100 is a ramp, the distance from 0 within %d%% of the straight line" % (name, RAMP_OFF * 100),
              j["off"] <= RAMP_OFF, "%.0f%% off; from 0 %s" % (j["off"] * 100, shown(j["d0"])))
        if name == PRESETS[0]:
            jd = judge(*sweep(kit, codes[name], dead))
            null("%s with the push clamped at 75, the top quarter of the knob does not move it" % name,
                 any(b > 75 for b, _, _ in jd["under"]), "under the floor at " + ", ".join("%d" % u[0] for u in jd["under"]))
