"""The Picture amount, graded through its whole travel (the loop rule's first
test, web/docs/decisions/loop-rule.md, "Graded"; a release blocker since
16 Dec): every fifth of the knob moves the sound, and the tenths are even
enough that an automation lane drawn from 0 to 100 sounds like a ramp, not a
switch.

How it is heard: each unsplit Breathing preset as it ships, a chord (C3 G3 C4
E4) struck at 100 and held, rendered on the core at every tenth of the
Picture amount from 0 to 100. The sound from four to fourteen seconds - the
loop has filled the screen and is reading it back by then - is reduced to the
suite's spectrum, forty-eight fifth-of-an-octave bands each as its share of
the whole (honesty_cpp's), each channel's on its own and averaged over
half-overlapping windows of 8192.
Two sounds are as far apart as the sum of their bands' differences.

Why a floor: a loop that reads its own picture is partly chaotic, so the same
chord at the same amount, struck one 128-frame block later, is not the same
sound (11 Nov's study: at 60 a note 2.7 ms late was as far from itself as
from the stage off). A step of the knob that moves the sound less than that
is not a step a listener can follow. Each amount is therefore also rendered
with the chord a block late, and its distance from the take on time is that
amount's floor.

What is held, for each preset:
- every step of FLOOR_STEP (20, a fifth of the knob) moves the sound further
  than the floor at either end of it. Until 21 Dec the step was a tenth,
  which Slow pad failed at most tenths and Turning fifths and Tidal glass at
  a few: a preset whose loop drifts that much on its own is graded more
  coarsely, by one rule for every preset rather than an exception for some,
  and without more push on their routes while features are frozen (the
  owner's word, 21 Dec);
- no tenth moves it more than STEP_SPREAD times the median tenth;
- the distance from Picture 0 stays within RAMP_OFF of the whole distance
  of the straight line from 0 to 100, so the lane is heard as a ramp.

The null for the first is a core with the push clamped at 75, the review's
finding (the top quarter dead); for the other two, the fold's depth back in
proportion to the amount, as it was until 18 Dec, which bunched the effect
into the last fifth of the knob.

And the loop rule's "Safe to automate", smoothed by the push's 20 ms glide
(generator.h's kLoopGlideMs, which since 18 Dec glides the depth as well as
the read): a lane stepped every block from 0 to 100 and back, judged by the
both-ways measure the Dyad and Mono clicks were found with (strikeover.py:
no moment over FLOOR standing ISOLATED times above the 40 ms around it),
from half a second before the lane to a tenth after it - which takes in the
echo's first repeat 375 ms after the push switched it on, a click until a
restarted delay line faded its input in (plane.h's kDelayInMs). Its nulls:
the glide taken out, and the fade. And a host's automation of the amount -
jumps across the travel, both ways across nought, and a sweep from 0 to 100
in a tenth of a second - on a held chord, with no click within MOVE_NEAR of
any move (pieces/clicks.py's measure). Its null is the core as it was: the
push dropped in the sample the amount reached nought, and the echo and the
phaser it ran stopped with it.
"""
import json, os, shutil, subprocess

import numpy as np

from pieces import clicks as click_measure
from pieces.kit import BUILD, HERE, INCLUDE
from pieces.strikeover import FLOOR, both_ways, isolated

RATE = 48000
FLOOR_STEP = 20  # the step clause (a) is judged on, in per cent of the knob
CHORD = (48, 55, 60, 64)
PRESETS = ("Harmonic tone", "Slow pad", "Turning fifths", "Tidal glass")
AMOUNTS = list(range(0, 101, 10))
FROM, TO, WIN = 4.0, 14.0, 8192
STEP_SPREAD = 2.5   # the largest tenth against the median tenth
RAMP_OFF = 0.15     # off the straight line, as a share of the distance at 100
# The automation: (seconds, amount) after a chord struck at nought, and how near a move a click is its.
MOVES = [(6.0, 100), (8.0, 0), (10.0, 100), (11.0, 30)] + [(12.0 + k * 0.01, k * 10) for k in range(11)] + [(13.0, 0)]
MOVE_NEAR = 0.015
AUTOMATED = ("Harmonic tone", "Turning fifths", "Tidal glass")
# A host's lane at its finest: a step of one every 128-frame block, 0 to 100 and back, from LANE_AT.
LANE_AT, BLOCK = 6.0, 128 / RATE
LANE = [(LANE_AT + k * BLOCK, k) for k in range(101)] + [(LANE_AT + (101 + k) * BLOCK, 100 - k) for k in range(101)]


