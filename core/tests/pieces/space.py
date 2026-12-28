"""Space (30 Nov, the owner's, after the Plane and Space study,
web/docs/listening/plane-space/ on claude/plane-space-study): where the sound
sits - Width, Turn, Swing and Offset - after the Plane and before the EQ, on
the drawn pair and the heard pair alike (scope/space.h).

What would go wrong, and what is checked for it, each with its null:

- Something that played before playing differently now. Every bank preset,
  the owner's own code (Twist, Snap and Scale X and Y) and the corpus' "Wide
  and leaning" (its Scale and Shear), heard and drawn, hashed and held to the
  hashes the core at testing f7db33d made of the same scripts (space.json), Harmonic tone, Round bass and Wide
  and leaning rewritten 2 Dec when a Dyad or Mono note from silence began
  starting at nought (lonenote.py), and Wide and leaning again 8 Dec for the
  strike's change, a Dyad leap's crossfade (strikeover.py):
  none names Space, and the Plane's matrix still acts where it acted. The null
  is one of them with Space's Width at 101, which must not match. A change
  meant to move one rewrites them: SPACE_RECORD=1 PIECES_INCLUDE=<that core's
  include> python3 core/tests/pieces/run.py space.
- A move that is not linear. On a sine (no Picture, so the loop moves
  nothing), each move - Width 150, Turn 30, the swing at 0.5 Hz, the whole
  rotation at 0.5 Hz, Offset 10 ms - adds no partial: nothing farther than
  3 Hz from what the sound had, over -50 dB (the study's measure; its floor is
  -51). The null is the Plane's Mirror on the same sine, which puts its octave
  where there was nothing.
- Mono-safety only claimed. On a mono line (Draw width, Width nought, so the
  heard pair is a line), the mono sum against both ears: a Turn of 45 costs
  3.01 dB (the constant-power pan, the study's -3.01) and no more; the swing at
  0.5 Hz never costs more than that in any tenth of a second; and the null,
  the whole rotation, cancels in mono (-40 dB or below in its worst tenth of a
  second, where the study read -90 at a held 90 degrees).
- Width that changes the mono sum: at nought and at 150 the mono sum is the
  same as at 100, to a millionth; the null is a Turn, which moves it.
- Offset not the comb it says: a saw's A3 with the right 2 ms late loses, in
  mono, what cos(pi f tau) says at its fundamental (-14.5 dB at 220 Hz); the
  null is no offset.
- The drawn and heard not alike: the line's axis on the screen and in the
  ears both move from 45 to 75 degrees under a Turn of 30; the null is the
  Turn at nought.
- The Swing not following the tempo: in bars, the swing's period is the bars'
  length at the tempo (a bar at 120 is 2 s); the null is two bars, 4 s.
- A routing on the Turn read and ignored: an LFO on it moves the axis; the
  null is the same without it.
- Each hand's own: in a split with the upper hand's own Space turned, its
  note leans and the lower's does not.
- A knob turned is a step: Turn 0 to 45 at once mid-note steps no further
  than the note's own; the null is a jump nothing glides (the Plane's radius).
"""
import base64, hashlib, json, os, re
from pieces.kit import bank_today
import numpy as np

RATE = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.dirname(os.path.dirname(HERE))
ON, OFF, END = 0.2, 2.2, 2.4


def code(setup, v=15):
    return base64.b64encode(json.dumps(dict({"v": v}, **setup), separators=(",", ":")).encode()).decode().rstrip("=")


def bank():
    # In today's names (kit.bank_today: presets.h is version 17's since the free rack's R1).
    lib, base = bank_today(os.path.join(CORE, "include"))
    return [(e[0], e[1]) for sec in lib for e in sec[1]], base


PRESETS, BASE = bank()
# The owner's own code (the study's owner-code.txt) and the corpus' "Wide and leaning", the two that use the Plane's matrix.
OWNER = {"oscScan": 100, "midiMode": "poly", "pictureAmount": 96, "planeOS": 4, "planeTwist": 15, "planeSnap": 6,
         "planeScaleX": 77, "planeScaleY": 63}


def corpus(name):
    lib = json.load(open(os.path.join(CORE, "tests", "scenarios", "library-p8f.json")))
    for sec in lib:
        for e in sec[1]:
            if e[0] == name: return e[1]
    raise KeyError(name)


def recorded_grid():
    grid = [("bank:" + n, s, [60]) for n, s in PRESETS]
    grid += [("owner", OWNER, [45, 69, 73]), ("Wide and leaning", corpus("Wide and leaning"), [57, 64])]
    return grid


