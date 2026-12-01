"""The free rack's R1 proof: the same sound before and after, to the bit.

Every setup this gathers is played by two builds of the instrument -
render_cpp from the core at 8c1e942 (the last before the rack became a list
of instances) and render_cpp from this tree - with the same notes, and what
each heard and drew (the heard pair and the picture's ring lanes, float32 as
the instrument made them) is hashed. R1 is meant to change no sound, so
every hash must agree: the setups are today's codes, version 16, which the
new core migrates (setup.h's version-17 pass) and the old one reads as they
are, so this proves the pass and the rack together.

    python3 core/tests/proof/rack_proof.py BEFORE_RENDER_CPP [--jobs N] [--only NAME]

The setups: the 268 of the old library kept as a corpus
(core/tests/scenarios/library-p8f.json), the bank and the base as the page
ships them, the owner's codes (core/tests/scenarios/owner-plane-code.txt and
core/tests/proof/owner-code.txt, the Plane and Space study's), every setup the
core's tests restore (core/build/parity/restore_*.txt, written by a run of
core_tests.py), and a set made here to reach what the bank does not: each of
the six old orders of the phaser, chorus and delay on an asymmetric figure,
each module alone and with the upper hand's own, and routings on every one of
the eleven destinations that became an instance's. Each is played twice: as a
Dyad and as a two-handed Poly chord, so the layers' own racks run.

Run it alone on the machine (CLAUDE.md): it times nothing, but it is a long
run of the core beside which another suite's timings would not be its own.
"""
import base64, glob, hashlib, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
TESTS = os.path.join(ROOT, "core", "tests")


def code_of(setup):
    """A v16 code for a setup in today's names, as the page made them."""
    s = dict(setup)
    s.setdefault("v", 16)
    return base64.b64encode(json.dumps(s, separators=(",", ":")).encode("latin-1")).decode().rstrip("=")


def gather():
    out = []
    lib = json.load(open(os.path.join(TESTS, "scenarios", "library-p8f.json"), encoding="utf-8"))
    for section in lib:
        for p in section[1]:
            out.append(("library/" + p[0], code_of(p[1])))
    bank = json.loads(subprocess.run([sys.executable, os.path.join(TESTS, "tools", "page_tables.py"), "--library"],
                                     check=True, capture_output=True, text=True).stdout)
    for section in bank:
        for p in section[1]:
            out.append(("bank/" + p[0], code_of(p[1])))
    base = json.loads(subprocess.run([sys.executable, os.path.join(TESTS, "tools", "page_tables.py"), "--base"],
                                     check=True, capture_output=True, text=True).stdout)
    out.append(("base", code_of(base)))
    for path in (os.path.join(TESTS, "scenarios", "owner-plane-code.txt"), os.path.join(HERE, "owner-code.txt")):
        out.append(("owner/" + os.path.basename(path), open(path).read().strip()))
    for path in sorted(glob.glob(os.path.join(ROOT, "core", "build", "parity", "restore_*.txt"))):
        for i, line in enumerate(open(path, encoding="utf-8")):
            line = line.strip()
            try: s = json.loads(line)
            except ValueError: continue
            if isinstance(s, dict) and s:
                try: out.append(("restore/%s:%d" % (os.path.basename(path), i), code_of(s)))
                except UnicodeEncodeError: pass
    # Made here: the orders, each module alone and the upper hand's own, and the eleven destinations.
    rich = {"shape": "ramp", "freq": 196, "display": "xy", "phase": 37, "interval": 7,
            "phaserMix": 60, "chorusMix": 50, "chorusTime": 90, "delayMix": 45, "delayMs": 180, "delayFeedback": 55,
            "reverbMix": 30, "eqOn": True, "eqLow": 40, "eqMid": -60, "spaceWidth": 130, "spaceTurn": 20,
            "planeType": "custom", "planeTwist": 30, "planeMirror": 1}
    for order in ("pcd", "pdc", "cpd", "cdp", "dpc", "dcp"):
        out.append(("made/order " + order, code_of(dict(rich, fxOrder=order))))
        out.append(("made/order shift drift phosphor " + order, code_of(dict(rich, fxOrder=order, delayShift=40, delayFade="phosphor", chorusMode="drift"))))
    mods = {"planeTwist": 50, "spaceWidth": 140, "eqOn": True, "phaserMix": 70, "chorusMix": 70, "delayMix": 60, "reverbMix": 50,
            "spinMix": 60, "orbitRing": 70}
    for k, v in mods.items():
        base = {"shape": "ramp", "freq": 220, "display": "xy", "phase": 30}
        if k == "eqOn": base.update(eqHigh=-90, eqLow=50)
        if k == "planeTwist": base.update(planeType="custom")
        if k == "orbitRing": base.update(planeType="orbit")
        out.append(("made/alone " + k, code_of(dict(base, **{k: v}))))
        twin = "b" + k[0].upper() + k[1:] if not k.startswith("plane") else "b" + k[5:]
        if k in ("spinMix", "orbitRing"): twin = "b" + k[0].upper() + k[1:]
        hands = dict(base, **{k: v}, layers="layer", midiMode="poly", bPlane=True, **{twin: v / 2 if isinstance(v, (int, float)) and not isinstance(v, bool) else v})
        out.append(("made/own " + k, code_of(hands)))
    dests = ["gen.radius", "gen.twist", "gen.turn", "gen.spaceTurn", "gen.phaser", "gen.echo", "gen.echoTime",
             "gen.delayTone", "gen.reverb", "gen.reverbSize", "gen.reverbTone"]
    for d in dests:
        s = dict(rich, mod="lfo1>%s@0.400;lfo2>%s@-0.200" % (d, d), l0r=300, layers="layer", midiMode="poly", bPlane=True,
                 bTurn=10, modB="lfo1>%s@0.700" % d, pictureAmount=80)
        out.append(("made/routing " + d, code_of(s)))
    morph = dict(rich, morphA="=delayMix:10,reverbMix:5,planeTwist:-20", morphB="=delayMix:80,phaserMix:5,spaceWidth:40", morphPos=37)
    out.append(("made/morph", code_of(morph)))
    return out


