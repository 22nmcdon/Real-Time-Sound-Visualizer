"""The Delay's fade and shift and the Chorus's Drift (1 Dec, the owner's,
after the Plane prototypes' rounds 2 and 3, web/docs/listening/plane-prototypes/
musical/ and settle/ on claude/plane-prototypes): scope/drift.h, over
analytic.h's engine. What would go wrong, and what is checked for it, each
with its null:

- An older sound no longer what it was. Every setup of the old library (268),
  the bank, the base and the owner's code, and eight of our own that lean on
  the Delay and the Chorus (ping-pong, its tone, cut, width and wow, the
  chorus fed back as a flanger, a hand's own of each), rendered whole - a
  triad struck, a note let go, the rest let go - and the heard pair and the
  lanes hashed, held to the hashes the core at testing 816cb57 made of the
  same scripts (delaymodes.json), the 184 in Dyad and Mono rewritten 2 Dec
  when a note from silence began starting at nought (lonenote.py), and 197
  rewritten 8 Dec for the strike's change (strikeover.py): 174 in Dyad and
  Mono, and 23 in Poly, split or layered moved by the held routes' walk
  alone, a smooth step now, and 285 rewritten 21 Dec for the heard limiter
  opened settled (the owner's, 15 Dec; metering.py), its first notes, struck
  at 0.1 s, moving at most 0.012 dB. Even is the default fade and the Chorus the
  default mode, so this is "Even and the Chorus are today's sound to the bit".
  The null: the same scripts with Phosphor, Drift and a shift laid over them,
  which must change every one with a Delay or a Chorus in it. A change meant
  to move these sounds rewrites them with `DELAYMODES_RECORD=1
  PIECES_INCLUDE=<that core's include> python3 core/tests/pieces/run.py
  delaymodes`.
- Drift's own controls leaking into the Chorus: the Chorus with Drift's
  Width, Copies and Wander moved is the Chorus to the bit; the null, the same
  in Drift, is not.
- Phosphor not bringing loud and soft trails together: loud and soft notes a
  beat and a half apart through a 375 ms Delay at Feedback 60, the soft
  note's third repeat against the loud one's. Even keeps them 9 dB apart (the
  null, which must stay apart, or the reading cannot see a gap); Phosphor
  brings them within 1.5 dB.
- Shifted up, something constant turned into a tone that climbs: the tail
  of a narrow pulse under 60 Hz, -64 dB; the null, a 31 Hz saw, which the
  reading finds there.
- Shift each repeat not moving each pass by the set hertz: a short 1 kHz
  burst through the Delay, each of four repeats' peak read off its own
  window, k times the shift away, up and down; the null, no shift, every
  repeat at 1 kHz.
- The shift running away at high Feedback: Feedback 0.9 and a shift either
  way, the tail after a burst falling pass by pass, its last second 30 dB
  under its first; the null, the same Delay fed a held note, whose level
  does not fall, so the reading can see a level that holds. And a shift down
  passing nothing through nought: a 100 Hz burst shifted down 30 Hz a pass,
  the tail's power under 40 Hz 30 dB under its whole; the null, an unshifted
  60 Hz with 30 Hz in it, which the same reading finds.
- Drift's Width: the left and right alike less at each step of the Width
  (on a held triad), as wide as the dry at nought, nearly unrelated at the
  top; and its mono loss stated: what it loses in mono against the dry at
  each step, about 3 dB at the top, under 1.5 at the middle. The null for
  the width: the Chorus at Drift's widths, which its Width does not touch,
  reads the same at both ends.
- The governor: Drift costs a pass kDriftCost, the shift kShiftCost and
  Phosphor kPhosphorCost, on the drawn and the heard pairs; the null, the
  Chorus with Drift's controls moved, which costs none of them.
- Latency: neither puts anything late to tell a host.
- Switching mid-sound clicking: the shift switched on mid-trail, faded over
  the plane's switch time, makes no step larger than the trail's own; the
  null, switched at once (switchMs 0).
- Nothing allocates switching modes: block_alloc_cpp's delaymodes path, its
  null the making, which does.
"""
import hashlib, json, os

import numpy as np

from pieces import planetypes as PT

RATE = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
A3 = 57

