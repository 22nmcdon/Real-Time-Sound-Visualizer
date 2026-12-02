"""The loop study, round 1: index.html from results.json and the words below.

    python3 web/docs/listening/loop-study/page.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pagebits import STYLE, esc, table, n
import words as W

R = json.load(open(os.path.join(HERE, "results.json")))
CL = {c["id"]: c for c in R["clips"]}
SND, PHR, MEM = R["sounds"], R["phrases"], R["mem"]

EXTRA = """
  .clip .name { font-weight: 600; color: var(--charcoal); }
  .clip .set { color: var(--text-soft); font-size: 0.76rem; line-height: 1.35; margin-top: 2px; }
  .clip .lvl { color: var(--slate); font-size: 0.74rem; }
  .clip.ref { border-left: 4px solid var(--line); } .clip.wet { border-left: 4px solid var(--gold); }
  .clip.letter .name { font-size: 1.3rem; }
  .row { margin: 16px 0 4px; } .row .what { color: var(--text-soft); font-size: 0.86rem; }
  .clips { grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); }
  details.reveal { margin: 6px 0 12px; } details.reveal summary { cursor: pointer; color: var(--rust); font-weight: 600; }
  details.more summary { cursor: pointer; color: var(--slate); }
  .verdict-yes { color: var(--sage); font-weight: 600; } .verdict-mid { color: var(--gold); font-weight: 600; }
  .verdict-no { color: var(--rust); font-weight: 600; }
  .key { font-size: 0.8rem; color: var(--text-soft); }
  .plain { font-size: 1.02rem; }
