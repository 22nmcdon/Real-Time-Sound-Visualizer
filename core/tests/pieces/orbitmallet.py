"""Orbit's Mallet (2 Dec, the owner's, after two blind rounds on
claude/orbit-excite-study): a burst of each note's own first eight harmonics
into Orbit's modes at its start, never into the dry (orbit.h's orbitStrike).
What would go wrong, and what is checked for it, each with its null seen red:

- Nought not today's Orbit. At a Mallet of nought every bank sound, as
  shipped and with Orbit at Ring 60 in its own mode, and round 2's four
  phrases, are the same to the bit, heard and drawn, as a copy of the core
  with the Mallet's paths taken out. The null: Mallet 1 is not.
- A dead stretch. Every 5 per cent of the Mallet changes a chord struck and
  let go and a note after it, on a sine at Ring 25, 55 and 85 and Colour 0,
  50 and 100, the felt piano and a glass pluck, by at least -70 dB of the
  ring itself (the wet less the dry); being linear, every step is alike.
  The null: a core whose Mallet stops at 50 reads its dead stretch.
- Louder only. The burst at Mallet 50 is the burst at 100 at half the level:
  the same shape (correlation over 0.999) at -6 dB, within half a decibel.
  The null: a Mallet that lengthened its fall as it rose fails it.
- The onset. At full Mallet every note's first 50 ms stays within 2 dB of
  today's Orbit in peak and in crest (peak over RMS) on round 2's
  calibration phrases, the level they fixed. The null: round 1's level,
  0.395, does not.
- The limiter. At full Mallet it does not act at any of those onsets: the
  heard pair is the pre-limit pair at one gain, to 0.05 dB, through each
  note's first 50 ms. The null: the Mallet ten times as loud makes it act.
  Nor on a sine triad at velocity 70 at Ring 55, 85 and 100 and Colour 0,
  50 and 100. At velocity 100 that triad already drives the limiter under
  today's Orbit, so the Mallet's onset moves it further: the numbers are
  printed and not held - a known limitation.
- Loudness. At full Mallet each phrase is within 0.2 dB of today's Orbit.
  The null: ten times as loud with its count in the trim taken out is not.
- A pad that swells in is barely struck: its burst, at the attack's 600 ms,
  is at least 20 dB under the same pad's with a 1 ms attack. The null: a
  burst that ignored the voice's envelope strikes it as hard.
- Mono and Dyad. A lone note from silence is struck, about as hard as in
  Poly (within 6 dB); a legato note is not, its ring's difference falling
  through the new note; with Retrigger it is struck again, which is the
  same reading going the other way, and so its null.
- The burst itself. Counted in the trim (a note struck at velocity 1, its
  burst 84 dB down, is today's Orbit at one gain under nought; the null, no
  count, is at nought). Held to Ring 55's at Ring 25, 85 and 100 within 2.5
  dB (nulls: growing with the Ring, and not divided by the modes' decay).
  Turning, its left a quarter of each harmonic late (null: in step, a
  line). Mono's and Dyad's from silence Poly's, correlation over 0.7 at
  Phase 0, 45 and 90 (null: a quarter turn on, as first built). Its crest
  low, Schroeder's phases' 8.9 dB on the mean of twelve against 10.5 (null:
  the harmonics in phase, 13.2). A chord
  struck in one sample not the sum of its notes struck alone (null: no
  shift, which is that sum).
- A note held while Orbit is out is not struck when it comes in.
- The governor: nothing new to count. The units of a chord held and let go
  are the same at Mallet 100 as at nought; Orbit off differs.
"""
import hashlib, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from pieces.clicks import broken
from pieces.headroom import bank, code
from pieces.kit import BUILD

RATE = 48000
WIN = 0.050

# Round 2's sounds of its own (study.py on claude/orbit-excite-study): a soft pad, slow in, and a glass pluck.
SOFTPAD = {"shape": "triangle", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 40, "vcfType": 1, "vcfCut": 560,
           "atk": 600, "dec": 900, "sus": 85, "rel": 1500, "display": "xy", "persistence": "0.12", "pictureAmount": 0}