def script(setup, notes, what, path, extra=(), on=ON, off=OFF, end=END, v=15):
    return ([["make", RATE, code(setup, v)], ["record", what, path], ["to", on]] + [["midi", 0x90, n, 100] for n in notes]
            + list(extra) + [["to", off]] + [["midi", 0x80, n, 0] for n in notes] + [["to", end], ["record", what]])


def spectrum(x, t0=ON + 0.5, t1=OFF, n=RATE):
    s, out = int(t0 * RATE), []
    while s + n <= int(t1 * RATE):
        seg = x[s:s + n]
        w = np.hanning(len(seg))
        out.append(sum(np.abs(np.fft.rfft(seg[:, c] * w)) ** 2 for c in range(seg.shape[1])))
        s += n // 2
    return np.mean(out, axis=0)


def db(v, floor=1e-9): return float(10 * np.log10(max(v, floor)))


def added(x, ref, t1=OFF):
    """The study's: energy farther than 3 Hz from anything the source had (within 60 dB of its loudest), dB -
    over windows of two seconds, not the study's one. A turn slower than its window smears each partial's
    sidebands past 3 Hz in a one-second window: the whole rotation at 0.5 Hz read -47.5 dB there (the
    study's own reading of it, -45.9, is the same leak) and the floor, -90, in windows of two and of four."""
    n = 2 * RATE
    p, q = spectrum(x, t1=t1, n=n), spectrum(ref, t1=t1, n=n)
    hz = np.arange(len(p)) * RATE / n; band = (hz >= 20) & (hz <= 20000)
    had = q > 1e-6 * q[band].max()
    near = np.convolve(had.astype(float), np.ones(13), "same") > 0
    return db(p[band & ~near].sum() / max(p[band].sum(), 1e-30))


def mono_loss(seg):
    """The study's: the mono sum's level against both ears' powers, dB (nought for a mono signal)."""
    return db(np.mean((seg[:, 0] + seg[:, 1]) ** 2) / max(2 * np.mean(seg[:, 0] ** 2 + seg[:, 1] ** 2), 1e-30))


def axis(x, t0=ON + 0.6, t1=OFF):
    seg = x[int(t0 * RATE):int(t1 * RATE)]
    w, v = np.linalg.eigh(np.cov(seg.T))
    a = v[:, -1]
    return float(np.degrees(np.arctan2(a[1], a[0])) % 180)


