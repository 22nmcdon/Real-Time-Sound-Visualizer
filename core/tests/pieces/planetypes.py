"""The Plane's types (1 Dec, the owner's, after the Plane prototypes,
web/docs/listening/plane-prototypes/ and its musical/ and settle/ rounds):
Spin, Crush and Custom over analytic.h's engine, one at a time. What would go
wrong, and what is checked for it, each with its null:

- An older sound no longer what it was. Every setup of the old library (268),
  the bank, the base and the owner's code, as codes from before the type, each
  rendered whole - a triad struck, a note let go, the rest let go - and the
  heard pair and the drawn lanes hashed, held to the hashes the core at
  testing dc54959 made of the same scripts (planetypes.json). The null: the
  same scripts with the type laid over as Spin, which must change the ones
  that bend. A change meant to move one of these sounds rewrites them with
  `PLANETYPES_RECORD=1 PIECES_INCLUDE=<that core's include> python3
  core/tests/pieces/run.py planetypes`.
- The version-16 pass naming the wrong type: the owner's code and an older
  bend Custom, the Snap alone Crush, the base Spin; and its null, the same
  Snap-alone setup stamped 16, which no pass reads, Spin.
- Crush not today's Snap: three Snap-alone setups (5 bits, with Soft, Each
  note in Poly) as old codes, held to the old core's hashes with the rest;
  their null, Spin laid over them, which differs.
- Spin's Clean adding a partial, or not shifting each one by its note's ratio:
  a triad of the base sound through Clean at half of each note, every partial
  of every note moved up by half that note's pitch, with what is off those
  places 45 dB under the whole (-50.3 measured, the window's skirts); its nulls, the dry chord (off the shifted
  places) and Raw (its images on them).
- Clean's mono sum not the dry's: the mono loss within 0.3 dB of the dry's;
  the null, Raw's, a decibel or more away.
- Raw's sub-octave: at Width 50, the power at half the note within 15 dB of
  the whole; at Width 100, 60 dB under it (the fundamental a pure circle);
  the null, Clean at Width 50, which has none.
- The governor: Spin on each of four notes is four of kSpinCost more than
  the chord without it, and on the pairs in hertz two passes of it (the drawn
  and the heard); the null, the same chord in Crush, which costs Spin nothing.
- The Plane amount: in each type the host's knob writes the type's main
  amount and reads back from it, and in Custom it is the old Twist on the old
  law (57.5 is a twist of 15); its null, the same knob in Spin, which leaves
  the Twist alone.
- Latency: Spin adds none to tell a host; the null, the Twist at 2x, 31.
- Spin switched on mid-chord clicking: the largest step around the switch no
  larger than the chord's own, with the null an instant switch (switchMs 0).
"""
import base64, hashlib, json, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

RATE = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
CORE = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(CORE)
A3, TRIAD = 57, [57, 61, 64]


def code(setup, v):
    return base64.b64encode(json.dumps(dict({"v": v}, **setup), separators=(",", ":")).encode()).decode().rstrip("=")


def bank():
    s = open(os.path.join(CORE, "include", "scope", "presets.h")).read()
    lib = json.loads("".join(re.findall(r'R"preset\((.*?)\)preset"', s, re.S)))
    base = json.loads(re.search(r'R"base\((.*?)\)base"', s, re.S).group(1))
    return [e for sec in lib for e in sec[1]], base


# The owner's code the prototypes were heard on (claude/plane-prototypes, owner-code.txt), kept here.
OWNER = open(os.path.join(CORE, "tests", "scenarios", "owner-plane-code.txt")).read().strip()
# The Snap alone, three ways, as codes from before the type: Crush has to be each of them to the bit.
SNAPS = {"snap 5": {"planeSnap": 5}, "snap 6 soft": {"planeSnap": 6, "planeSoft": 40},
         "snap 5 each": {"planeSnap": 5, "planeMode": "each", "midiMode": "poly"}}