GLASS = {"shape": "sine", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 50, "atk": 1, "dec": 1400, "sus": 0,
         "rel": 900, "display": "xy", "persistence": "0.3", "pictureAmount": 0}
TAIL = 2.5
# Every phrase starts after the instrument has run two seconds, as round 2's renders did: a note
# struck sooner meets Scan unread (web/README.md, 2 Dec), which the felt piano would hear.
LEAD = 2.0


# Round 2's phrases, each (on, off, note, velocity) and its end.
def melody():
    ev, t = [], 0.2
    for n, beats, v in [(69, 1, 90), (72, 1, 70), (76, 1, 100), (74, 0.5, 60), (72, 0.5, 75), (71, 1, 85), (69, 2, 70)]:
        ev.append((t, t + beats * 0.5 * 0.92, n, v)); t += beats * 0.5
    return ev, t


def chords():
    am_f_c_g = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]
    return [(0.2 + i * 2.2, 0.2 + (i + 1) * 2.2 - 0.12, n, 80) for i, ch in enumerate(am_f_c_g) for n in ch], 0.2 + 4 * 2.2


def held():
    return [(0.2, 6.2, n, 80) for n in (57, 60, 64)], 6.2


def tune():
    notes = [(76, 72), (79, 96), (74, 60), (72, 84), (81, 110), (76, 66), (72, 90)]
    return [(0.2 + i * 1.5, 0.6 + i * 1.5, n, v) for i, (n, v) in enumerate(notes)], 0.2 + len(notes) * 1.5


def dynamics():
    ev, t = [], 0.2
    for v in (30, 50, 70, 90, 110, 127):
        ev.append((t, t + 0.6, 64, v)); t += 0.8
    return ev, t


def struck():
    return [(0.1, 1.6, n, 100) for n in (57, 61, 64)] + [(2.2, 2.7, 52, 100)], 2.7


def struck70():
    return [(0.1, 1.6, n, 70) for n in (57, 61, 64)] + [(2.2, 2.7, 52, 70)], 2.7


def events(phrase):
    ev, end = phrase()
    msgs = sorted([(a, [0x90, n, v]) for a, b, n, v in ev] + [(b, [0x80, n, 0]) for a, b, n, v in ev],
                  key=lambda e: (e[0], e[1][0] == 0x90))
    return [(round(LEAD + t, 4), m) for t, m in msgs], LEAD + end + TAIL, sorted({round(LEAD + a, 4) for a, b, n, v in ev})


def _render(exe, setup, version, ev, end, whats=("prelimit",)):
    tag = hashlib.sha1(json.dumps([exe, setup, ev, end, whats], sort_keys=True).encode()).hexdigest()[:16]
    outs = {w: os.path.join(BUILD, "orbitmallet-%s-%d-%s.f32" % (tag, os.getpid(), w)) for w in whats}
    script = os.path.join(BUILD, "orbitmallet-%s-%d.txt" % (tag, os.getpid()))
    lines = [["make", RATE, code(setup, version)]] + [["record", w, outs[w]] for w in whats]
    for t, m in ev: lines += [["to", t], ["midi", *m]]
    lines += [["to", end]] + [["record", w] for w in whats]
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([exe, script], check=True, capture_output=True)
    got = {}
    for w, p in outs.items():
        got[w] = np.fromfile(p, dtype=np.float32).astype(float)
        if w != "lanes": got[w] = got[w].reshape(-1, 2)
        os.remove(p)
    os.remove(script)
    return got if len(whats) > 1 else got[whats[0]]


def db(a, b):
    return 10 * np.log10(max(np.mean(a ** 2), 1e-30) / max(np.mean(b ** 2), 1e-30))


def onset(x, ts):
    """Over every note-on's first 50 ms: the largest peak and the largest crest, dB (round 2's study2.py)."""
    pk, cr = 0, -99
    for t in ts:
        seg = x[int(t * RATE):int((t + WIN) * RATE)]
        p = np.abs(seg).max(); r = np.sqrt(np.mean(seg ** 2))
        pk = max(pk, p); cr = max(cr, 20 * np.log10(p / max(r, 1e-12)))
    return 20 * np.log10(max(pk, 1e-12)), cr