def bands(x):
    n = len(x)
    a = np.fft.rfft(x * np.hanning(n))
    f = np.arange(len(a)) * RATE / n
    m = f >= 40
    b = np.zeros(48)
    np.add.at(b, np.minimum(47, np.floor(np.log2(f[m] / 40) * 5).astype(int)), np.abs(a[m]) ** 2)
    return np.sqrt(b / b.sum())


def spectrum(x):
    """Each channel's bands, side by side, four to fourteen seconds after the
    chord. Not the two summed: Memory pushes the right channel's phase, which
    a sum hears only as the two channels interfering."""
    s = x[int(FROM * RATE):int(TO * RATE)]
    return np.mean([np.concatenate([bands(s[i:i + WIN, 0]), bands(s[i:i + WIN, 1])])
                    for i in range(0, len(s) - WIN, WIN // 2)], axis=0)


def broken(tag, header, old, new):
    """render_cpp against a copy of the core with one exact replacement made."""
    root = os.path.join(BUILD, "picturegrade-" + tag)
    if os.path.isdir(root): shutil.rmtree(root)
    shutil.copytree(INCLUDE, os.path.join(root, "include"))
    path = os.path.join(root, "include", "scope", header)
    text = open(path, encoding="utf-8").read()
    assert text.count(old) == 1, "%s: what the null changes is not where it expects (%r)" % (header, old[:60])
    open(path, "w", encoding="utf-8").write(text.replace(old, new))
    exe = os.path.join(root, "render")
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(root, "include"),
                    os.path.join(HERE, "tools", "render_cpp.cpp"), "-o", exe], check=True)
    return exe


def automated(code, tool, moves=MOVES, end=None):
    """The heard pair under `moves`, from a chord struck at nought."""
    out = os.path.join(BUILD, "picturegrade-moved.f32")
    script = os.path.join(BUILD, "picturegrade-moved.txt")
    lines = [["make", RATE, code, {"pictureAmount": 0}], ["record", "heard", out]] + [["midi", 0x90, n, 100] for n in CHORD]
    for t, v in moves: lines += [["to", t], ["slider", "pictureAmount", str(v)]]
    lines += [["to", end or moves[-1][0] + 1], ["record", "heard"]]
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([tool, script], check=True, capture_output=True)
    return np.fromfile(out, dtype="<f4").reshape(-1, 2).astype(float)


def clicks_at_moves(x):
    """Each click (pieces/clicks.py, every candidate) within MOVE_NEAR after a move."""
    return [(t, e) for _, t, e in click_measure.clicks(x, RATE)
            if any(0 <= t - m < MOVE_NEAR for m, _ in MOVES)]


def lane_clicks(x):
    """Each moment the both-ways measure stands out, as (seconds, size), around the lane."""
    lo, hi, pad = int((LANE_AT - 0.5) * RATE), int((LANE[-1][0] + 0.1) * RATE), 4800
    out = []
    for ch in (0, 1):
        b = both_ways(x[lo - pad:hi + pad, ch], RATE)[pad:-pad]
        out += [(lo / RATE + t, a) for t, a in isolated(b, RATE) if a >= FLOOR]
    return sorted(out)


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
    # Clause (a) on steps of FLOOR_STEP: the amounts a fifth of the knob apart, each against the floor at either end.
    coarse = [a for a in AMOUNTS if a % FLOOR_STEP == 0]
    under = [(b, d, max(floor[a], floor[b])) for a, b in zip(coarse, coarse[1:])
             for d in [float(np.abs(on[b] - on[a]).sum())] if not d > max(floor[a], floor[b])]
    spread = max(steps) / float(np.median(steps))
    off = max(abs(d - a / 100 * d0[-1]) for a, d in zip(AMOUNTS, d0)) / d0[-1] if d0[-1] > 0 else float("inf")
    return {"d0": d0, "steps": steps, "under": under, "spread": spread, "off": off}


def shown(v):
    return " ".join("%d:%.3f" % (a, x) for a, x in zip(AMOUNTS[1:] if len(v) == 10 else AMOUNTS, v))


def run(kit):
    check, null = kit.check, kit.null
    tool = kit.build("render_cpp")
    codes = kit.preset_codes()
    dead = broken("clamped", "matrix.h", "  void setStageAmount(double amount, double amountB) {\n",
                  "  void setStageAmount(double amount, double amountB) {\n"
                  "    amount = std::fmin(amount, 0.75); amountB = std::fmin(amountB, 0.75);\n")
    straight = broken("straight", "matrix.h", '{ "stage.glow", "gen.fold", 0.5, true },', '{ "stage.glow", "gen.fold", 0.5, false },')
    dropped = broken("dropped", "generator.h",
                     "if (!loopSeen_[s] && std::fabs(loopNow_[s]) < 1e-6 && std::fabs(loopNowB_[s]) < 1e-6) {",
                     "if (!loopSeen_[s]) {")
    unglided = broken("unglided", "generator.h", "loopGlide_ = poleFor(kLoopGlideMs, rate_);", "loopGlide_ = 1;")
    unfaded = broken("unfaded", "plane.h", "p.in = blocks_ > 1 ? 0 : 1;", "p.in = 1;")
    for name in PRESETS:
        j = judge(*sweep(kit, codes[name], tool))
        check("%s: every step of %d of the Picture amount moves the held chord further than playing it a block late does" % (name, FLOOR_STEP),
              not j["under"], "under the floor at " + (", ".join("%d (%.3f against %.3f)" % u for u in j["under"]) or "none"))
        check("%s: and no tenth moves it more than %.1f times the median tenth" % (name, STEP_SPREAD),
              j["spread"] <= STEP_SPREAD, "%.2f; the tenths %s" % (j["spread"], shown(j["steps"])))
        check("%s: and a lane from 0 to 100 is a ramp, the distance from 0 within %d%% of the straight line" % (name, RAMP_OFF * 100),
              j["off"] <= RAMP_OFF, "%.0f%% off; from 0 %s" % (j["off"] * 100, shown(j["d0"])))
        if name == PRESETS[0]:
            jd = judge(*sweep(kit, codes[name], dead))
            null("%s with the push clamped at 75, the top quarter of the knob does not move it" % name,
                 any(b > 75 for b, _, _ in jd["under"]), "under the floor at " + ", ".join("%d" % u[0] for u in jd["under"]))
            js = judge(*sweep(kit, codes[name], straight))
            null("%s with the fold's depth in proportion to the amount, the tenths are uneven and the lane is no ramp" % name,
                 js["spread"] > STEP_SPREAD and js["off"] > RAMP_OFF, "%.2f, %.0f%% off" % (js["spread"], js["off"] * 100))
    for name in AUTOMATED:
        c = clicks_at_moves(automated(codes[name], tool))
        check("%s: the amount automated across its travel and through nought, a held chord clicks at no move" % name,
              not c, ", ".join("%.3f s (%.4f)" % k for k in c) or "none")
        lane = lambda tool: lane_clicks(automated(codes[name], tool, LANE, LANE[-1][0] + 1))
        lc = lane(tool)
        check("%s: a lane stepping the amount every block, 0 to 100 and back, clicks nowhere (the both-ways measure)" % name,
              not lc, ", ".join("%.4f s (%.4f)" % k for k in lc) or "none")
        if name == AUTOMATED[0]:
            lu = lane(unglided)
            null("%s with the push unglided, the lane clicks" % name, len(lu) > 0, "%d moments" % len(lu))
        if name == AUTOMATED[-1]:
            lf = lane(unfaded)
            null("%s with a restarted echo taking its input in at once, its first repeat clicks" % name,
                 any(0.3 < t - LANE_AT < 0.45 for t, _ in lf), ", ".join("%.4f s" % k[0] for k in lf) or "none")
        if name == AUTOMATED[0]:
            cd = clicks_at_moves(automated(codes[name], dropped))
            null("%s with the push dropped as the amount reaches nought, it clicks there" % name,
                 any(abs(t - 8.0) < MOVE_NEAR or abs(t - 13.0) < MOVE_NEAR for t, _ in cd),
                 ", ".join("%.3f s" % k[0] for k in cd) or "none")
