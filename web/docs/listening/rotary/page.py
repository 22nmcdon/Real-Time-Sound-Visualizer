"""The rotary speaker's listening page: index.html from clips.json and results.json.

    python3 web/docs/listening/rotary/page.py

Self-contained: no script and nothing fetched; the clips are beside it in audio/.
"""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CL = json.load(open(os.path.join(HERE, "clips.json")))
R = json.load(open(os.path.join(HERE, "results.json")))
BY = {c["id"]: c for c in CL["clips"]}

STYLE = """
  :root { --cream: #faf6f0; --paper: #fffcf7; --charcoal: #241f1d; --text: #3a332f; --text-soft: #6b615a;
          --line: #e4d9cc; --gold: #b08d57; --sage: #6f7f63; --rust: #a4553f; --slate: #4f6274; --grid: #ece3d7; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
          --cream: #1d1a18; --paper: #262220; --charcoal: #f3ece4; --text: #ddd4ca; --text-soft: #a99e93;
          --line: #3d3631; --grid: #332d29; --slate: #8fa6bd; --rust: #e08a70; --sage: #9fb38f; } }
  :root[data-theme="dark"] { --cream: #1d1a18; --paper: #262220; --charcoal: #f3ece4; --text: #ddd4ca; --text-soft: #a99e93;
          --line: #3d3631; --grid: #332d29; --slate: #8fa6bd; --rust: #e08a70; --sage: #9fb38f; }
  * { box-sizing: border-box; }
  body { background: var(--cream); color: var(--text); font: 16px/1.55 system-ui, sans-serif; margin: 0; padding: 24px 16px 64px; }
  main { max-width: 1060px; margin: 0 auto; }
  h1 { color: var(--charcoal); font-size: 1.7rem; margin: 0 0 4px; }
  h2 { color: var(--charcoal); font-size: 1.2rem; margin: 36px 0 8px; border-top: 1px solid var(--line); padding-top: 20px; }
  h3 { color: var(--charcoal); font-size: 1rem; margin: 18px 0 6px; }
  p { margin: 8px 0; max-width: 78ch; }
  .soft { color: var(--text-soft); }
  .box { background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; margin: 12px 0; }
  .box.listen { border-left: 4px solid var(--gold); } .box.numbers { border-left: 4px solid var(--slate); }
  .box.ask { border-left: 4px solid var(--sage); }
  .box ul, .box ol { margin: 6px 0; padding-left: 20px; } .box li { margin: 5px 0; }
  table { border-collapse: collapse; width: 100%; background: var(--paper); font-size: 0.86rem; }
  th, td { padding: 5px 8px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
  th { color: var(--charcoal); font-weight: 600; }
  td.n { font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
  td.ok { color: var(--sage); font-weight: 600; } td.bad { color: var(--rust); font-weight: 600; }
  .scroll { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; margin: 10px 0; }
  .clips { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 8px; margin: 8px 0; }
  .clip { background: var(--paper); border: 1px solid var(--line); border-left: 4px solid var(--gold); border-radius: 8px; padding: 6px 8px; font-size: 0.82rem; }
  .clip.dry { border-left-color: var(--line); } .clip.blind { border-left-color: var(--slate); }
  .clip .name { font-weight: 600; color: var(--charcoal); }
  .clip .lvl { color: var(--text-soft); font-size: 0.74rem; }
  .clip audio { width: 100%; height: 30px; margin-top: 3px; }
  details summary { cursor: pointer; color: var(--slate); }
  nav { font-size: 0.9rem; margin: 10px 0 0; } nav a { color: var(--slate); margin-right: 12px; }
  code { font-size: 0.86em; }
"""


def esc(s):
    return html.escape(str(s))


def card(cid, label=None):
    c = BY[cid]
    lvl = "%+.1f dB to match" % c["gain_db"]
    if c["mono"] is not None:
        lvl += "; mono fold %.1f dB" % c["mono"]
    lvl += "; clicks %d" % (c["clicks"] + c["lowClicks"])
    kind = "dry" if c["settings"] is None else ""
    return ('<div class="clip %s"><div class="name">%s</div><div class="lvl">%s</div>'
            '<audio controls preload="none" src="%s"></audio></div>' % (kind, esc(label or c["title"]), esc(lvl), esc(c["audio"])))


def row(ids):
    return '<div class="clips">%s</div>' % "".join(card(i) for i in ids)


def table(head, rows, numeric=()):
    out = ["<div class='scroll'><table><tr>%s</tr>" % "".join("<th>%s</th>" % esc(h) for h in head)]
    for r in rows:
        cells = []
        for i, v in enumerate(r):
            cls = ' class="n"' if i in numeric else ""
            if isinstance(v, tuple):
                cls, v = ' class="%s"' % v[0], v[1]
            cells.append("<td%s>%s</td>" % (cls, esc(v)))
        out.append("<tr>%s</tr>" % "".join(cells))
    return "".join(out) + "</table></div>"