"""

def card(cid, label=None, letter=False, note=None):
    c = CL[cid]
    ref = "colour" not in c
    lvl = ""
    if not letter and not ref:
        lvl = '<div class="lvl">%s dB of the power moved between bands from today\'s · %s dB in level before matching</div>' % (n(c["colour"]), n(c["vs_ref_loud"]))
    sett = '<div class="set">%s</div>' % esc(note) if note and not letter else ""
    return ('<div class="clip %s%s"><div class="name">%s</div>%s%s<audio controls preload="none" src="%s"></audio></div>'
            % ("letter " if letter else "", "ref" if (ref and not letter) else "wet", esc(label or c["label"]), sett, lvl, esc(c["audio"])))

def head(sound, phrase, extra=""):
    return '<div class="row"><b>%s</b> <span class="what">%s; %s%s.</span></div>' % (
        esc(SND[sound][0]), esc(SND[sound][1]), esc(PHR[phrase]), extra)

def clips(ids, notes=None):
    return '<div class="clips">%s</div>' % "".join(card(i, note=(notes or {}).get(i)) for i in ids)

# ---------------------------------------------------------------- blind
BLIND_WHAT = {"mem1": ("fifths", "held", "Question 1, what Memory pushes."), "mem2": ("tidal", "pedal", "Question 1 again."),
              "mem3": ("harmonic", "phrase", "Question 1 again."), "kin": ("fifths", "phrase", "Question 2, the phosphor's fade."),
              "str": ("crossed", "held", "Question 3, Scan String."), "touch": ("felt", "touch", "Question 4, the Touch family, Poly.")}
blind = []
for i, key in enumerate(("mem1", "mem2", "mem3", "kin", "str", "touch")):
    s, ph, q = BLIND_WHAT[key]
    ids = ["blind-%s-%s" % (key, L.lower()) for L, _ in R["letters"][key]]
    blind.append('<h3>Set %d <span class="soft">· %s</span></h3>' % (i + 1, q) + head(s, ph) + '<div class="clips">%s</div>' % "".join(
        card(cid, label=L, letter=True) for cid, (L, _) in zip(ids, R["letters"][key])))
reveal = "".join("<li>Set %d: %s</li>" % (i + 1, "; ".join("<b>%s</b> %s" % (L, esc(name)) for L, name in R["letters"][key]))
                 for i, key in enumerate(("mem1", "mem2", "mem3", "kin", "str", "touch")))

# ---------------------------------------------------------------- 1. Memory
M = R["memory"]
mem_rows = []
for s in ("fifths", "harmonic", "tidal", "crossed", "slowpad", "basspad", "felt60", "organ60"):
    m = M[s]
    mem_rows.append([esc(SND[s][0]), n(m["keep"]["memory_peak"], 2), str(m["keep"]["delay"]), str(m["nothing"]["delay"]),
                     n(m["nothing"]["aligned"]), n(m["nothing"]["colour_early"]), n(m["nothing"]["colour_late"]),
                     n(m["swing"]["aligned"]), n(m["swing"]["colour_late"])])
mem_table = table(["Sound", "Memory's peak", "Stage delay today", "without the twist", "Nothing: difference, latency out (dB)",
                   "Nothing: power moved, first 2.5 s (dB)", "Nothing: power moved, held chord's second half (dB)", "Swing: difference (dB)", "Swing: power moved, second half (dB)"],
                  mem_rows, numeric=set(range(1, 9)))
type_rows = []
for t in ("spin", "orbit", "crush"):
    m = M["fifths-" + t]
    type_rows.append([esc(SND["fifths-" + t][0]), n(m["keep"]["memory_peak"], 2), str(m["keep"]["delay"]), str(m["type"]["delay"]),
                      n(m["type"]["aligned"]), n(m["type"]["colour_late"]), n(m["nothing"]["aligned"]), n(m["nothing"]["colour_late"])])
type_table = table(["Sound", "Memory's peak", "Stage delay today", "with the type's amount", "Type's amount: difference (dB)",
                    "power moved, second half (dB)", "Nothing: difference (dB)", "power moved (dB)"], type_rows, numeric=set(range(1, 8)))
mem_clips = "".join(head(s, "held") + clips(["mem-%s-%s" % (s, c) for c in ("keep", "nothing", "swing")])
                    for s in ("fifths", "harmonic", "tidal", "crossed", "slowpad", "basspad"))
memtype_clips = "".join(head("fifths-" + t, "held") + clips(["memtype-%s-%s" % (t, c) for c in ("keep", "type")]) for t in ("spin", "orbit", "crush"))
memsettled_clips = "".join(head(s, "phrase") + clips(["mem-%s-%s" % (s, c) for c in ("keep", "nothing", "swing")]) for s in ("felt60", "organ60"))

# ---------------------------------------------------------------- ladders
LAD, XS = R["ladder"], R["ladder_x"]
def ladder_table(names):
    head_ = ["Step"] + sum([[esc(k) + " · difference (dB)", "power moved (dB)"] for k in names], [])
    rows = []
    for i, x in enumerate(XS[1:]):
        row = ["%d to %d" % (round(XS[i] * 100), round(x * 100))]
        for k in names:
            r = LAD[k]["rows"][i]
            row += [n(r["diff"]), n(r["colour"])]
        rows.append(row)
    floors = [k for k in names if "floor" in LAD[k]]
    if floors:
        row = ["the loop alone (a ten-thousandth at 50)"]
        for k in names:
            f = LAD[k].get("floor")
            row += [n(f["diff"]) if f else "", n(f["colour"]) if f else ""]
        rows.append(row)
    row = ["the whole travel, 100 against 0"]
    for k in names:
        f = LAD[k]["whole"]
        row += [n(f["diff"]), n(f["colour"])]
    rows.append(row)
    return table(head_, rows, numeric=set(range(1, len(head_))),
                 hot=lambda r, c, v: c > 0 and r < len(XS) - 1 and c % 2 == 1 and v not in ("", "-") and float(v) <= -90)
def ladder_clips(knob):
    return clips(["ladder-%s-%03d" % (knob, x) for x in (0, 20, 40, 60, 80, 100)])

# ---------------------------------------------------------------- the Touch family
T = R["touch"]
def verdict(r):
    if not r["finite"] or r["peak"] > 2: return ("no", "runs away")
    acts = max(r["soft"], r["hard"]) > -40
    if not acts: return ("no", "does almost nothing")
    reacts = abs(r["hard"] - r["soft"]) >= 6
    grit = (r["between_hard"] > 8 and r["between_hard_abs"] > -40) or (r["between_soft"] > 8 and r["between_soft_abs"] > -40)
    way = "more on hard playing" if r["hard"] > r["soft"] else "more on soft playing"
    if reacts and not grit: return ("yes", "works: " + way)
    if reacts and grit: return ("mid", "reacts (%s), with grit between notes" % way)
    if grit: return ("no", "grit between notes, and the same at any strength")
    return ("mid", "acts, but the same at any strength")
touch_rows = []
for fx in ("beam", "gravity"):
    for m in ("mono", "dyad", "chord", "each"):
        cells = [esc(R["fx"][fx][0]), esc(R["modes"][m])]
        for s in ("sine", "felt"):
            r = next(r for r in T if r["sound"] == s and r["mode"] == m and r["fx"] == fx)
            v, words = verdict(r)
            cells += [n(r["soft"]), n(r["hard"]), "%s / %s" % (n(r["between_soft"]), n(r["between_hard"])),
                      '<span class="verdict-%s">%s</span>' % (v, esc(words))]
        touch_rows.append(cells)
touch_table = table(["", "Mode", "Sine: on the soft chord (dB)", "on the hard chord (dB)", "between the notes, soft / hard (dB)", "Sine: by the numbers",
                     "Felt piano: soft (dB)", "hard (dB)", "between, soft / hard (dB)", "Felt piano: by the numbers"], touch_rows, numeric={2, 3, 4, 6, 7, 8})
def touch_clips(s):
    out = []
    for m in ("mono", "dyad", "chord", "each"):
        ids = (["touch-%s-%s-dry" % (s, m)] if m != "each" else []) + ["touch-%s-%s-%s" % (s, m, fx) for fx in ("beam", "gravity")]
        out.append('<div class="row"><b>%s</b> <span class="what">%s</span></div>' % (esc(R["modes"][m]), "dry as at Chord" if m == "each" else "") + clips(ids))
    return head(s, "touch", ", Beam at %d, Gravity at %d" % (round(R["touch_at"]["beam"] * 100), round(R["touch_at"]["gravity"] * 100))) + "".join(out)

# ---------------------------------------------------------------- cost
CO = R["cost"]
def pct(a, b): return "%+.0f%%" % (100 * (a / b - 1))
cost_rows = [
    ["Memory: nothing", pct(CO["tidal"]["nothing"], CO["tidal"]["stock"]), "the twist stage's oversampler no longer runs; 31 samples (0.65 ms) less latency on every Breathing sound", "nothing to count"],
    ["Memory: Space's Swing", pct(CO["tidal"]["swing"], CO["tidal"]["stock"]), "as nothing, plus a rotation a sample (Space's own stage, which runs anyway on a sound with Space on)", "nothing to count"],
    ["Memory: the type's amount", "as nothing on the bank", "a type's settings made again each block while Memory moves (orbitFrom is a few dozen multiplies)", "nothing new"],
    ["Kinetics 100", pct(CO["tidal"]["kin"], CO["tidal"]["stock"]), "a divide a cell a frame: 4096 at 60 a second, under a thousandth of a core", "none"],
    ["Scan String 100", pct(CO["tidal"]["str"], CO["tidal"]["stock"]), "256 masses, 48 steps a frame, 60 frames a second a hand: about 1.5 million multiply-adds a second", "none; no latency (the table is late as the ring is slow, which is the point)"],
    ["Beam, Chord", pct(CO["sine"]["beam_chord"], CO["sine"]["stock"]), "four steps a sample on the sum, a square root each", "none at 4x as built; a real one needs a proper oversampler, 31 samples like the bend's"],
    ["Beam, Each note", pct(CO["sine"]["beam_each"], CO["sine"]["stock"]), "the same on each voice", "would count a voice, as Each note's bend does"],
    ["Gravity, Chord", pct(CO["sine"]["gravity_chord"], CO["sine"]["stock"]), "two springs four times a sample, a square root each", "as Beam"],
    ["Gravity, Each note", pct(CO["sine"]["gravity_each"], CO["sine"]["stock"]), "the same on each voice", "would count a voice"],
]
cost_table = table(["Candidate", "CPU against today's core (six-note chords, Tidal glass or the sine, 30 s)", "What it costs", "Governor and latency"], cost_rows)

rest = table(["What", "The same to the bit"], [[esc(r["what"]), n(r["identical"])] for r in R["at_rest"]])

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Loop study, round one</title>
<style>%(style)s%(extra)s</style></head>
<body><main>
<p class="tag soft">Listening study · 2 December · round 1 · nothing here is in the instrument</p>
<h1>The loop: the picture acting back on the sound</h1>
%(intro)s
<nav><a href="#blind">Blind round</a><a href="#memory">1 Memory</a><a href="#kinetics">2 Kinetics</a><a href="#string">3 Scan String</a>
<a href="#touch">4 Beam and Gravity</a><a href="#cost">Cost</a><a href="#recommend">Recommendation</a><a href="#round2">Round 2</a><a href="#method">How</a></nav>

<h2 id="blind">The blind round</h2>
%(blind_intro)s
%(blind)s
<details class="reveal"><summary>Reveal the letters</summary><ul>%(reveal)s</ul>%(reveal_note)s</details>

<h2 id="memory">1. What the Picture's Memory should push</h2>
%(mem_intro)s
<div class="box numbers-box"><span class="tag numbers">Numbers</span>%(mem_table)s%(mem_numbers)s</div>
<h3>Every Breathing preset under today's push, nothing, and the swing</h3>
%(mem_clips)s
<h3>The type's own amount, with each type switched on</h3>
%(memtype_intro)s
<div class="box numbers-box"><span class="tag numbers">Numbers</span>%(type_table)s</div>
%(memtype_clips)s
<h3>Two Settled presets with the Picture turned up</h3>
%(memsettled_intro)s
%(memsettled_clips)s
<div class="box judgement-box"><span class="tag judgement">Judgement</span>%(mem_judge)s</div>

<h2 id="kinetics">2. Phosphor kinetics: how the screen forgets</h2>
%(kin_intro)s
%(kin_clips)s
<h3>The ladder: Kinetics in twentieths, on a sine with Scan</h3>
%(kin_ladder_intro)s
%(kin_ladder_clips)s
<div class="box numbers-box"><span class="tag numbers">Numbers</span>%(kin_ladder)s</div>
<div class="box judgement-box"><span class="tag judgement">Judgement</span>%(kin_judge)s</div>

<h2 id="string">3. Scan String: the picture as a string Scan excites</h2>
%(str_intro)s
%(str_clips)s
<h3>The ladder</h3>
%(str_ladder_clips)s
<div class="box numbers-box"><span class="tag numbers">Numbers</span>%(str_ladder)s</div>
<div class="box judgement-box"><span class="tag judgement">Judgement</span>%(str_judge)s</div>

<h2 id="touch">4. Beam and Gravity, in every mode</h2>
%(touch_intro)s
<div class="box numbers-box"><span class="tag numbers">The mode table</span>%(touch_table)s%(touch_key)s</div>
%(touch_clips)s
<h3>The ladders</h3>
%(touch_ladder_intro)s
<div class="row"><b>Beam on a sine</b></div>%(beam_ladder_clips)s
<div class="row"><b>Gravity on a sine</b></div>%(gravity_ladder_clips)s
<div class="box numbers-box"><span class="tag numbers">Numbers</span>%(beam_ladder)s%(gravity_ladder)s</div>
<div class="box judgement-box"><span class="tag judgement">Judgement</span>%(touch_judge)s</div>

<h2 id="cost">What each would cost, and what it would move</h2>
%(cost_table)s
%(moves)s

<h2 id="recommend">Recommendation</h2>
<div class="box decide-box plain"><span class="tag decide">For the owner to decide</span>%(recommend)s</div>

<h2 id="round2">Round 2: what was left out, and what it would need</h2>
%(round2)s

<h2 id="method">How this was made</h2>
%(method)s
%(rest)s
</main></body></html>
"""

