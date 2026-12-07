"""Round 3's listening page, from results3.json and measures3.json.

    python3 web/docs/listening/lead-over-bed/piano3/page3.py     # index.html
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from study3 import VARIANTS, slug
from measures3 import BEST
R = json.load(open(os.path.join(HERE, "results3.json")))
M = json.load(open(os.path.join(HERE, "measures3.json")))
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
REFS = ("felt", "fit", "full-fit")

def clip(cid, cls):
    c = R["clips"][cid]
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))

def cls(m): return "ref" if m in REFS else "wet" if m == BEST else "proto"
def row(kind): return "".join(clip("%s-%s" % (kind, slug(m)), cls(m)) for m, _, _ in VARIANTS)

def table():
    keys = ("72", "84", "96"); names = {"72": "C5", "84": "C6", "96": "C7"}
    head = "<tr><th></th>%s</tr>" % "".join("<th>%s</th>" % n for n in (
        "Tine: partials 2-4 less the fundamental, dB/s (C5 / C6 / C7)", "Fundamental's fall, dB/s",
        "Knock: first 30 ms off the partials, dB", "Shimmer, dB", "Attack: partial 2 against 1, first 100 ms, dB"))
    body = ""
    for m, label, _ in VARIANTS:
        if m == "felt": continue
        d = M[m]; f = lambda key, fn: " / ".join(fn(d[k]) for k in keys)
        body += "<tr><th>%s</th>%s</tr>" % (E(label), "".join('<td class="n">%s</td>' % x for x in (
            f("t", lambda x: "-" if x["tine_db_per_s"] is None else "%+.0f" % x["tine_db_per_s"]),
            f("f", lambda x: "%.0f" % x["fund_db_per_s"]),
            f("k", lambda x: "%.0f" % x["knock_db"]),
            f("s", lambda x: "%.1f" % x["shimmer_db"]),
            f("a", lambda x: "%.0f" % x["attack_db"][0]))))
    return '<div class="scroll"><table>%s%s</table></div>' % (head, body)

cost = R["cost"]
page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round three</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 3: the strings and the top</h1>
<p class="soft">The listening page for "Round 3 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built.
Round 2's Fitted is the base, and each clip but the last makes one change to it, so you can hear which change moves it.</p>

<div class="box judgement-box"><b>What to listen for.</b> First <i>Full, its noises out</i> against round 2's Full: were the clicks the laid-on
knock and damper? Then the top alone (section 2), where you hear the most wrong: which single change moves it away from an electric piano
- the dense board, the top dying sooner, its stretch, or the voiced top? Last, round 3's best (all the changes the numbers favoured)
and the same in the room, to tell the model from the space.</div>

<div class="box numbers-box"><b>How the clips were made and matched.</b>
<ul>
<li>Felt piano and the bed are the core; round 2's models are <code>../piano2/</code>; round 3's are <code>piano3_render</code> over round 2's
voice with one option on. The room is the instrument's own Reverb (<code>scope/plane.h</code>'s rack, untouched) at a Mix of 15.</li>
<li>No recording of any piano was read, fitted to or shipped. The board is 256 modes drawn from laws.</li>
<li>Matched as before: keys and the top at -29 LUFS, the phrase at -23; over the bed, the bed at -27 and the lead at -24.</li>
</ul></div>

<h2>1. One key, three velocities</h2>
<p>C2, C4 and C6, each at 40, 80 and 120.</p>
<div class="clips">%(keys)s</div>

<h2>2. The top alone, C5 to C7</h2>
<p>A line up to C7 and back at 80, a chord of C6, E6 and G6, then C6 at 40, 80 and 120.</p>
<div class="clips">%(top)s%(roomtop)s</div>

<h2>3. The phrase, alone</h2>
<div class="clips">%(alone)s%(room)s</div>

<h2>4. Over your bed</h2>
<div class="clips">%(bed)s%(over)s</div>

<h2>5. The top measured</h2>
<p><code>measures3.py</code>; each measure was first seen to fail on a known-wrong input. Struck at 100. A tine reads negative (its
upper partials outlive its fundamental); a piano's upper partials die faster. Bensa et al.'s fitted strings put the fundamental's fall at
about 10 dB/s at C4 and 80 at C7. Partials more than 50 dB under the fundamental are not read (at C6 and C7 only one or two are in range).</p>
%(table)s
<div class="box numbers-box"><b>What it costs.</b> A voice: %(v).2f per cent of a core (Fitted), %(vb).2f with every round-3 change but the
board. The dense board runs once for the instrument: %(b).1f per cent of a core, whatever the polyphony.</div>

<h2>6. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>Were the clicks the noises?</b> Is <i>Full, its noises out</i> free of them?</li>
<li><b>The top:</b> which single change moves it most from an electric piano? Does round 3's best get there?</li>
<li><b>The room:</b> does the reverb clip make the "something missing" go, or is it still in the model?</li>
<li><b>Keys across the stereo:</b> wanted, or does a lead want to stay narrow over the bed?</li>
</ol></div>
</main></body></html>
"""
open(os.path.join(HERE, "index.html"), "w").write(page % dict(
    css=CSS, keys=row("keys"), top=row("top"), alone=row("alone"), over=row("over"), bed=clip("bed", "ref"),
    roomtop=clip("room-top", "wet"), room=clip("room-best", "wet"), table=table(),
    v=100 * cost["fit_per_voice"], vb=100 * cost["best_per_voice_without_board"], b=100 * cost["board_per_second"]))
print("index.html")