PLUCK = {"shape": "pulse", "width": 30, "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 55, "vcfType": 1, "vcfCut": 371,
         "vcfRes": 30, "vcfTrack": 50, "vcfEnvAmt": 34, "vcfAtk": 0, "vcfDec": 160, "vcfSus": 0, "vcfRel": 200, "vcfVel": 45,
         "atk": 1, "dec": 600, "sus": 8, "rel": 300, "delayMix": 40, "delayMs": 375, "delayFeedback": 60, "pictureAmount": 0}
PAD = {"shape": "triangle", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 40, "vcfType": 1, "vcfCut": 560,
       "atk": 600, "dec": 900, "sus": 85, "rel": 1500, "pictureAmount": 0}
SINE = {"shape": "sine", "freq": 1000, "midiMode": "mono", "amp": 50, "atk": 1, "dec": 1, "sus": 100, "rel": 5, "pictureAmount": 0}
# Ours, leaning on the two modules, as codes from before the modes.
OURS = {
    "pluck delay": PLUCK,
    "ping-pong, tone, cut, width, wow": dict(PLUCK, delayPingPong=True, delayTone=40, delayLowCut=30, delayWidth=160, delayWow=60),
    "synced delay": dict(PLUCK, delaySync="1/8d", bpm=100),
    "chorus pad": dict(PAD, chorusMix=50),
    "flanger": dict(PAD, chorusMix=70, chorusTime=15, chorusFeedback=80, chorusDepth=10),
    "chorus then delay": dict(PLUCK, chorusMix=40, fxOrder="cdp"),
    "a hand's own delay": dict(PLUCK, layers="split", splitAt=60, bPlane=True, bDelayMix=70, bDelayFeedback=80),
    "a hand's own chorus": dict(PAD, layers="split", splitAt=60, bPlane=True, chorusMix=30, bChorusMix=80, bChorusRate=200),
}


# planetypes' cases, taken once: hashes() lends ours to its hashing for the length of a call.
_LIBRARY = PT.cases


def cases():
    return _LIBRARY() + [("ours:" + k, PT.code(v, 16)) for k, v in OURS.items()]


def hashes(kit, exe, work, patch=None):
    saved = PT.cases
    try:
        PT.cases = cases
        return PT.hashes(exe, work, patch)
    finally:
        PT.cases = saved


def render(kit, setup, events, end, what="prelimit", extra=()):
    where = os.path.join(os.path.dirname(kit.build("render_cpp")), "delaymodes.f32")
    lines = [["make", RATE, PT.code(setup, 16)], ["record", what, where]]
    for t, m in sorted(events, key=lambda e: e[0]):
        lines += [["to", t], ["midi", *m]]
    # Anything more after the notes, so a change it makes at a time is made after them.
    lines += list(extra) + [["to", end], ["record", what]]
    kit.render(lines, raw=True)
    return np.fromfile(where, dtype=np.float32).reshape(-1, 2).astype(float)