src = CL["sources"]
checks = [[c["name"], ("ok" if c["ok"] else "bad", "held" if c["ok"] else "FAILED"), c["detail"]] for c in R["checks"]]
nulls = [[n["name"], ("ok" if n["red"] else "bad", "red, as it should be" if n["red"] else "NOT RED"), n["detail"]] for n in R["nulls"]]
mono = [[k, "%.2f" % v["tenSeconds"], "%.2f" % v["windowed95"]] for k, v in R["mono"].items()]
cost = [[k, "%.2f%%" % (100 * v["least"]), "%.2f%%" % (100 * v["median"])] for k, v in R["cost"].items()]
hon = R["honesty"]
names = sorted(set(k.rsplit(", ", 1)[0] for k in hon), key=lambda k: list(hon).index(k + ", dry"))
honrows = []
for nm in names:
    r = [nm]
    for w in ("dry", "braked", "chorale", "tremolo"):
        v = hon["%s, %s" % (nm, w)]
        r.append("%.3f%s" % (v["late"], " S" if v["settled"] else " B" if v["breathing"] else ""))
    honrows.append(r)
blind_cards = "".join('<div class="clip blind"><div class="name">%s</div><div class="lvl">%+.1f dB to match</div>'
                      '<audio controls preload="none" src="%s"></audio></div>' % (b["letter"], b["gain_db"], esc(b["audio"])) for b in CL["blind"])
NAMES = {"whole": "the whole speaker (coincident)", "noRefl": "the whole speaker less its reflections",
         "noDrum": "the whole speaker less the drum (the bass passes still)", "spaced": "the whole speaker, spaced microphones"}
key = "".join("<li><b>%s</b> is %s</li>" % (b["letter"], esc(NAMES[b["is"]])) for b in CL["blind"])

page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rotary Speaker Study</title><style>%(style)s</style></head><body><main>
<h1>A rotary speaker, before it is built</h1>
<p class="soft">8 December. The listening half of <code>web/docs/rotary-speaker.md</code>: a prototype of the rack module it
proposes (<code>rotary.h</code>, beside this page), heard on the instrument's own sounds. Every source was rendered by the
core as it is, recorded before the limiter where a rack module would hear it, and then put through the prototype. Nothing
here comes from a recording: the rotor speeds, ramps and crossover are published figures, and the rest are model choices the
design names. Every clip is matched to %(target).0f LUFS; the line under each says how far it was moved to get there, how much
its mono fold loses in its worst third of an octave, and how many clicks the core's rule counts in it.</p>
<nav><a href="#speeds">Speeds</a><a href="#ladder">The ladder</a><a href="#mics">Microphones</a><a href="#others">Other sounds</a>
<a href="#amp">The amp</a><a href="#blind">Blind</a><a href="#measures">Measures</a><a href="#questions">Questions</a></nav>