def script(code, dir, poly):
    h, l = os.path.join(dir, "h.f32"), os.path.join(dir, "l.f32")
    lines = [["make", 48000, code] + ([{"midiMode": "poly", "layers": "split", "splitAt": 60}] if poly else []),
             ["record", "heard", h], ["record", "lanes", l],
             ["midi", 144, 45, 100], ["midi", 144, 57, 90], ["midi", 144, 64, 80], ["midi", 144, 71, 70],
             ["to", 0.9], ["midi", 128, 45, 0], ["midi", 128, 57, 0], ["midi", 128, 64, 0], ["midi", 128, 71, 0],
             ["to", 1.8], ["record", "heard"], ["record", "lanes"]]
    return lines, h, l


def play(binary, code, poly):
    with tempfile.TemporaryDirectory() as d:
        lines, h, l = script(code, d, poly)
        path = os.path.join(d, "s.txt")
        with open(path, "w") as f:
            for x in lines: f.write(json.dumps(x) + "\n")
        r = subprocess.run([binary, path], capture_output=True, text=True)
        if r.returncode != 0: return "exit %d %s" % (r.returncode, r.stderr[-200:])
        hh = hashlib.sha1(open(h, "rb").read() + b"|" + open(l, "rb").read()).hexdigest()
        return "%s %d" % (hh, os.path.getsize(h))


def main():
    before = sys.argv[1]
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    after = os.path.join(ROOT, "core", "build", "render_proof_after")
    os.makedirs(os.path.dirname(after), exist_ok=True)
    # RACK_PROOF_INCLUDE: another copy of the core to build the after side from (the mutation run's).
    include = os.environ.get("RACK_PROOF_INCLUDE") or os.path.join(ROOT, "core", "include")
    if os.environ.get("RACK_PROOF_INCLUDE"): after += "-" + str(abs(hash(include)) % 100000)
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", include,
                    os.path.join(TESTS, "tools", "render_cpp.cpp"), "-o", after], check=True)
    setups = [s for s in gather() if not only or only in s[0]]
    work = [(n, c, poly) for n, c in setups for poly in (False, True)]
    def one(w):
        n, c, poly = w
        return n, poly, play(before, c, poly), play(after, c, poly)
    with ThreadPoolExecutor(jobs) as ex: results = list(ex.map(one, work))
    bad = [r for r in results if r[2] != r[3] or not r[2][0].isalnum() or r[2].startswith("exit")]
    for n, poly, a, b in bad: print("DIFFERS  %s%s\n   before %s\n   after  %s" % (n, " (poly split)" if poly else "", a, b))
    silent = sum(1 for r in results if r[2].endswith(" 0"))
    print("%d setups, %d renders each side: %d equal to the bit, %d differ (%d rendered nothing)"
          % (len(setups), len(results), len(results) - len(bad), len(bad), silent))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