def db(p): return 10 * np.log10(max(p, 1e-30))


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")
    work = os.path.join(os.path.dirname(exe), "delaymodes")
    if os.environ.get("DELAYMODES_RECORD"):
        got = hashes(kit, exe, work)
        json.dump(got, open(os.path.join(HERE, "delaymodes.json"), "w"), indent=0, sort_keys=True)
        print("    wrote delaymodes.json: %d renders from %s" % (len(got), os.environ.get("PIECES_INCLUDE", "core/include")))
        return

    # --- Even and the Chorus are today's sound ---
    rec = json.load(open(os.path.join(HERE, "delaymodes.json")))
    now = hashes(kit, exe, work)
    differ = sorted(k for k in rec if now.get(k) != rec[k])
    check("Even and the Chorus are today's sound to the bit: %d setups, the heard pair and the lanes as testing 816cb57 made them, and the lone note's change, and the strike's change (8 Dec): Dyad and Mono, and held routes' walk in any mode, and the shaper's past from silence (9 Dec): Dyad and Mono, and the Picture's root curve, its default of 36 and Memory's turn in Poly (18 to 21 Dec), and Slow pad struck at 60 without its Swell and closed to 500 Hz (27 Dec), and the heard limiter opened settled (15 Dec)"
          % len(rec), not differ and len(rec) >= 290, str(differ[:8]))
    laid = hashes(kit, exe, work + "-modes", {"delayFade": "phosphor", "chorusMode": "drift", "delayShift": 70})
    moved = sorted(k for k in rec if laid.get(k) != rec[k])
    ours = ["ours:" + k for k in OURS]
    null("and with Phosphor, Drift and a shift laid over them every one of ours changes, and %d in all" % len(moved),
         all(k in moved for k in ours) and len(moved) > len(ours), str([k for k in ours if k not in moved]))

    # --- Drift's controls are Drift's ---
    def hheld(setup):
        x = render(kit, setup, [(0.1, [0x90, n, 100]) for n in (57, 60, 64)], 1.5)
        return hashlib.sha1(x.tobytes()).hexdigest()
    CH = dict(PAD, chorusMix=50)
    others = {"driftWidth": 100, "driftCopies": 6, "driftWander": 80}
    check("the Chorus with Drift's Width, Copies and Wander moved is the Chorus to the bit", hheld(dict(CH, **others)) == hheld(CH))
    drift0 = hheld(dict(CH, chorusMode="drift"))
    heard = {k: hheld(dict(CH, chorusMode="drift", **{k: v})) != drift0 for k, v in others.items()}
    null("and in Drift each of them is heard on its own", all(heard.values()), str(heard))
    # Each hand's own mode, read from its twin: B in Drift, A the Chorus.
    # A rack module's B fields count only with bPlane on, as they always have (restore.h).
    SPLIT = dict(CH, layers="split", splitAt=60, bPlane=True)
    def split_hash(more):
        x = render(kit, dict(SPLIT, **more), [(0.1, [0x90, n, 100]) for n in (48, 52, 67, 72)], 1.2)
        return hashlib.sha1(x.tobytes()).hexdigest()
    plain_split = split_hash({})
    check("the upper hand's own Drift, as bChorusMode, is heard", split_hash({"bChorusMode": "drift"}) != plain_split)
    null("and its own Chorus, which is A's, is not", split_hash({"bChorusMode": "chorus"}) == plain_split)

    # --- a mode coming back starts from silence ---
    # Drift, then the Chorus at 0.6 s, then Drift again at 1.0 s, against the Chorus until 1.0 s and Drift after: once
    # Drift comes back its lines start empty, so the two are the same from there, whatever Drift held before.
    def modes(first):
        extra = ([["control", "ch1-mode", "drift"], ["to", 0.6]] if first else [["to", 0.6]]) + \
                [["control", "ch1-mode", "chorus"], ["to", 1.0], ["control", "ch1-mode", "drift"]]
        return render(kit, dict(CH, chorusMode="chorus"), [(0.1, [0x90, n, 100]) for n in (57, 60, 64)], 1.6, extra=extra)
    went, stayed = modes(True), modes(False)
    i = int(1.0 * RATE) + 256
    check("Drift chosen again starts from empty lines: after it the sound is the same whether or not it ran before",
          np.array_equal(went[i:], stayed[i:]))
    null("before it they differ", not np.array_equal(went[:int(0.6 * RATE)], stayed[:int(0.6 * RATE)]))

    # --- Phosphor ---
    ev, t = [], 0.3
    for v in (120, 35, 120, 35):
        ev += [(t, [0x90, 69, v]), (t + 0.15, [0x80, 69, 0])]; t += 1.6
    def gap(setup):
        x = render(kit, setup, ev, t)
        def rep(t0, k):
            i = int((t0 + 0.375 * k) * RATE)
            return db(np.mean(x[i:i + int(0.1 * RATE)] ** 2))
        # The loud note at 0.3 s and 3.5 s against the soft one after each, at the third repeat.
        return np.mean([rep(a, 3) - rep(a + 1.6, 3) for a in (0.3, 3.5)])
    ge, gp = gap(PLUCK), gap(dict(PLUCK, delayFade="phosphor"))
    check("Phosphor brings the soft note's third repeat within 1.5 dB of the loud one's: %.1f dB" % gp, abs(gp) < 1.5)
    null("Even keeps them apart: %.1f dB" % ge, ge > 6)

    # --- Shift each repeat ---
    D = dict(SINE, delayMix=100, delayMs=300, delayFeedback=50)
    burst = [(0.1, [0x90, 83, 100]), (0.13, [0x80, 83, 0])]   # B5, 987.8 Hz
    f0 = 440 * 2 ** ((83 - 69) / 12)
    def peaks(shift):
        x = render(kit, dict(D, delayShift=shift), burst, 1.6)
        out = []
        for k in range(1, 5):
            i = int((0.1 + 0.3 * k + 0.005) * RATE)
            seg = x[i:i + int(0.02 * RATE), 0]
            n = 1 << 17
            p = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n)) ** 2
            out.append(float(np.argmax(p) * RATE / n))
        return out
    up, down, flat = peaks(200), peaks(-200), peaks(0)
    want_up = [f0 + 20 * k for k in range(1, 5)]
    want_down = [f0 - 20 * k for k in range(1, 5)]
    err = max(max(abs(a - b) for a, b in zip(up, want_up)), max(abs(a - b) for a, b in zip(down, want_down)))
    check("each repeat 20 Hz further on, up and down: %s and %s Hz, %.2f Hz the most off" %
          ([round(v, 1) for v in up], [round(v, 1) for v in down], err), err < 1.5)
    null("with no shift every repeat is at the note: %s" % [round(v, 1) for v in flat], max(abs(v - f0) for v in flat) < 1.5)

    def tail(setup, events, end=10.0):
        x = render(kit, setup, events, end, what="prelimit")
        first = db(np.mean(x[int(1.0 * RATE):int(2.0 * RATE)] ** 2))
        last = db(np.mean(x[int((end - 1) * RATE):int(end * RATE)] ** 2))
        return first - last, float(np.abs(x).max())
    SAW = dict(PLUCK, delayMix=60, delayFeedback=90, delayMs=250)
    chord = [(0.1, [0x90, n, 120]) for n in (45, 57, 64, 76)] + [(0.4, [0x80, n, 0]) for n in (45, 57, 64, 76)]
    # Against the same Delay unshifted, which falls by the Feedback alone: 0.9 a pass is 29 dB in eight seconds.
    f0, p0 = tail(SAW, chord)
    fu, pu = tail(dict(SAW, delayShift=300), chord)
    fd, pd = tail(dict(SAW, delayShift=-300), chord)
    check("at Feedback 0.9, shifted 30 Hz a pass either way, the tail falls at least as the unshifted one does: %.0f and %.0f dB "
          "in eight seconds against %.0f, the peak %.2f and %.2f against %.2f" % (fu, fd, f0, pu, pd, p0),
          fu > f0 - 1 and fd > f0 - 1 and f0 > 20 and pu <= 1.05 * p0 and pd <= 1.05 * p0)
    held_note = [(0.1, [0x90, 57, 100])]
    fh, _ = tail(dict(SAW, sus=100, vcfSus=100, delayShift=300), held_note)
    null("a held note through the same Delay does not fall (%.1f dB), so the reading can see a level that holds" % fh, fh < 10)

    # G2, 98 Hz, held 0.4 s so each repeat is one line (a 50 ms burst is 20 Hz wide, and its edges reach nought a pass
    # early), through a 600 ms Delay shifted down 30 Hz a pass: 68, 38 and 8 Hz, and the fourth would be through nought.
    # Each repeat's level read in its own window, against the same Delay unshifted, which falls by the Feedback alone.
    def repeats(setup):
        x = render(kit, setup, [(0.1, [0x90, 43, 100]), (0.5, [0x80, 43, 0])], 4.0, what="heard")
        return [db(np.mean(x[int((0.2 + 0.6 * k) * RATE):int((0.5 + 0.6 * k) * RATE), 0] ** 2)) for k in range(1, 6)]
    LOW = dict(SINE, atk=20, rel=20, delayMix=100, delayMs=600, delayFeedback=85)
    plain = repeats(LOW)
    down = [a - b for a, b in zip(repeats(dict(LOW, delayShift=-300)), plain)]
    check("shifted down 30 Hz a pass from 98 Hz, nothing comes back through nought: the fourth and fifth repeats %.0f and %.0f dB "
          "under the unshifted ones (the first three %s)" % (down[3], down[4], [round(v, 1) for v in down[:3]]),
          down[3] < -50 and down[4] < -50 and down[0] > -3)
    up = [a - b for a, b in zip(repeats(dict(LOW, delayShift=300)), plain)]
    null("shifted up, the same repeats climb and stay (%s dB against the unshifted), so the reading sees repeats that survive"
         % [round(v, 1) for v in up], min(up) > -3)

    # Shifted up, the high pass at 20 Hz is the loop's DC blocker. The instrument takes DC out before the rack, so what
    # it guards is small: a 10 per cent pulse shifted 5 Hz a pass reads under 60 Hz -64 dB of its tail, and the same
    # with the high pass at 1 Hz -56.5 (the mutation pass, 1 Dec). Rendered, not timed, so the margin is the sound's.
    def under60(setup, note=57):
        x = render(kit, setup, [(0.1, [0x90, note, 100]), (0.6, [0x80, note, 0])], 4.0, what="heard")
        seg = x[int(0.8 * RATE):int(4.0 * RATE), 0]
        p = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        hz = np.fft.rfftfreq(len(seg), 1 / RATE)
        return db(p[(hz > 2) & (hz < 60)].sum() / p.sum())
    PULSE = dict(SINE, shape="pulse", width=10, freq=220, amp=60, delayMix=100, delayMs=200, delayFeedback=85)
    dc = under60(dict(PULSE, delayShift=50))
    check("shifted up 5 Hz a pass, nothing constant is turned into a tone: under 60 Hz %.1f dB of the tail" % dc, dc < -60)
    low = under60(dict(PULSE, shape="ramp", delayShift=0), 23)    # B0, 31 Hz
    null("a 31 Hz saw through the same Delay reads %.1f dB there, so the reading sees what is low" % low, low > -30)

    # --- Drift's width and its mono loss ---
    triad = [(0.2, [0x90, n, 100]) for n in (57, 60, 64)]
    def ears(setup):
        x = render(kit, setup, triad, 8.5)
        seg = x[int(2 * RATE):int(8 * RATE)]
        L, R = seg[:, 0], seg[:, 1]
        corr = float(np.sum(L * R) / np.sqrt(np.sum(L * L) * np.sum(R * R)))
        mono = db(np.mean(((L + R) / 2) ** 2)) - db(np.mean((L * L + R * R) / 2))
        return corr, mono
    dry = ears(PAD)
    DR = dict(PAD, chorusMix=60, chorusMode="drift", chorusTime=150, chorusRate=50)
    widths = (0, 25, 50, 75, 100)
    got = [ears(dict(DR, driftWidth=w)) for w in widths]
    corr = [c for c, _ in got]
    loss = [m - dry[1] for _, m in got]
    print("    Drift on a held triad, Mix 60: the ears alike by %s at Width %s; the dry %.2f, the Chorus at 50 %.2f"
          % ([round(c, 2) for c in corr], list(widths), dry[0], ears(dict(PAD, chorusMix=50))[0]))
    print("    and in mono, against the dry: %s dB" % [round(-v, 2) for v in loss])
    check("Drift's ears less alike at each step of the Width, as wide as the dry at nought and unrelated at the top",
          all(a > b for a, b in zip(corr, corr[1:])) and abs(corr[0] - dry[0]) < 0.05 and corr[-1] < 0.05, str(corr))
    check("its mono loss: under 1.5 dB at the middle and 2 to 4 dB at the top, where the line says not mono-safe",
          -loss[2] < 1.5 and 2 < -loss[-1] < 4 and -loss[3] > 1.5, str(loss))
    def balance(setup):
        x = render(kit, setup, triad, 8.5)
        seg = x[int(2 * RATE):int(8 * RATE)]
        return db(np.mean(seg[:, 0] ** 2)) - db(np.mean(seg[:, 1] ** 2))
    bal = [balance(dict(DR, driftWidth=w)) for w in (50, 100)]
    check("Drift's copies go to both sides alike: left against right %.2f and %.2f dB at Width 50 and 100" % tuple(bal),
          all(abs(v) < 1 for v in bal))
    leaned = balance(dict(PAD, spaceTurn=30))
    null("a sound turned 30 degrees by Space reads %.1f dB, so the reading can see a lean" % leaned, abs(leaned) > 3)
    ch0, ch1 = ears(dict(PAD, chorusMix=60, driftWidth=0)), ears(dict(PAD, chorusMix=60, driftWidth=100))
    null("the Chorus at Drift's two ends reads the same (%.3f and %.3f): the Width is what the reading sees" % (ch0[0], ch1[0]),
         ch0 == ch1)

    # --- the governor ---
    def units(setup):
        lines = [["make", RATE, PT.code(dict(PAD, **setup), 16)], ["to", 0.05]] + [["midi", 0x90, n, 100] for n in (57, 60, 64)]
        lines += [["to", 0.3], ["read", "budget"]]
        return float(kit.render(lines)[-1]["budget"][0])
    u0 = units({"chorusMix": 50, "delayMix": 30})
    ud = units({"chorusMix": 50, "delayMix": 30, "chorusMode": "drift"})
    us = units({"chorusMix": 50, "delayMix": 30, "delayShift": 70})
    up = units({"chorusMix": 50, "delayMix": 30, "delayFade": "phosphor"})
    uc = units({"chorusMix": 50, "delayMix": 30, "driftWidth": 100, "driftCopies": 6})
    check("Drift costs the drawn and the heard pairs a pass each, two of kDriftCost (20): %.1f more" % (ud - u0), abs(ud - u0 - 40) < 1e-9)
    check("the shift two of kShiftCost (9): %.1f more" % (us - u0), abs(us - u0 - 18) < 1e-9)
    check("and Phosphor two of kPhosphorCost (2): %.1f more" % (up - u0), abs(up - u0 - 4) < 1e-9)
    null("the Chorus with Drift's controls moved costs nothing more: %.1f" % (uc - u0), abs(uc - u0) < 1e-9)

    # --- latency ---
    def late(setup):
        lines = [["make", RATE, PT.code(dict(PAD, **setup), 16)], ["to", 0.05], ["midi", 0x90, A3, 100], ["to", 0.2],
                 ["read", "stagedelay"]]
        return int(kit.render(lines)[-1]["stagedelay"][0])
    ld, ls_ = late({"chorusMix": 50, "chorusMode": "drift"}), late({"delayMix": 30, "delayShift": 70, "delayFade": "phosphor"})
    check("Drift and the shift put nothing late to tell a host: %d and %d samples" % (ld, ls_), ld == 0 and ls_ == 0)
    null("the Twist at 2x does: %d" % late({"planeType": "custom", "planeTwist": 20}), late({"planeType": "custom", "planeTwist": 20}) == 31)

    # --- the shift switched on mid-trail ---
    # A sine's trail, whose steps from sample to sample are small and even, so a jump of phase stands out.
    def step(switch_ms):
        x = render(kit, dict(SINE, delayMix=100, delayMs=500, delayFeedback=80, atk=5, rel=5),
                   [(0.1, [0x90, 81, 110]), (0.9, [0x80, 81, 0])], 2.0,
                   extra=[["control", "switchMs", str(switch_ms)], ["to", 1.0], ["slider", "dl1-shift", "300"]])
        d = np.abs(np.diff(x, axis=0)).max(axis=1)
        i = int(1.0 * RATE)
        around = d[i - 64:i + 2400].max()
        steady = max(d[int(0.8 * RATE):i - 64].max(), d[int(1.2 * RATE):int(1.4 * RATE)].max())
        return around, steady
    a, s = step(30)
    check("the shift switched on mid-trail makes no step larger than the trail's own: %.4f against %.4f" % (a, s), a <= 1.05 * s)
    a0, s0 = step(0)
    null("switched at once it does: %.4f against %.4f" % (a0, s0), a0 > 1.05 * s0)

    # --- nothing allocates switching modes ---
    w = kit.run_args("block_alloc_cpp", "delaymodes").split()
    m = kit.run_args("block_alloc_cpp", "made", "plain").split()
    check("switching Drift, Phosphor and the shift in and out as blocks go allocates nothing: %s allocations over %s switches"
          % (w[1], w[3]), int(w[1]) == 0 and float(w[3]) > 10)
    null("the making does: %s" % m[1], int(m[1]) > 0)