def run(kit):
    check, null = kit.check, kit.null
    where = os.path.join(os.path.dirname(kit.build("render_cpp")), "space.f32")

    def raw(lines):
        kit.render(lines, raw=True)
        return open(where, "rb").read()

    def heard(setup, notes=(57,), extra=(), what="prelimit", width=2, **kw):
        return np.frombuffer(raw(script(setup, list(notes), what, where, extra, **kw)), dtype=np.float32).reshape(-1, width).astype(float)

    def drawn(setup, notes=(57,), **kw):
        lanes = heard(setup, notes, what="lanes", width=6, **kw)
        return lanes[:, 0:2] + lanes[:, 2:4]

    # --- what played before plays as it did ---
    if os.environ.get("SPACE_RECORD"):
        got = {name + "|" + what: hashlib.sha1(raw(script(setup, notes, what, where, off=1.4, end=1.6))).hexdigest()[:16]
               for name, setup, notes in recorded_grid() for what in ("prelimit", "lanes")}
        json.dump(got, open(os.path.join(HERE, "space.json"), "w"), indent=1)
        print("    wrote space.json: %d renders from %s" % (len(got), os.environ.get("PIECES_INCLUDE", "core/include")))
        return
    rec = json.load(open(os.path.join(HERE, "space.json")))
    grid = {name: (setup, notes) for name, setup, notes in recorded_grid()}
    moved = [k for k in rec if hashlib.sha1(raw(script(*grid[k.split("|")[0]], k.split("|")[1], where, off=1.4, end=1.6))).hexdigest()[:16] != rec[k]]
    check("every bank preset, the owner's code and Wide and leaning render as the core at testing f7db33d did, and the lone note's change, and the strike's change (8 Dec): Dyad and Mono, and held routes' walk in any mode, and the shaper's past from silence (9 Dec): Dyad and Mono, and the Picture's root curve, its default of 36 and Memory's turn in Poly (18 to 21 Dec), and Slow pad struck at 60 without its Swell and closed to 500 Hz (27 Dec): %d renders, "
          "heard and drawn, to the bit" % len(rec), not moved, str(moved))
    s, n = grid["owner"]
    wider = hashlib.sha1(raw(script(dict(s, spaceWidth=101), n, "prelimit", where, off=1.4, end=1.6))).hexdigest()[:16]
    null("and the owner's code with Space's Width at 101 does not match", wider != rec["owner|prelimit"])

    # --- linear: no new partials ---
    sine = dict(BASE, midiMode="poly", pictureAmount=0)
    long = dict(off=8.2, end=8.4)
    dry = heard(sine, **long)
    moves = {"Width 150": {"spaceWidth": 150}, "Turn 30": {"spaceTurn": 30}, "swing 0.5 Hz": {"spaceSwing": 50},
             "whole rotation 0.5 Hz": {"spaceSwing": 50, "spaceFull": True}, "Offset 10 ms": {"spaceOffset": 100}}
    adds = {k: added(heard(dict(sine, **v), **long), dry, 8.2) for k, v in moves.items()}
    floor = added(dry, dry, 8.2)
    print("    new partials, dB: %s; the sine's own floor %.1f" % ({k: round(v, 1) for k, v in adds.items()}, floor))
    check("no move adds a partial: nothing new over -50 dB on a sine, for each of Width, Turn, the swing, the rotation and Offset",
          all(v < -50 for v in adds.values()), str({k: round(v, 1) for k, v in adds.items()}))
    mirror = added(heard(dict(sine, planeMirror=3), **long), dry, 8.2)
    null("the Plane's Mirror on the same sine puts its octave where there was nothing", mirror > -30, "%.1f dB" % mirror)

    # --- mono-safe, on a mono line ---
    line = dict(BASE, shape="ramp", midiMode="poly", widthDrawn=True, soundWidth=0, pictureAmount=0)
    seg = lambda x: x[int((ON + 0.6) * RATE):int(OFF * RATE)]
    # In windows of 5 ms: a turning line sits near the cancelling angle only briefly.
    worst = lambda x: min(mono_loss(w) for w in np.array_split(seg(x), int((OFF - ON - 0.6) * 200)))
    t45 = mono_loss(seg(heard(dict(line, spaceTurn=45))))
    check("a Turn of 45 on a mono line costs the constant-power pan's 3.01 dB in mono and no more", abs(t45 + 3.01) < 0.05, "%.2f dB" % t45)
    sw = worst(heard(dict(line, spaceSwing=50)))
    check("the swing at 0.5 Hz never costs more than that in any 5 ms", sw >= -3.02, "worst %.2f dB" % sw)
    # About a Turn of 30 the swing has 15 degrees left to swing in, and a routing on a Turn of 45 none: neither passes 45.
    sw30 = worst(heard(dict(line, spaceTurn=30, spaceSwing=50)))
    check("swinging about a Turn of 30 it still never costs more than 3.01 dB", sw30 >= -3.02, "worst %.2f dB" % sw30)
    pushed = worst(heard(dict(line, spaceTurn=45, mod="lfo1>gen.spaceTurn@1.000", l0s="square", l0r=1)))
    check("nor does a routing pushing a Turn of 45 further: the turn stops at 45", pushed >= -3.02, "worst %.2f dB" % pushed)
    # The rotation at 0.2 Hz reaches the cancelling angle a quarter of a turn in, 1.25 s, within the held stretch.
    full = worst(heard(dict(line, spaceSwing=20, spaceFull=True)))
    null("the whole rotation cancels in mono at its worst moment (-40 dB or below; the study's -90 at 90 degrees)", full <= -40,
         "worst %.1f dB" % full)

    # --- Width keeps the mono sum ---
    stereo = dict(BASE, shape="ramp", midiMode="poly", pictureAmount=0)
    mono = lambda x: x[:, 0] + x[:, 1]
    ref = mono(heard(stereo))
    widths = [float(np.abs(mono(heard(dict(stereo, spaceWidth=w))) - ref).max()) for w in (0, 150)]
    check("Width at nought and at 150 leaves the mono sum as it was, to a millionth", max(widths) < 1e-6, str(widths))
    turned = float(np.abs(mono(heard(dict(stereo, spaceTurn=20))) - ref).max())
    null("a Turn moves it, so the comparison can see a change", turned > 1e-3, "%g" % turned)

    # --- Offset is a comb in mono ---
    saw = dict(BASE, shape="ramp", midiMode="poly", widthDrawn=True, soundWidth=0, pictureAmount=0)
    def at220(x):
        p = spectrum(np.stack([mono(x), mono(x)], 1))
        return db(p[217:224].sum())
    comb = at220(heard(dict(saw, spaceOffset=20))) - at220(heard(saw))
    want = 20 * np.log10(abs(np.cos(np.pi * 220 * 0.002)))
    check("the right 2 ms late loses at A3's fundamental, in mono, what cos(pi f tau) says (%.1f dB)" % want, abs(comb - want) < 0.5,
          "%.2f dB" % comb)
    none = at220(heard(saw)) - at220(heard(saw))
    null("with no offset nothing is lost", abs(none) < 1e-9 and abs(want) > 10)

    # --- drawn and heard alike ---
    h0, d0 = axis(heard(line)), axis(drawn(line))
    h30, d30 = axis(heard(dict(line, spaceTurn=30))), axis(drawn(dict(line, spaceTurn=30)))
    check("a Turn of 30 moves the line's axis from 45 to 75 degrees in the ears and on the screen alike",
          abs(h30 - 75) < 0.5 and abs(d30 - 75) < 0.5, "heard %.2f, drawn %.2f" % (h30, d30))
    null("at nought both are at 45", abs(h0 - 45) < 0.5 and abs(d0 - 45) < 0.5, "heard %.2f, drawn %.2f" % (h0, d0))

    # --- the swing in bars follows the tempo ---
    def period(setup):
        x = heard(setup, off=8.2, end=8.3)[int((ON + 0.5) * RATE):int(8.2 * RATE)]
        # How far the line leans each 20 ms, and the swing's period from its mean crossings.
        hop = RATE // 50
        lean = np.array([np.mean(x[k:k + hop, 1] ** 2) - np.mean(x[k:k + hop, 0] ** 2) for k in range(0, len(x) - hop, hop)])
        lean -= lean.mean()
        ups = np.nonzero((lean[:-1] < 0) & (lean[1:] >= 0))[0]
        return float(np.median(np.diff(ups))) * hop / RATE if len(ups) > 2 else 0.0
    bar = period(dict(line, spaceSync="1", bpm=120))
    two = period(dict(line, spaceSync="1/2", bpm=120))
    check("a Swing of a bar at 120 swings every 2 s", abs(bar - 2) < 0.1, "%.2f s" % bar)
    null("and of half a bar every 1 s", abs(two - 1) < 0.05, "%.2f s" % two)

    # --- a routing on the Turn ---
    routed = axis(heard(dict(line, mod="lfo1>gen.spaceTurn@1.000", l0s="square", l0r=1)))
    check("a routing on Space's Turn moves the line", abs(routed - 45) > 5, "axis %.1f" % routed)
    null("without it the line stays at 45", abs(h0 - 45) < 0.5, "axis %.1f" % h0)

    # --- each hand's own ---
    split = dict(line, layers="split", splitAt=60, bShape="ramp", bPlane=True, bSpaceTurn=30)
    up, low = axis(heard(split, (72,))), axis(heard(split, (48,)))
    check("in a split the upper hand's own Turn leans its note to 75 degrees", abs(up - 75) < 0.5, "%.2f" % up)
    null("and leaves the lower hand's at 45", abs(low - 45) < 0.5, "%.2f" % low)

    # --- a knob turned at once ---
    def jumps(control, at=1.0):
        x = heard(sine, extra=[["to", at], ["slider", *control]])
        d = np.abs(np.diff(x, axis=0)).max(axis=1)
        i = int(at * RATE)
        # The note's own steps before the change and well after it: a sine turned is louder in one channel.
        return float(d[i - 50:i + 3000].max()), max(float(d[int(0.6 * RATE):i - 500].max()), float(d[i + 6000:int(1.9 * RATE)].max()))
    near, steady = jumps(["sp1-turn", "45"])
    check("Turn from nought to 45 at once mid-note steps no further than the note does on its own", near <= 1.2 * steady,
          "%.4f against %.4f" % (near, steady))
    near_r, steady_r = jumps(["sp1-offset", "200"])
    check("and so does the Offset from nought to 20 ms", near_r <= 1.2 * steady_r, "%.4f against %.4f" % (near_r, steady_r))
    jn, js = heard(dict(sine, planeLimit=2, planeRadius=20), extra=[["to", 1.0], ["slider", "pl1-radius", "60"]]), None
    d = np.abs(np.diff(jn, axis=0)).max(axis=1)
    null("a fold's radius moved at once reads as a step past the note's own", d[int(1.0 * RATE) - 50:int(1.0 * RATE) + 3000].max()
         > 1.2 * d[int(0.6 * RATE):int(1.0 * RATE) - 500].max())