<div class="box listen"><b>What to listen for.</b><ul>
<li>The two rotors arriving at different times: the horn's shimmer is at its new speed in about a second and a half, the
drum's throb under it takes five or six. Between them the beating keeps changing, which is what players switch for.</li>
<li>The pitch wobble in the top (the horn's Doppler, about a quarter of a semitone each way at tremolo) and, a quarter turn
later, the top getting louder and brighter as the horn points at you.</li>
<li>The low-mid throb (200 to 800 Hz) with almost no pitch wobble, and the bass under 200 Hz not moving at all.</li>
</ul></div>

<h2 id="speeds">1. Speeds</h2>
<p>%(chord)s. Chorale is the horn at 0.80 turns a second and the drum at 0.67; tremolo 6.70 and 5.70 (a measured Leslie 147's).
The brake stops both rotors where they are, as a few cabinets' DC brakes do; let off, they spin back up to chorale.
The last is Speed turned by hand, as a routing would turn it: the rotors follow with their own inertia.</p>
%(speeds)s

<h2 id="ladder">2. The ladder, and the whole less each part</h2>
<p>%(line)s, at tremolo. Each rung adds one part of the model; the second row takes one part at a time out of the whole.</p>
%(ladder)s
%(minus)s

<h2 id="mics">3. Microphones, and the mono fold</h2>
<p>The chord, chorale to tremolo and back. <b>Coincident</b> (the default): two microphones 45 degrees either side of the front, both
read at the front microphone's distances, so both channels carry one Doppler and their sum has no moving comb. <b>Spaced</b>: each
microphone at its own distances, as a real pair is. <b>One input</b>: the instrument's pair summed into one cabinet, as a Leslie
has one input; the prototype instead gives each channel a cabinet of its own on one pair of rotors, because the instrument's pair
draws a figure and summing it cancels part of it (the dry chord loses %(drymono).1f dB in its worst third of an octave summed).
Each is played as it is and then folded to mono.</p>
%(mics)s
<p class="soft">The mono folds under the clips are mostly the sounds' own: the dry chord's is %(drymono).1f dB. The speaker's own is read on
pink noise in the measures below: coincident, at most %(co).2f dB; spaced, up to %(sp).2f dB.</p>

<h2 id="others">4. Not an organ</h2>
<p>The speaker is proposed as a rack module for any sound. %(pad)s; %(piano)s.</p>
%(others)s

<h2 id="amp">5. The amp</h2>
<p>A Leslie's amplifier, driven, is much of the organ's growl, and it sits before the crossover, so a chord's intermodulation and
a low note's harmonics go up into the horn and are spun there. The design leaves it out of the module (the design says why) and
the prototype keeps it for this comparison. Its top is held where the core's click rule still holds on the bank's loudest chord.</p>
%(amp)s

<h2 id="blind">6. Blind</h2>
<p>The chord, chorale to tremolo and back, five ways under letters, matched in loudness. One of them is there twice. Which sounds
most like a rotary speaker to you, and which would you play? Which two are the same?</p>
<div class="clips">%(blind)s</div>
<details><summary>The key</summary><ul>%(key)s</ul></details>

<h2 id="measures">7. The measures</h2>
<p>The research's own tests (its section 1(d)), the core's click rule, every 5 per cent of each knob, what the speaker does to the
figure and to the presets' headings, and what it costs. Each check has a null: a known-wrong case fed to the same check and seen
to fail. <code>measures.py</code> makes them.</p>
%(checks)s
<h3>The nulls</h3>
%(nulls)s
<h3>The mono fold on pink noise, tremolo</h3>
<p class="soft">The worst third-octave band of (L + R) / 2 against the mean of L and R, in dB, over ten seconds (the research's test) and
read every 85 ms (the 95th percentile), which sees a comb that moves.</p>
%(mono)s
<h3>The headings: honestytest's movement, held</h3>
<p class="soft">Each preset's held note, late (7 to 10 s held), dry, braked, at chorale and at tremolo; S where it reads Settled, B where
Breathing. A spinning speaker keeps every held note moving, as the Reverb and the Delay at full do; braked, nothing changes heading.</p>
%(honesty)s
<h3>What it costs</h3>
<p class="soft">At 48 kHz, as a share of one core: the least of five reads, and the median.</p>
%(cost)s

<h2 id="questions">8. Questions for the owner</h2>
<div class="box ask"><ol>
<li>Does the switch between chorale and tremolo sound right: the horn there in a second and a half, the drum five or six seconds
behind? Faster, slower, or as it is?</li>
<li>Is Speed as one knob, chorale at nought to tremolo at 100 with the rotors' inertia between, what you want on the line, or a
two-way switch (Chorale, Tremolo) with the knob under the arrow?</li>
<li>In the blind round, which letter is the speaker you would keep? Is the spaced pair's width (R) worth its mono fold, or is the
coincident default right?</li>
<li>One input or two cabinets: does the chord summed into one cabinet (section 3) sound truer, or does keeping the figure matter more?</li>
<li>The amp: should a driven amp come with the speaker, or be a module of its own you put above it (the design's recommendation)?</li>
<li>The brake: keep it (under the arrow), or is stopping the rotors not something you would reach for?</li>
</ol></div>
</main></body></html>
"""

co = max(v["tenSeconds"] for k, v in R["mono"].items() if k.startswith("coincident"))
sp = max(v["tenSeconds"] for k, v in R["mono"].items() if k.startswith("spaced"))
out = page % {
    "style": STYLE, "target": CL["target"], "chord": esc(src["chord"][0] + ". " + src["chord"][1]),
    "line": esc(src["line"][0] + ". " + src["line"][1]),
    "pad": esc(src["pad"][0] + " (" + src["pad"][1] + ")"),
    "piano": esc(src["piano"][0] + " (" + src["piano"][1] + ")"),
    "speeds": row(["dry-chord", "chorale-chord", "tremolo-chord", "switch-chord", "brake-chord", "sweep-chord"]),
    "ladder": row(["dry-line", "rung1", "rung2", "rung3", "rung4", "rung5"]),
    "minus": row(["minusDoppler", "minusLevel", "minusDrum", "minusRefl"]),
    "mics": row(["mics-co", "mics-co-mono", "mics-sp", "mics-sp-mono", "mics-one", "mics-one-mono"]),
    "drymono": BY["dry-chord"]["mono"], "co": co, "sp": sp,
    "others": row(["dry-pad", "chorale-pad", "tremolo-pad", "dry-piano", "chorale-piano", "tremolo-piano"]),
    "amp": row(["switch-chord", "amp3-chord", "amp6-chord", "amp10-chord", "rung4", "amp10-line"]),
    "blind": blind_cards, "key": key,
    "checks": table(["Check", "", "Reading"], checks), "nulls": table(["Null", "", "Reading"], nulls),
    "mono": table(["Way", "10 s (dB)", "every 85 ms (dB)"], mono, numeric={1, 2}),
    "honesty": table(["Preset, probe", "dry", "braked", "chorale", "tremolo"], honrows, numeric={1, 2, 3, 4}),
    "cost": table(["Way", "least", "median"], cost, numeric={1, 2}),
}
open(os.path.join(HERE, "index.html"), "w").write(out)
print("index.html", len(out))
