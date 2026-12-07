"""Round 5's listening page, from results5.json and measures5.json.

    python3 web/docs/listening/lead-over-bed/piano5/page5.py     # index.html
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from study5 import VARIANTS, BEST, slug
R = json.load(open(os.path.join(HERE, "results5.json")))
M = json.load(open(os.path.join(HERE, "measures5.json")))
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
LABEL = {m: l for m, l, _ in VARIANTS}

def clip(cid, cls):
    c = R["clips"][cid]
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))
def cls(m): return "ref" if m in ("felt", "r5") else "wet" if m == BEST else "proto"
def row(kind): return "".join(clip("%s-%s" % (kind, slug(m)), cls(m)) for m, _, _ in VARIANTS)
def alone(): return "".join(clip("alone-" + slug(m), cls(m)) + clip("mono-" + slug(m), "ref") for m, _, _ in VARIANTS)
def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))
def f(x, fmt="%.0f"): return "-" if x is None else fmt % x

S, T, K = M["stereo"], M["top"], M["clicks"]
BANDS = ["250", "397", "500", "630", "794", "1000", "1260", "1587", "2000", "3175", "5040"]
side = tab(["S against M, dB, by third octave (Hz)"] + BANDS + ["Phrase corr.", "Mono loss, dB"],
           [[E(LABEL[m]) + " (phrase)"] + [f(S[m]["phrase_side_ratio"][b], "%+.1f") for b in BANDS] + [f(S[m]["phrase_corr"], "%.2f"), f(S[m]["phrase_mono_loss_db"], "%.2f")] for m in S]
           + [[E(LABEL[m]) + " (worst note)"] + [f(S[m]["notes_worst_side_ratio"][b], "%+.1f") for b in BANDS] + ["", ""] for m in S])
corr = tab(["L against R, by third octave (Hz)"] + BANDS, [[E(LABEL[m])] + [f(S[m]["phrase_band_corr"][b], "%.2f") for b in BANDS] for m in S])
top = tab(["C7 at 1 / 4 m/s", "Fundamental, dB/s", "Partials 2-4 against 1 (4 m/s)", "Under f0, first 100 ms, dB", "Centroid at 5 / 45 / 95 ms, Hz (1 m/s)",
           "Off the partials, 0-50 / 50-300 ms, dB (1 m/s)", "C8 fundamental, dB/s (4 m/s)"],
          [[E(LABEL[m]), " / ".join(f(T[m]["96@%s" % s]["fund_db_per_s"]) for s in ("1", "4")), " / ".join(f(r, "%.1f") for r in T[m]["96@4"]["ratios"]),
            " / ".join(f(T[m]["96@%s" % s]["below_f0_db"]) for s in ("1", "4")), " / ".join(f(c) for c in T[m]["96@1"]["centroid_path_hz"]),
            " / ".join(f(c) for c in T[m]["96@1"]["residual_db"]), f(T[m]["108@4"]["fund_db_per_s"])] for m in T])
clk = tab(["Clicks, every / fast and broadband", "Phrase", "Top alone"],
          [[E(LABEL.get(m, "Round 2's Full (the null)")), "%d / %d" % (K[m]["phrase"]["every"], K[m]["phrase"]["fast_broadband"]),
            "%d / %d" % (K[m]["top"]["every"], K[m]["top"]["fast_broadband"])] for m in K])
c = R["cost"]

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round five</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 5: the centre and the top</h1>
<p class="soft">The listening page for "Round 5 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built.
The base is round 4's best exactly as built; each clip but the last makes one change to it. Every phrase clip has its mono fold beside it.</p>

<div class="box judgement-box"><b>What to listen for.</b> In the phrase (section 3), whether <i>e1</i> or <i>e2</i> brings the piano back in front
of you, and which width you prefer. In the top alone (section 2), whether <i>t1</i>'s knock, at its level or 3 or 6 dB more, takes away the
last of the tine, and whether <i>t2</i> and <i>t3</i> make the top note stop as a piano's does. Then the best.</div>

<div class="box numbers-box"><b>Where the "too quiet in the middle" most likely lived:</b> 400 to 1250 Hz. Over the phrase, round 4's best put
the side %(s397)+.1f dB against the mid at 400 Hz and %(s630)+.1f at 630 (over it), with L and R anticorrelated there (%(c397).2f and
%(c630).2f), and about 3 dB under from 800 Hz to 1.25 kHz. Its phrase correlation of 0.82 was the bass's, where the side is nought. So in
the band where a voice's body sits the sound came as much from the sides as the middle, and the middle partly cancelled.</div>

<h2>1. One key, three velocities</h2>
<div class="clips">%(keys)s</div>
<h3>1b. Bass, middle and top at one touch</h3>
<div class="clips">%(regs)s</div>

<h2>2. The top alone, C5 to C7</h2>
<div class="clips">%(top_c)s</div>

<h2>3. The phrase, alone, and in mono</h2>
<div class="clips">%(alone)s</div>

<h2>4. Over your bed</h2>
<div class="clips">%(bed)s%(over)s</div>

<h2>5. Measured</h2>
<p><code>measures5.py</code>; each measure was first seen to fail on a known-wrong input (M alone reads the side ratio under -100 dB and the
correlation 1; an S equal to M reads 0 dB).</p>
<h3>The centre</h3>
%(side)s
%(corr)s
<h3>The top</h3>
<p>Bensa et al.: C7's fundamental 80 to 100 dB/s, partials 2 to 4 about 1.5, 2.5 and 3.8 times that; a piano's centroid starts at the knock and
settles towards f0 in 50 to 100 ms, a tine's stays put.</p>
%(top)s
<h3>Clicks</h3>
<p><code>core/tests/pieces/clicks.py</code>'s own count, unchanged, on the phrase and the top alone at -23 LUFS. <i>t2</i>'s two are the hard C6's
own onset above 15 kHz, 6e-4 RMS, just over the count's floor: the base's halo filled the 80 ms around it, and with the struck key's halo gone
it stands out. The best has none.</p>
%(clk)s
<div class="box numbers-box"><b>What it costs.</b> A voice: %(v).2f per cent of a core. Shared, over the base: <i>e1</i>'s bound %(e1).1f (42
sharp band passes reading the mid and side), <i>e3</i>'s second board pass %(e3).1f, <i>t2</i>'s muting %(t2).1f, and the best's all together
%(best).1f per cent of a core (timing noise about half a per cent).</div>

<h2>6. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>The centre:</b> does <i>e1</i> bring the piano in front of you? Or does it want <i>e2</i>'s narrower image?</li>
<li><b>The knock:</b> <i>t1</i> at its level, or 3 or 6 dB more?</li>
<li><b>The top:</b> is the best's top a piano's now, or still a little tine-like?</li>
</ol></div>
</main></body></html>
"""
r4 = S["r5"]
open(os.path.join(HERE, "index.html"), "w").write(page % dict(
    css=CSS, keys=row("keys"), regs=clip("regs-r5", "ref") + clip("regs-" + slug(BEST), "wet"), top_c=row("top"), alone=alone(),
    bed=clip("bed", "ref"), over=row("over"), side=side, corr=corr, top=top, clk=clk,
    s397=r4["phrase_side_ratio"]["397"], s630=r4["phrase_side_ratio"]["630"], c397=r4["phrase_band_corr"]["397"], c630=r4["phrase_band_corr"]["630"],
    v=100 * c["base_per_voice"], e1=100 * c["base+e1"], e3=100 * c["base+e3"], t2=100 * c["base+t2"], best=100 * c[BEST.replace("r5", "base")]))
print("index.html")