def orbit(ring, colour, mallet=0):
    # The Mallet is an instance field born after version 17 (the bank is stamped 16), so it is written as the
    # instance's: a flat "orbitMallet" would be no name the 16 -> 17 pass renames, and the face drops it.
    return {"planeType": "orbit", "orbitRing": ring, "orbitColour": colour, "pl1.orbitMallet": mallet}


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")
    sounds, version = bank()
    S = dict(sounds)
    sine = dict(S["the base (Plain sine)"], midiMode="poly")
    felt = dict(S["Felt piano"])
    pool = ThreadPoolExecutor(max(1, min(8, os.cpu_count() or 1)))
    R = lambda exe_, setup, phrase, whats=("prelimit",): _render(exe_, setup, version, *events(phrase)[:2], whats)

    # The core with the Mallet's paths taken out: no burst fed in, and no count of it in the trim.
    without = broken(kit, "mallet-out", [
        ("orbit.h", "  if (m.age < 0) return z;\n  const long n = m.age++;", "  return z;\n  const long n = m.age++;"),
        ("orbit.h", "    s.trimK += kOrbitMalletTrim * m * m * s.malletScale;", "")])

    # --- nought is today's Orbit, to the bit ---
    rows = [(sine, melody, 55, 50), (felt, chords, 55, 50), (SOFTPAD, held, 85, 75), (GLASS, tune, 55, 50)]
    cases = [(name, dict(s), struck) for name, s in sounds] + \
            [(name + " with Orbit", dict(s, **orbit(60, 50)), struck) for name, s in sounds] + \
            [("round 2's %s" % ph.__name__, dict(s, **orbit(r, c)), ph) for s, ph, r, c in rows]

    def whole(exe_, setup, phrase):
        got = R(exe_, setup, phrase, ("heard", "lanes"))
        return hashlib.sha1(got["heard"].tobytes() + got["lanes"].tobytes()).hexdigest()
    same = list(pool.map(lambda c: whole(exe, c[1], c[2]) == whole(without, c[1], c[2]), cases))
    check("at a Mallet of nought, %d sounds - the bank as shipped and with Orbit at Ring 60, and round 2's four phrases - "
          "are today's Orbit to the bit, heard and drawn" % len(cases), all(same),
          str([c[0] for c, s in zip(cases, same) if not s]))
    struck1 = [whole(exe, dict(s, **orbit(r, c, 1)), ph) != whole(without, dict(s, **orbit(r, c, 1)), ph) for s, ph, r, c in rows]
    null("at a Mallet of 1 each of round 2's phrases is not", all(struck1), str(struck1))

    # --- no dead stretch: every 5 per cent changes the sound ---
    def steps(exe_, setup, ring, colour):
        dry = R(exe_, setup, struck)
        xs = list(pool.map(lambda m: R(exe_, dict(setup, **orbit(ring, colour, m)), struck), range(0, 101, 5)))
        return [(5 * i, db(xs[i] - xs[i - 1], xs[0] - dry)) for i in range(1, len(xs))]
    ladder = [("a sine, Ring %d, Colour %d" % (r, c), sine, r, c) for r in (25, 55, 85) for c in (0, 50, 100)]
    ladder += [("the felt piano", felt, 55, 50), ("a glass pluck", GLASS, 55, 50)]
    worst = None
    for name, setup, r, c in ladder:
        low = min(steps(exe, setup, r, c), key=lambda s: s[1])
        if worst is None or low[1] < worst[1]: worst = (name + ", Mallet %d" % low[0], low[1])
    # Linear in level, so every step is the same size: the floor is far under the least step measured (-40 dB
    # of the ring, a sine at Ring 85 and Colour 0, where Orbit's own ring is strongest) and far over the null's.
    check("every 5 per cent of the Mallet changes a sine at Ring 25, 55 and 85 and Colour 0, 50 and 100, the felt piano "
          "and a glass pluck: the least step %.1f dB of the ring (%s)" % (worst[1], worst[0]), worst[1] > -70)
    stuck = broken(kit, "mallet-stuck", [("orbit.h", "  const double m = std::isfinite(mallet) ? std::fmax(0.0, std::fmin(1.0, mallet)) : 0;",
                                          "  const double m = std::isfinite(mallet) ? std::fmax(0.0, std::fmin(0.5, mallet)) : 0;")])
    ss = min(s[1] for s in steps(stuck, sine, 55, 50))
    null("a Mallet that stops at 50 reads its dead stretch: %.0f dB" % ss, ss < -70)

    # --- louder only: the burst at 50 is the burst at 100, at half the level ---
    def halves(exe_):
        x0, x50, x100 = (R(exe_, dict(sine, **orbit(55, 50, m)), struck) for m in (0, 50, 100))
        a, b = (x50 - x0).ravel(), (x100 - x0).ravel()
        return float(np.dot(a, b) / np.sqrt(np.dot(a, a) * np.dot(b, b))), db(a, b)
    corr, level = halves(exe)
    check("the burst at Mallet 50 is the burst at 100 at half the level: correlation %.5f, %.2f dB" % (corr, level),
          corr > 0.999 and abs(level + 6.02) < 0.5)
    longer = broken(kit, "mallet-longer", [("orbit.h", "  const double e = orbitMalletAt(static_cast<double>(n), s.malletRiseN, s.malletFallN)",
                                            "  const double e = orbitMalletAt(static_cast<double>(n), s.malletRiseN, s.malletFallN * (0.2 + m.level))")])
    lc, ll = halves(longer)
    null("a Mallet whose fall lengthened as it rose is not louder only: correlation %.4f, %.2f dB" % (lc, ll),
         not (lc > 0.999 and abs(ll + 6.02) < 0.5))

    # --- the onset, the limiter and the loudness, on round 2's calibration phrases at full Mallet ---
    cal = rows + [(sine, dynamics, 55, 50)]

    def onsets(exe_, rows_=None):
        out = []
        for s, ph, r, c in rows_ or cal:
            ts = events(ph)[2]
            p0, c0 = onset(R(exe_, dict(s, **orbit(r, c)), ph), ts)
            p1, c1 = onset(R(exe_, dict(s, **orbit(r, c, 100)), ph), ts)
            out.append(("%s %d/%d" % (ph.__name__, r, c), round(p1 - p0, 2), round(c1 - c0, 2)))
        return out
    on = onsets(exe)
    check("at full Mallet every note's first 50 ms is within 2 dB of today's Orbit in peak and crest on round 2's phrases: %s" % on,
          all(p <= 2 and c <= 2 for _, p, c in on))
    loud = broken(kit, "mallet-round1", [("orbit.h", "inline constexpr double kOrbitMalletLevel = 0.11404,",
                                          "inline constexpr double kOrbitMalletLevel = 0.395418,")])
    on1 = onsets(loud)
    null("at round 1's level, 0.395, they are not: %s" % on1, not all(p <= 2 and c <= 2 for _, p, c in on1))
    # Round 2 tried no chord on a sine: a triad at velocity 100, at Ring 55, 85 and 100 and Colour 0 and 100, holds too.
    triads = [(sine, struck, r, c) for r in (55, 85, 100) for c in (0, 100)]
    ont = onsets(exe, triads)
    check("and on a sine triad at velocity 100, Ring 55, 85 and 100, Colour 0 and 100: %s" % ont, all(p <= 2 and c <= 2 for _, p, c in ont))
    together = broken(kit, "mallet-together", [("orbit.h", "inline constexpr double kOrbitMalletTurn = 2.399963229728653;",
                                                "inline constexpr double kOrbitMalletTurn = 0;"),
                                               ("orbit.h", "    s.malletScale = at55 / s.amount;", "    s.malletScale = 1;")])
    on0 = onsets(together, triads)
    null("with a chord's bursts peaking together and the ring growing with Ring, as first built, they are not: %s" % on0,
         not all(p <= 2 and c <= 2 for _, p, c in on0))

    def limited(exe_, rows_, mallet=100):
        """The most the limiter's gain moved through any note's first 50 ms, dB: the heard pair against the
        pre-limit one, which below the threshold differ by one gain (the headroom and the limiter's makeup)."""
        most = 0
        for s, ph, r, c in rows_:
            got = R(exe_, dict(s, **orbit(r, c, mallet)), ph, ("heard", "prelimit"))
            h, p = got["heard"], got["prelimit"]
            lat = 288  # the limiter's look-ahead at 48 kHz: the heard pair this late
            for t in events(ph)[2]:
                a, b = int(t * RATE), int((t + WIN) * RATE)
                hp, pp = h[a + lat:b + lat], p[a:b]
                m = np.abs(pp) > 1e-3 * np.abs(pp).max()
                g = 20 * np.log10(np.abs(hp[m] / pp[m]))
                most = max(most, float(g.max() - g.min()))
        return most
    lm = limited(exe, cal)
    check("at full Mallet the limiter does not act at any onset of round 2's phrases: its gain moves %.3f dB at most" % lm, lm < 0.05)
    # A sine triad is louder than any of them. At velocity 70 it is held: no limiting at any onset, Ring 55, 85 and
    # 100, Colour 0, 50 and 100. At velocity 100 today's Orbit already drives the limiter at Ring 55 (1.5 dB at Colour
    # 50) and brings it to the threshold elsewhere, so any onset growth the 2 dB rule allows moves it: those numbers
    # are printed, not held - a known limitation, said in web/README.md.
    tri = [(sine, struck70, r, c) for r in (55, 85, 100) for c in (0, 50, 100)]
    l70 = max(limited(exe, [row]) for row in tri)
    check("a sine triad at velocity 70, Ring 55, 85 and 100, Colour 0, 50 and 100: the limiter does not act at any onset "
          "at full Mallet, %.3f dB at most" % l70, l70 < 0.05)
    loud = [("Ring %d Colour %d" % (r, c), round(limited(exe, [(sine, struck, r, c)], 0), 2), round(limited(exe, [(sine, struck, r, c)]), 2))
            for r in (55, 85, 100) for c in (0, 50, 100)]
    print("    at velocity 100, the limiter's movement at the onsets, today's Orbit and at full Mallet, dB: %s" % loud)
    tenfold = broken(kit, "mallet-tenfold", [("orbit.h", "inline constexpr double kOrbitMalletLevel = 0.11404, kOrbitMalletTrim = 0.001901;",
                                              "inline constexpr double kOrbitMalletLevel = 1.1404, kOrbitMalletTrim = 0;")])
    lt = limited(tenfold, cal)
    null("ten times as loud, it does: %.2f dB" % lt, lt >= 0.05)

    def loudness(exe_):
        out = []
        for s, ph, r, c in cal:
            end = events(ph)[1]
            x0, x1 = R(exe_, dict(s, **orbit(r, c)), ph), R(exe_, dict(s, **orbit(r, c, 100)), ph)
            a = int((LEAD + 0.2) * RATE)
            out.append((ph.__name__, round(db(x1[a:], x0[a:]), 3)))
        return out
    lv = loudness(exe)
    check("at full Mallet each phrase is within 0.2 dB of today's Orbit's loudness: %s" % lv, all(abs(v) <= 0.2 for _, v in lv))
    lt = loudness(tenfold)
    null("ten times as loud, uncounted in the trim, it is not: %s" % lt, not all(abs(v) <= 0.2 for _, v in lt))

    # --- a pad that swells in is barely struck ---
    def pad_burst(exe_, atk):
        pad = dict(SOFTPAD, atk=atk)
        return R(exe_, dict(pad, **orbit(85, 75, 100)), held) - R(exe_, dict(pad, **orbit(85, 75)), held)
    def swell(exe_):
        a, b = int((LEAD + 0.2) * RATE), int((LEAD + 0.4) * RATE)
        return db(pad_burst(exe_, 600)[a:b], pad_burst(exe_, 1)[a:b])
    sw = swell(exe)
    check("a pad that swells in over 600 ms is barely struck: its burst %.1f dB under the same pad's with a 1 ms attack" % sw, sw < -20)
    deaf = broken(kit, "mallet-deaf", [("voices.h", "c.rate, voice.phase, voice.orbitHz, amp, Cplx(lateBy(heardQuarter), a));",
                                        "c.rate, voice.phase, voice.orbitHz, vx.level * duck, Cplx(lateBy(heardQuarter), a));")])
    sd = swell(deaf)
    null("a burst that ignored the voice's envelope strikes it as hard: %.1f dB" % sd, sd > -20)

    # --- Mono and Dyad: struck from silence, not by a legato note unless Retrigger strikes again ---
    # The burst's ring alone: the Mallet against a copy that strikes nothing but trims the same, so a note added
    # under the trim (a dyad's second) is not read as a strike.
    unstruck = broken(kit, "mallet-unstruck", [("orbit.h", "  if (m.age < 0) return z;\n  const long n = m.age++;", "  return z;\n  const long n = m.age++;")])
    def burst(setup, ev, end):
        s = dict(setup, **orbit(55, 50, 100))
        return _render(exe, s, version, ev, end) - _render(unstruck, s, version, ev, end)
    lone = [(0.2, [0x90, 69, 100]), (0.6, [0x80, 69, 0])]
    poly_lone = burst(sine, lone, 1.0)
    win = lambda x, t, w=0.06: x[int(t * RATE):int((t + w) * RATE)]
    legato = [(0.2, [0x90, 69, 100]), (0.8, [0x90, 72, 100]), (1.4, [0x80, 69, 0]), (1.4, [0x80, 72, 0])]
    for mode in ("mono", "dyad"):
        m = dict(sine, midiMode=mode)
        lone_db = db(win(burst(m, lone, 1.0), 0.2), win(poly_lone, 0.2))
        check("%s: a lone note from silence is struck, about as hard as in Poly: %+.1f dB" % (mode, lone_db), abs(lone_db) < 6)
        x = burst(m, legato, 2.0)
        lg = db(win(x, 0.8), win(x, 0.74))
        check("%s: a legato note is not struck again, the burst's difference falling through it: %+.1f dB" % (mode, lg), lg < 0)
        xr = burst(dict(m, midiRetrig=True), legato, 2.0)
        rt = db(win(xr, 0.8), win(xr, 0.74))
        null("%s with Retrigger: the same reading sees the note struck again: %+.1f dB" % (mode, rt), rt > 6)
        again = [(0.2, [0x90, 69, 100]), (0.5, [0x80, 69, 0]), (2.0, [0x90, 72, 100]), (2.4, [0x80, 72, 0])]
        y = burst(m, again, 3.0)
        ag = db(win(y, 2.0), win(y, 1.94))
        check("%s: a note after the last was let go is struck: %+.1f dB" % (mode, ag), ag > 6)

    # --- a note held while Orbit is out is never struck late, when Orbit comes in ---
    def late(exe_, on_at):
        out, script = (os.path.join(BUILD, "orbitmallet-late-%d-%s.%s" % (os.getpid(), os.path.basename(exe_), x)) for x in ("f32", "txt"))
        lines = [["make", RATE, code(dict(sine, **orbit(0, 50, 100)), version)], ["record", "prelimit", out], ["to", 1.0]]
        lines += [["slider", "pl1-orbitRing", "60"]] if on_at == 0 else []
        lines += [["to", 1.2], ["midi", 0x90, 69, 100], ["to", 1.2 + on_at]] + ([["slider", "pl1-orbitRing", "60"]] if on_at else [])
        lines += [["to", 2.0], ["record", "prelimit"]]
        with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
        subprocess.run([exe_, script], check=True, capture_output=True)
        x = np.fromfile(out, dtype=np.float32).reshape(-1, 2).astype(float)
        for p in (out, script): os.remove(p)
        return x
    a = int(1.5 * RATE)
    lt = db(late(exe, 0.3)[a:] - late(unstruck, 0.3)[a:], late(unstruck, 0.3)[a:])
    check("a note held while Orbit is at Ring nought is not struck when the Ring comes up 0.3 s later: %.0f dB of the sound" % lt, lt < -200)
    on = db(late(exe, 0)[int(1.2 * RATE):] - late(unstruck, 0)[int(1.2 * RATE):], late(unstruck, 0)[int(1.2 * RATE):])
    null("the same reading of a note struck with Orbit already in sees its strike: %.0f dB" % on, on > -60)

    # --- the burst itself: counted in the trim, the same at every Ring, turned, and Mono's Poly's ---
    def burst_of(exe_, setup, ev, end, ring=55, colour=50):
        s = dict(setup, **orbit(ring, colour, 100))
        return _render(exe_, s, version, ev, end) - _render(unstruck, s, version, ev, end)
    # Struck at velocity 1 the burst is 84 dB down, so what is left is the trim's count: the note at one gain.
    soft = [(0.2, [0x90, 69, 1]), (0.6, [0x80, 69, 0])]
    def trim_gain(exe_):
        x1 = _render(exe_, dict(sine, **orbit(55, 50, 100)), version, soft, 1.0)
        x0 = _render(exe, dict(sine, **orbit(55, 50)), version, soft, 1.0)
        g = np.sum(x1 * x0) / np.sum(x0 ** 2)
        return 20 * np.log10(g), db(x1 - g * x0, x0)
    tg, tr = trim_gain(exe)
    check("the trim counts the Mallet: a note struck so softly its burst is nothing is today's Orbit at one gain, "
          "%.3f dB (the rest %.0f dB)" % (tg, tr), tg < -0.01 and tr < -70)
    tgo, _ = trim_gain(without)
    null("without the count in the trim it is today's at %.3f dB" % tgo, tgo >= -0.01)
    # The burst's ring is held to Ring 55's (malletScale) and divided by the modes' decay (so a long Ring does
    # not swell it): each Ring's burst over its first 60 ms within 2.5 dB of Ring 55's.
    def ring_levels(exe_):
        b55 = win(burst_of(exe_, sine, lone, 1.0, 55), 0.2)
        return [round(db(win(burst_of(exe_, sine, lone, 1.0, r), 0.2), b55), 2) for r in (25, 85, 100)]
    rl = ring_levels(exe)
    check("the burst at Ring 25, 85 and 100 is Ring 55's within 2.5 dB: %s" % rl, all(abs(v) <= 2.5 for v in rl))
    for name, rep in (("growing with the Ring, as first built", ("    s.malletScale = at55 / s.amount;", "    s.malletScale = 1;")),
                      ("not divided by the decay", ("m.a0 = kOrbitMalletLevel * s.malletScale * v / g / s.malletSum;",
                                                    "m.a0 = kOrbitMalletLevel * s.malletScale * v / 0.001 / s.malletSum;"))):
        rn = ring_levels(broken(kit, "mallet-ring-" + name.split()[0], [("orbit.h",) + rep]))
        null("null: a burst %s is not: %s" % (name, rn), not all(abs(v) <= 2.5 for v in rn))
    # Turned as the voice turns: its left a quarter of each harmonic late, so the burst goes round rather than
    # along a line - the mean of x[n]y[n+1] - y[n]x[n+1] over its power.
    def turning(x):
        x = win(x, 0.2, 0.05)
        return np.mean(x[:-1, 0] * x[1:, 1] - x[:-1, 1] * x[1:, 0]) / np.mean(x ** 2)
    tn = turning(poly_lone)
    check("the burst turns, its left a quarter of each harmonic late: %.3f" % tn, abs(tn) > 0.02)
    tf = turning(burst_of(broken(kit, "mallet-flat", [("orbit.h", "std::polar(on, ph - k * kPi / 2);", "std::polar(on, ph);")]), sine, lone, 1.0))
    null("a burst with its channels in step goes along a line: %.3f" % tf, abs(tf) <= 0.02)
    # Mono and Dyad strike at the note's own phase, as Poly follows the voice's whatever the Phase: from
    # silence, on a whole number of the note's cycles, the burst is Poly's (a sample or so apart, so not 1).
    def like_poly(exe_):
        out = []
        for ph in (0, 45, 90):
            base = dict(sine, phase=ph)
            pl = win(burst_of(exe, base, lone, 1.0), 0.2)
            for mode in ("mono", "dyad"):
                a = win(burst_of(exe_, dict(base, midiMode=mode), lone, 1.0), 0.2)
                out.append(round(float(np.sum(a * pl) / np.sqrt(np.sum(a ** 2) * np.sum(pl ** 2))), 3))
        return out
    lp = like_poly(exe)
    check("mono and dyad strike Poly's burst, at Phase 0, 45 and 90: correlation %s" % lp, min(lp) > 0.7)
    lq = like_poly(broken(kit, "mallet-quarter", [("generator.h",
        "plane_.setNoteStrike(Rack::A, phaseL_, amp); planeH_.setNoteStrike(Rack::A, phaseL_, amp);",
        "plane_.setNoteStrike(Rack::A, phaseL_ + kPi / 2, amp); planeH_.setNoteStrike(Rack::A, phaseL_ + kPi / 2, amp);")]))
    null("a quarter turn on, as first built, is not: %s" % lq, min(lq) <= 0.7)
    # Schroeder's phases keep the burst's crest low: its first 20 ms, peak over RMS, on a sine and the felt
    # piano at Ring 25, 55 and 85 (Colour 0, 50, 100) and two notes. One case at a time the two phasings come
    # within a decibel of each other, so the mean is what is held.
    def crest(exe_):
        out = []
        for setup in (sine, felt):
            for r, c in ((25, 0), (55, 50), (85, 100)):
                for note in (45, 69):
                    ev = [(0.2, [0x90, note, 100]), (0.6, [0x80, note, 0])]
                    b = win(burst_of(exe_, setup, ev, 1.0, r, c), 0.2, 0.02)
                    out.append(20 * np.log10(np.abs(b).max() / np.sqrt(np.mean(b ** 2))))
        return float(np.mean(out))
    cs = crest(exe)
    check("Schroeder's phases keep the burst's crest low: %.1f dB on the mean of twelve" % cs, cs < 10.5)
    ca = crest(broken(kit, "mallet-aligned", [("orbit.h", "const double ph = kPi * k * (k - 1) / kOrbitModes + k * m.shift,",
                                                "const double ph = 0 * kPi * k * (k - 1) / kOrbitModes + k * m.shift,")]))
    null("the harmonics in phase peak higher: %.1f dB" % ca, ca >= 10.5)
    # A chord struck in one sample: each voice after the first a golden angle on, so its bursts are not the
    # sum of each note's struck alone (the burst is linear: unshifted, they are that sum to the rounding).
    # What it buys is printed with the limiter above: at velocity 100 it moves 1.92 dB at Ring 55 Colour 50,
    # where it moved 2.33 with every burst in step.
    chord = [(0.2, [0x90, n, 70]) for n in (57, 61, 64)] + [(0.6, [0x80, n, 0]) for n in (57, 61, 64)]
    def apart(exe_):
        c = win(burst_of(exe_, sine, chord, 1.0), 0.2, 0.05)
        one = sum(win(burst_of(exe_, sine, [(0.2, [0x90, n, 70]), (0.6, [0x80, n, 0])], 1.0), 0.2, 0.05) for n in (57, 61, 64))
        return db(c - one, c)
    ap = apart(exe)
    check("notes struck in one sample start their bursts apart: the chord's is %.0f dB from the sum of its notes' alone" % ap, ap > -20)
    ai = apart(broken(kit, "mallet-inline", [("orbit.h", "inline constexpr double kOrbitMalletTurn = 2.399963229728653;",
                                             "inline constexpr double kOrbitMalletTurn = 0;")]))
    null("unshifted they are that sum: %.0f dB" % ai, ai <= -20)

    # --- the governor: nothing new to count ---
    def units(setup):
        lines = [["make", RATE, code(dict(sine, **setup), version)], ["to", 0.05]] + [["midi", 0x90, n, 100] for n in (57, 61, 64)]
        lines += [["to", 0.07], ["read", "budget"], ["to", 0.5]] + [["midi", 0x80, n, 0] for n in (57, 61, 64)] + [["to", 1.2], ["read", "budget"]]
        return [float(r["budget"][0]) for r in kit.render(lines)]
    with_mallet, without_mallet, off = units(orbit(100, 50, 100)), units(orbit(100, 50)), units({})
    check("the governor counts nothing new for the Mallet, struck and let go: %s against %s" % (with_mallet, without_mallet),
          with_mallet == without_mallet)
    null("Orbit off it counts otherwise: %s" % off, off != without_mallet)
    pool.shutdown()