def main():
    v = dict(style=STYLE, extra=EXTRA, blind="".join(blind), reveal=reveal, mem_table=mem_table, type_table=type_table,
             mem_clips=mem_clips, memtype_clips=memtype_clips, memsettled_clips=memsettled_clips,
             kin_clips="".join(head(s, ph) + clips(["kin-%s-0" % s, "kin-%s-100" % s]) for s, ph in
                               (("harmonic", "held"), ("tidal", "pedal"), ("crossed", "held"), ("felt", "phrase"), ("sinescan", "pedal"))),
             kin_ladder_clips=ladder_clips("kin"), kin_ladder=ladder_table(["kin sine", "kin fifths", "kin tidal", "kin felt", "null: Kinetics stopping at 50"]),
             str_clips="".join(head(s, ph) + clips(["str-%s-%d" % (s, v) for v in (0, 40, 100)]) for s, ph in
                               (("fifths", "pedal"), ("tidal", "phrase"), ("harmonic", "held"), ("felt", "phrase"), ("sinescan", "pedal"))),
             str_ladder_clips=ladder_clips("str"), str_ladder=ladder_table(["str sine", "str fifths", "str felt"]),
             touch_table=touch_table, touch_clips=touch_clips("felt") + touch_clips("sine"),
             beam_ladder_clips=ladder_clips("beam"), gravity_ladder_clips=ladder_clips("gravity"),
             beam_ladder=ladder_table(["beam sine", "beam sine chord", "beam felt", "null: Beam stopping at 50"]),
             gravity_ladder=ladder_table(["gravity sine", "gravity sine chord", "gravity felt"]),
             cost_table=cost_table, rest=rest)
    v.update(W.words(R))
    open(os.path.join(HERE, "index.html"), "w").write(PAGE % v)
    print("index.html", os.path.getsize(os.path.join(HERE, "index.html")))

if __name__ == "__main__":
    main()