def cases():
    lib = json.load(open(os.path.join(CORE, "tests", "scenarios", "library-p8f.json")))
    out = [("corpus:" + e[0], code(e[1], 6)) for sec in lib for e in sec[1]]
    presets, base = bank()
    out += [("bank:" + e[0], code(e[1], 15)) for e in presets]
    out += [("base", code(base, 15)), ("owner", OWNER)]
    out += [("snap:" + k, code(v, 15)) for k, v in SNAPS.items()]
    return out


def whole(c, patch=None):
    """A triad struck, its middle note let go, the rest let go: the heard pair and the lanes."""
    make = ["make", RATE, c] + ([patch] if patch else [])
    return ([make, ["record", "heard", "{h}"], ["record", "lanes", "{l}"], ["to", 0.1]]
            + [["midi", 0x90, n, 100] for n in TRIAD] + [["to", 1.0], ["midi", 0x80, 61, 0], ["to", 1.3]]
            + [["midi", 0x80, n, 0] for n in (57, 64)] + [["to", 1.6], ["record", "heard"], ["record", "lanes"]])


def hashes(exe, work, patch=None):
    os.makedirs(work, exist_ok=True)

    def one(case):
        name, c = case
        stem = os.path.join(work, hashlib.md5(name.encode()).hexdigest()[:12])
        lines = [[w.format(h=stem + ".h", l=stem + ".l") if isinstance(w, str) else w for w in line] for line in whole(c, patch)]
        with open(stem + ".s", "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
        subprocess.run([exe, stem + ".s"], check=True, capture_output=True)
        return name, hashlib.sha1(open(stem + ".h", "rb").read() + open(stem + ".l", "rb").read()).hexdigest()[:16]
    with ThreadPoolExecutor(max(1, min(8, os.cpu_count() or 1))) as ex:
        return dict(ex.map(one, cases()))


def held(kit, setup, notes, width=None, extra=(), v=16, t=2.0):
    where = os.path.join(os.path.dirname(kit.build("render_cpp")), "planetypes.f32")
    lines = [["make", RATE, code(setup, v)], ["record", "prelimit", where]]
    if width is not None: lines.append(["slider", "stereoWidth", str(width)])
    lines += [["to", 0.1]] + [["midi", 0x90, n, 100] for n in notes] + list(extra) + [["to", t], ["record", "prelimit"]]
    kit.render(lines, raw=True)
    return np.fromfile(where, dtype=np.float32).reshape(-1, 2).astype(float)


def power(x, t0=1.0):
    seg = x[int(t0 * RATE):int((t0 + 1) * RATE)]
    w = np.hanning(len(seg))
    return sum(np.abs(np.fft.rfft(seg[:, c] * w)) ** 2 for c in range(2)), seg


def near(p, hz, width=3):
    return p[max(0, int(round(hz - width))):int(round(hz + width)) + 1].sum()


def off_comb(p, places):
    on = np.zeros(len(p), bool)
    for hz in places:
        if 0 < hz < len(p) - 4: on[max(0, int(round(hz - 4))):int(round(hz + 4)) + 1] = True
    return 10 * np.log10(max(p[~on].sum() / p.sum(), 1e-12))


def run(kit):
    check, null = kit.check, kit.null
    exe = kit.build("render_cpp")
    work = os.path.join(os.path.dirname(exe), "planetypes")
    if os.environ.get("PLANETYPES_RECORD"):
        got = hashes(exe, work)
        json.dump(got, open(os.path.join(HERE, "planetypes.json"), "w"), indent=0, sort_keys=True)
        print("    wrote planetypes.json: %d renders from %s" % (len(got), os.environ.get("PIECES_INCLUDE", "core/include")))
        return

    # --- older sounds to the bit ---
    rec = json.load(open(os.path.join(HERE, "planetypes.json")))
    now = hashes(exe, work)
    differ = sorted(k for k in rec if now.get(k) != rec[k])
    check("every older sound plays to the bit: %d setups, the heard pair and the lanes as testing dc54959 made them" % len(rec),
          not differ and len(rec) >= 280, str(differ[:8]))
    spun = hashes(exe, work + "-spin", {"planeType": "spin"})
    moved = sorted(k for k in rec if spun.get(k) != rec[k])
    null("and with Spin laid over them those that bend change, so the hashes can see a type: %d" % len(moved),
         len(moved) >= 10 and "owner" in moved and all(("snap:" + k) in moved for k in SNAPS), str(moved[:14]))

    # --- the version-16 pass ---
    def types(c, patch=None):
        lines = [["make", RATE, c] + ([patch] if patch else []), ["to", 0.05], ["read", "planetype"]]
        return kit.render(lines)[-1]["planetype"]
    presets, base = bank()
    t = {k: types(c)[0] for k, c in [("owner", OWNER), ("base", code(base, 15)), ("snap", code(SNAPS["snap 5"], 15)),
                                     ("twist", code({"planeTwist": 20}, 15)), ("routed", code({"mod": "lfo.1>gen.twist@0.300"}, 15)),
                                     ("each", code({"planeMode": "each"}, 15))]}
    check("the version-16 pass: older bends Custom, the Snap alone Crush, nothing Spin", t == {
        "owner": "0", "base": "1", "snap": "3", "twist": "0", "routed": "0", "each": "0"}, str(t))
    stamped = types(code(SNAPS["snap 5"], 16))[0]
    null("and the same Snap stamped 16, which no pass reads, is Spin", stamped == "1", stamped)
    hands = types(code({"layers": "split", "midiMode": "poly", "bPlane": True, "bSnap": 6, "bTwist": 0, "planeTwist": 10}, 15))
    check("the upper hand's own named by its own fields: Custom below, Crush above", hands[:2] == ["0", "3"], str(hands))
    lent = types(code({"layers": "split", "midiMode": "poly", "bPlane": True, "bSnap": 6, "planeTwist": 10}, 15))
    null("and one with no Twist of its own reads the lower's, so it bends as Custom does", lent[:2] == ["0", "0"], str(lent))

    # --- Spin: Clean shifts every partial by its note's ratio and adds none ---
    BASE = dict(base, midiMode="poly", pictureAmount=0)
    hz = [220 * 2 ** ((n - A3) / 12) for n in TRIAD]
    shifted = [k * f + 0.5 * f for f in hz for k in range(1, 60)]
    plain = [k * f for f in hz for k in range(1, 60)]
    clean = held(kit, dict(BASE, spinMix=100), TRIAD)
    p_clean, seg_clean = power(clean)
    off = off_comb(p_clean, shifted)
    check("Clean at half of each note: every partial moved up by half its note, what is off those places %.1f dB" % off, off < -45)
    dry = held(kit, BASE, TRIAD)
    p_dry, seg_dry = power(dry)
    null("the dry chord is off them (%.1f dB): the reading sees where the partials are" % off_comb(p_dry, shifted),
         off_comb(p_dry, shifted) > -10 and off_comb(p_dry, plain) < -50)
    raw = held(kit, dict(BASE, spinMix=100, spinHand=0), TRIAD)
    p_raw, seg_raw = power(raw)
    null("and Raw's images are off them (%.1f dB)" % off_comb(p_raw, shifted), off_comb(p_raw, shifted) > -30)

    # --- a rate of nought adds no phasing at any Mix: the dry is the allpassed branch ---
    def levels(setup):
        p, _ = power(held(kit, dict(BASE, **setup), TRIAD))
        return np.array([10 * np.log10(near(p, k * f) + 1e-30) for f in hz for k in range(1, 6)])
    # Only the partials there are: the base sound's absent ones read the window's skirts, 50 to 100 dB down.
    dry_levels = levels({})
    there = dry_levels > dry_levels.max() - 40
    flat = levels({"spinMix": 50, "spinRatio": 0})
    moved0 = float(np.abs(flat - dry_levels)[there].max())
    check("at a rate of nought and a Mix of 50, every partial of the chord at the dry's level: %.3f dB the most apart" % moved0,
          moved0 < 0.05)
    beat = float(np.abs(levels({"spinMix": 50, "spinRatio": 1}) - dry_levels)[there].max())
    null("at a rate of one the same reading moves (%.1f dB): it sees a change of level" % beat, beat > 3)

    # --- Custom's bends stay Custom's ---
    def heard_hash(setup):
        x = held(kit, dict(BASE, **setup), TRIAD, t=1.0)
        return hashlib.sha1(x.tobytes()).hexdigest()
    # At the Picture's default, so the twist's slot runs the bend in Spin too: what an edit left must not ride on it.
    plain = heard_hash({"pictureAmount": 60})
    leak = heard_hash({"pictureAmount": 60, "planeLimit": 1, "planeRadius": 20, "planeMirror": 3, "planeTwist": 40})
    check("Spin, off, with an edit's Mirror, Radial and Twist left behind, is the plain sound to the bit, the Picture pushing the twist",
          leak == plain)
    null("the same in Custom is not", heard_hash({"pictureAmount": 60, "planeType": "custom", "planeLimit": 1, "planeRadius": 20}) != plain)

    # --- Clean's mono sum is the dry's ---
    def mono_loss(seg):
        return 10 * np.log10(np.mean((seg[:, 0] + seg[:, 1]) ** 2) / (2 * np.mean(seg[:, 0] ** 2 + seg[:, 1] ** 2)))
    ml = (mono_loss(seg_dry), mono_loss(seg_clean), mono_loss(seg_raw))
    check("Clean's mono loss is the dry's: %.2f and %.2f dB" % ml[:2], abs(ml[1] - ml[0]) < 0.3)
    null("and Raw's is a decibel or more away: %.2f dB" % ml[2], abs(ml[2] - ml[0]) >= 1)

    # --- Raw's sub-octave ---
    def sub(setup, width):
        p, _ = power(held(kit, dict(BASE, **setup), [A3], width=width))
        return 10 * np.log10(near(p, 110) / p.sum())
    s50, s100, c50 = sub({"spinMix": 100, "spinHand": 0}, 50), sub({"spinMix": 100, "spinHand": 0}, 100), sub({"spinMix": 100}, 50)
    check("Raw at half the note: the sub-octave at Width 50 (%.1f dB of the whole)" % s50, s50 > -15)
    check("and none at Width 100, where the fundamental is a circle (%.1f dB)" % s100, s100 < -60)
    null("Clean at Width 50 has none (%.1f dB), so the reading is Raw's" % c50, c50 < -60)

    # --- the governor ---
    def units(setup, notes=(57, 60, 64, 67)):
        lines = [["make", RATE, code(dict(BASE, **setup), 16)], ["to", 0.05]] + [["midi", 0x90, n, 100] for n in notes]
        lines += [["to", 0.3], ["read", "budget"]]
        return float(kit.render(lines)[-1]["budget"][0])
    u0, u1, uh, uc = units({}), units({"spinMix": 100}), units({"spinMix": 100, "spinIn": "hz", "spinHz": 2000}), \
        units({"planeType": "crush", "spinMix": 100})
    check("Spin on each of four notes costs four of kSpinCost (8): %.1f more" % (u1 - u0), abs(u1 - u0 - 32) < 1e-9)
    check("and in hertz, on the drawn and the heard pairs, two passes of it: %.1f more" % (uh - u0), abs(uh - u0 - 16) < 1e-9)
    null("the same chord in Crush, with no grid, costs Spin nothing: %.1f" % (uc - u0), abs(uc - u0) < 1e-9)

    # --- the Plane amount ---
    def amount(setup, value):
        lines = [["make", RATE, code(dict(BASE, **setup), 16)], ["to", 0.05], ["slider", "planeAmount", str(value)],
                 ["to", 0.06], ["read", "planetype"]]
        return kit.render(lines)[-1]["planetype"]
    sp, cu, cr = amount({}, 40), amount({"planeType": "custom"}, 57.5), amount({"planeType": "crush"}, 60)
    check("the Plane amount is Spin's Mix (40), Custom's old Twist (57.5 is 15) and Crush's grid (60 is 6 bits)",
          float(sp[2]) == 40 and float(cu[3]) == 15 and cr[4] == "6" and float(cr[5]) == 50, "%s %s %s" % (sp, cu, cr))
    null("and in Spin it leaves the Twist where it was", float(sp[3]) == 0, str(sp))

    # --- Orbit (batch 2): it rings only what turns its way, chooses the same harmonics at any Width, and goes strong ---
    SAW = dict(BASE, shape="ramp")
    def lifts(setup, width):
        """Each of A3's first six harmonics' level through Orbit, less the dry's, in dB, at a Width."""
        def lv(st):
            p, _ = power(held(kit, dict(SAW, **st), [A3], width=width))
            return np.array([10 * np.log10(near(p, 220 * k) + 1e-30) for k in range(1, 7)])
        return lv(setup) - lv({})
    one = {"planeType": "orbit", "orbitModes": "one", "orbitPitch": 300, "orbitDecay": 900, "orbitAmount": 100}
    ccw100, cw100 = lifts(dict(one, orbitHand=100), 100), lifts(dict(one, orbitHand=-100), 100)
    plain100 = lifts(dict(one, orbitHand=0), 100)
    check("at Width 100, A3's third harmonic turns counter-clockwise: Orbit hearing that way lifts it %.1f dB" % ccw100[2],
          ccw100[2] > 6, str(np.round(ccw100, 2)))
    check("and hearing clockwise, which nothing at three times the note does, leaves it: %.2f dB" % cw100[2],
          abs(cw100[2]) < 0.5, str(np.round(cw100, 2)))
    null("both ways at once, a plain resonator, lifts it too (%.1f dB)" % plain100[2], plain100[2] > 6)
    # Which harmonics it rings, by the bank hearing counter-clockwise: each of the six lifted past 3 dB or left within one.
    # The ring is the same at any Width, read at the full quarter turn; what it adds to differs with the Width (the heard
    # left is later or earlier against it), so the choice is read, not the decibels.
    obank = {"planeType": "orbit", "orbitModes": "bank", "orbitDecay": 900, "orbitAmount": 100}
    chose = lambda l: [bool(v > 3) for v in l]
    b100, b50, bcw = lifts(dict(obank, orbitHand=100), 100), lifts(dict(obank, orbitHand=100), 50), lifts(dict(obank, orbitHand=-100), 100)
    clear = lambda l: all(v > 3 or abs(v) < 1 for v in l)
    check("Orbit's bank chooses the same harmonics at Width 50 as at 100: %s" % chose(b100),
          chose(b50) == chose(b100) and any(chose(b100)) and not all(chose(b100)) and clear(b50) and clear(b100),
          "%s against %s" % (np.round(b50, 2), np.round(b100, 2)))
    null("and hearing the other way it chooses the others: %s" % chose(bcw), chose(bcw) != chose(b100), str(np.round(bcw, 2)))

    # On the saw's triad, which has harmonics turning both ways: the base is a sine, which at its full quarter turn
    # turns only clockwise, so an Orbit hearing counter-clockwise has nothing there to ring (-38.8 dB, rightly).
    def differs(setup, notes=TRIAD):
        dry = held(kit, SAW, notes, t=3.0)[int(1.0 * RATE):]
        wet = held(kit, dict(SAW, **setup), notes, t=3.0)[int(1.0 * RATE):]
        return 10 * np.log10(np.mean((wet - dry) ** 2) / np.mean(dry ** 2))
    strong = differs({"planeType": "orbit", "orbitModes": "bank", "orbitDecay": 4000, "orbitHand": 100, "orbitAmount": 150})
    gentle = differs({"planeType": "orbit", "orbitModes": "one", "orbitPitch": 300, "orbitDecay": 900, "orbitHand": 100,
                      "orbitAmount": 35})
    check("round 3's strong setting (the bank, 4 s, Amount 1.5) is plainly heard: it differs from the dry by %.1f dB" % strong,
          strong > 0)
    null("round 2's (Pitch 3, 900 ms, Amount 0.35, one pair) differs far less: %.1f dB" % gentle, gentle < strong - 6)

    ub, uo = units({"planeType": "orbit", "orbitAmount": 100}), units({"planeType": "orbit", "orbitModes": "one", "orbitAmount": 100})
    check("Orbit's bank on each of four notes costs four of kOrbitBankCost (40), and one pair four of kOrbitCost (9): %.1f and %.1f"
          % (ub - u0, uo - u0), abs(ub - u0 - 160) < 1e-9 and abs(uo - u0 - 36) < 1e-9)
    # The governor's step down of the bank: read from the budget's word, which the face says.
    def thin_word(setup):
        heavy = dict(BASE, shape="drawbars", oscUnison=7, **setup)
        lines = [["make", RATE, code(heavy, 16)], ["to", 0.05]] + [["midi", 0x90, n, 100] for n in (48, 52, 55, 59, 62, 65)]
        lines += [["to", 0.4], ["read", "orbitthin"]]
        return kit.render(lines)[-1]["orbitthin"]
    tb, to = thin_word({"planeType": "orbit", "orbitAmount": 100}), thin_word({"planeType": "orbit", "orbitModes": "one", "orbitAmount": 100})
    check("a heavy chord of six with Orbit's bank: the governor rings four of its eight before a copy goes", tb[0] == "1", str(tb))
    null("with one pair there is nothing to step down", to[0] == "0", str(to))

    oa = amount({"planeType": "orbit"}, 50)
    check("the Plane amount in Orbit is its Amount over 0 to 3: 50 is 1.5", float(oa[5]) == 50, str(oa))

    # --- latency ---
    def late(setup):
        lines = [["make", RATE, code(dict(BASE, **setup), 16)], ["to", 0.05], ["midi", 0x90, A3, 100], ["to", 0.2],
                 ["read", "stagedelay"]]
        return int(kit.render(lines)[-1]["stagedelay"][0])
    ls, lt = late({"spinMix": 100}), late({"planeType": "custom", "planeTwist": 20})
    lo = late({"planeType": "orbit", "orbitAmount": 150})
    check("Spin and Orbit put nothing late to tell a host: %d and %d samples" % (ls, lo), ls == 0 and lo == 0)
    null("the Twist at 2x does: %d" % lt, lt == 31)

    # --- Spin switched in mid-chord ---
    def step(switch_ms, more=None):
        extra = [["control", "switchMs", str(switch_ms)], ["to", 1.0], ["slider", "spinMix", "100"]]
        x = held(kit, dict(BASE, spinHand=0, **(more or {})), TRIAD, extra=extra, t=1.5)
        d = np.abs(np.diff(x, axis=0)).max(axis=1)
        around = d[int(1.0 * RATE) - 64:int(1.0 * RATE) + 4800].max()
        steady = max(d[int(0.6 * RATE):int(0.95 * RATE)].max(), d[int(1.2 * RATE):int(1.45 * RATE)].max())
        return around, steady
    a, s = step(30)
    ah, sh = step(30, {"spinIn": "hz", "spinHz": 4000})
    check("and on the pair, in hertz, no step larger than the chord's own: %.4f against %.4f" % (ah, sh), ah <= 1.05 * sh)
    check("Spin switched on mid-chord makes no step larger than the chord's own: %.4f against %.4f" % (a, s), a <= 1.05 * s)
    a0, s0 = step(0)
    null("switched at once it does: %.4f against %.4f" % (a0, s0), a0 > 1.05 * s0)
