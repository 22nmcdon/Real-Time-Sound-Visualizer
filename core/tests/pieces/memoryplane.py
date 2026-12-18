"""The Picture's Memory pushes nothing on the Plane (2 Dec, the owner's).

Until then the picture stage pushed the Plane's old Twist from Memory, at 0.3,
on every sound with a Picture amount (matrix.h's kStageBundles), so the twist
stage - oversampled, 31 samples late - ran on every Breathing preset, and a
host was told so. The owner took the push out; Memory keeps the right
channel's phase and the phaser. What would go wrong, and what is checked:

- the row put back, or another onto any of the Plane's controls: no row of
  kStageBundles names a Plane destination ("fx.@pl."), read off the header;
  the null is the old row, which the same reading flags;
- the push come back by another road: the Picture still runs one
  oversampled stage, the voice's shaper, for Glow's push on the fold, so a
  Breathing preset is 31 samples late; each must be exactly as late as
  itself at a Picture of nought with a routing on the fold alone (the
  shaper, and nothing of the Plane's), and the base at a Picture of 100 as
  late as the base with that routing. The null is the base at 100 with a
  routing on the twist's slot as well, which the same reading measures 31
  samples later, so the reading can see the Plane's stage: that was every
  Breathing preset until 2 Dec, 62 samples.
"""
import base64, json, os, re

from pieces.kit import bank_today

RATE = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
MATRIX = os.path.join(os.environ.get("PIECES_INCLUDE") or os.path.join(HERE, "..", "..", "include"), "scope", "matrix.h")


def code(setup):
    return base64.b64encode(json.dumps(dict({"v": 16}, **setup), separators=(",", ":")).encode()).decode().rstrip("=")


def bundles(text):
    body = re.search(r"kStageBundles\[\] = \{(.*?)\n\};", text, re.S).group(1)
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
    # A row may say whether its depth is rooted (18 Dec); only the three names matter here.
    return re.findall(r'\{ "([^"]+)", "([^"]+)", ([\d.]+)(?:, (?:true|false))? \}', body)


def on_plane(rows):
    return [r for r in rows if r[1].startswith("fx.@pl.")]


def run(kit):
    check, null = kit.check, kit.null
    text = open(MATRIX, encoding="utf-8").read()
    rows = bundles(text)
    check("the stage's bundles are read: Memory's two pushes, on the phase and the phaser, are there",
          ("stage.memory", "gen.phase", "0.3") in rows and ("stage.memory", "fx.@ph.mix", "0.3") in rows, str(rows))
    check("no bundle pushes anything on the Plane", not on_plane(rows), str(on_plane(rows)))
    old = rows + [("stage.memory", "fx.@pl.twist", "0.3")]
    null("the old row, Memory on the Plane's twist, is flagged", on_plane(old) == [("stage.memory", "fx.@pl.twist", "0.3")])

    def late(setup):
        lines = [["make", RATE, code(setup)], ["to", 0.05], ["midi", 0x90, 57, 100], ["midi", 0x90, 64, 100],
                 ["to", 0.4], ["read", "stagedelay"]]
        return int(kit.render(lines)[-1]["stagedelay"][0])

    def routed(setup, routing):
        return dict(setup, mod=";".join(r for r in (setup.get("mod") or "", routing) if r))

    FOLD, TWIST = "lfo1>gen.fold@0.300", "lfo1>gen.twist@0.300"
    lib, base = bank_today()
    breathing = [e for sec in lib if sec[0] == "Breathing" for e in sec[1]]
    check("the bank has Breathing presets to measure", len(breathing) >= 4, str(len(breathing)))
    found = {}
    for name, setup, *_ in breathing:
        shaper = late(routed(dict(setup, pictureAmount=0, bPictureAmount=0), FOLD))
        found[name] = (setup.get("pictureAmount"), late(setup), shaper)
    check("every Breathing preset is as late as itself with the fold routed and no Picture: the Picture runs no stage of the Plane's",
          all(w == sh for _, w, sh in found.values()) and all(a > 0 for a, _, _ in found.values()),
          "; ".join("%s at %s: %d against %d" % (n, a, w, sh) for n, (a, w, sh) in found.items()))
    b100, bfold = late(dict(base, pictureAmount=100)), late(routed(dict(base, pictureAmount=0), FOLD))
    check("the base at a Picture of 100 is as late as the base with its fold routed, the voice's shaper alone: %d and %d samples"
          % (b100, bfold), b100 == bfold == 31)
    twisted = late(routed(dict(base, pictureAmount=100), TWIST))
    null("a routing on the twist's slot as well runs the Plane's stage, and the reading sees it: %d samples" % twisted,
         twisted == b100 + 31)
