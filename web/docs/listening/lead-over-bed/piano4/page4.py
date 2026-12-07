"""Round 4's listening page, from results4.json and measures4.json.

    python3 web/docs/listening/lead-over-bed/piano4/page4.py     # index.html
"""
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from study4 import VARIANTS, MONO, BEST, slug
R = json.load(open(os.path.join(HERE, "results4.json")))
M = json.load(open(os.path.join(HERE, "measures4.json")))
CSS = open(os.path.join(os.path.dirname(HERE), "page_css.txt")).read()
E = html.escape
LABEL = {m: l for m, l, _ in VARIANTS}
NOTE = {21: "A0", 28: "E1", 33: "A1", 40: "E2", 45: "A2", 48: "C3", 60: "C4", 84: "C6", 96: "C7", 108: "C8"}

def clip(cid, cls):
    c = R["clips"][cid]
    return ('<div class="clip %s"><div class="name">%s</div><div class="soft">%s</div>'
            '<audio controls preload="none" src="%s"></audio><div class="lvl">%.1f LUFS, peak %.1f dBFS</div></div>'
            % (cls, E(c["label"]), E(c.get("what", "")), c["audio"], c["lufs"], c["peak"]))

def cls(m): return "ref" if m in ("felt", "fit", "base") else "wet" if m == BEST else "proto"
def row(kind): return "".join(clip("%s-%s" % (kind, slug(m)), cls(m)) for m, _, _ in VARIANTS)
def alone_row():
    out = ""
    for m, _, _ in VARIANTS:
        out += clip("alone-" + slug(m), cls(m))
        if m in MONO: out += clip("mono-" + slug(m), "ref")
    return out

def tab(head, rows):
    return '<div class="scroll"><table><tr>%s</tr>%s</table></div>' % ("".join("<th>%s</th>" % h for h in head),
           "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else '<td class="n">%s</td>') % c for i, c in enumerate(r)) for r in rows))

def f(x, fmt="%.0f"): return "-" if x is None else fmt % x

B = M["bass"]; T = M["top"]; S = M["stereo"]; K = M["clicks"]
SP = ["0.5", "1.0", "2.2", "4.0"]
bass_l1 = tab(["L1 - max(L2..L10), dB, at 0.5 / 1 / 2.2 / 4 m/s"] + [NOTE[k] for k in (21, 28, 33, 40, 45, 48)],
              [[E(LABEL.get(m, m))] + [" / ".join(f(B[m][str(k)][s]["l1_less_max_db"]) for s in SP) for k in (21, 28, 33, 40, 45, 48)] for m in B])
bass_lvl = tab(["Peak 10 ms level against C4's, dB, at 1 / 4 m/s"] + [NOTE[k] for k in (21, 28, 33, 40, 45, 48)] + ["Under C4 at every speed"],
               [[E(LABEL.get(m, m))] + [" / ".join(f(B[m][str(k)][s]["peak_db"] - B[m]["60"][s]["peak_db"], "%+.0f") for s in ("1.0", "4.0")) for k in (21, 28, 33, 40, 45, 48)]
                + ["yes" if all(B[m]["below_c4_at_" + s] for s in SP) else "no"] for m in B])
bass_more = tab(["Centroid's slope against speed (log-log; the hammer law ~0.4)", "A0", "A1", "A2", "C3"],
                [[E(LABEL.get(m, m))] + [f(B[m][str(k)]["centroid_slope"], "%.2f") for k in (21, 33, 45, 48)] for m in B])
top_t = tab(["At 1 / 4 m/s", "C6 fundamental, dB/s (20-300 ms)", "C7 fundamental, dB/s", "C7 partials 2-4 against 1 (4 m/s)", "C7 energy under f0, first 100 ms, dB", "C7 centroid at 5, 45, 95 ms, Hz (4 m/s)"],
            [[E(LABEL.get(m, m)),
              " / ".join(f(T[m]["84@%s" % s]["fund_db_per_s"]) for s in ("1", "4")),
              " / ".join(f(T[m]["96@%s" % s]["fund_db_per_s"]) for s in ("1", "4")),
              " / ".join(f(r, "%.1f") for r in T[m]["96@4"]["ratios"]),
              " / ".join(f(T[m]["96@%s" % s]["below_f0_db"]) for s in ("1", "4")),
              " / ".join(f(c) for c in T[m]["96@4"]["centroid_path_hz"])] for m in T])
bands = ["63", "125", "250", "500", "1000", "2000", "4000", "8000"]
def band_val(m, b):
    c = S[m]["coherence"]; k = min(c, key=lambda x: abs(float(x) - float(b))); return c[k]
st_t = tab(["Stereo"] + ["coh. %s Hz" % b for b in bands] + ["Phrase corr.", "Worst note's mono loss, dB", "Out-of-phase notes (of 30)"],
           [[E(LABEL.get(m, m))] + [f(band_val(m, b), "%.2f") for b in bands] + [f(S[m]["phrase_corr"], "%.2f"), f(S[m]["worst_mono_loss_db"], "%.1f"), str(S[m]["out_of_phase"])] for m in S])
clk_t = tab(["Clicks (core/tests/pieces/clicks.py), every candidate / fast and broadband", "In the phrase", "In the top alone"],
            [[E(LABEL.get(m, {"full-fit": "Round 2's Full (the null)", "full-fit-quiet": "Full, its noises out (round 3)"}.get(m, m))),
              "%d / %d" % (K[m]["phrase"]["every"], K[m]["phrase"]["fast_broadband"]), "%d / %d" % (K[m]["top"]["every"], K[m]["top"]["fast_broadband"])] for m in K])
pv = R["phrase_velocities"]; cost = R["cost"]

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Piano round four</title><style>%(css)s</style></head><body><main>
<h1>A piano, round 4: what reaches the listener</h1>
<p class="soft">The listening page for "Round 4 of the piano" in <code>web/docs/lead-over-bed.md</code>, 7 Dec. A study: nothing is built.
Your research put the bass, the top and the stereo down to one root: the model sent the strings' own spectrum straight out, where a
piano's board filters what reaches you. The base is round 3's best less its pan by key; each clip but the last makes one change to it.</p>

<div class="box judgement-box"><b>What to listen for.</b> The bass first, in section 1b, where each sound plays bass, middle and top at one
touch and is matched as a whole, so the bass's level against the middle is heard and not normalised away. Then whether <i>a. Bass
radiation</i> makes the bass a piano's (lighter, its pitch carried by its upper partials). Then the top in section 2, and last stereo:
each of the centred base, <i>e. Stereo as mid and side</i> and the best has its mono fold beside it in section 3.</div>

<div class="box numbers-box"><b>How the clips were made and matched.</b>
<ul>
<li>Felt piano is the core; round 2's Fitted is <code>../piano2/</code>; everything else is <code>piano4_render</code> over round 2's voice
and round 3's board, untouched for the base (it is round 3's best to the bit at middle C).</li>
<li>No recording of any piano was read, fitted to or shipped.</li>
<li>Matched as before: keys, the top and the registers clip at -29 LUFS, the phrase at -23; over the bed, the bed at -27 and the lead at
-24. A mono fold is (L + R) / 2 matched as its stereo clip.</li>
<li><b>How the phrase plays its bass.</b> Its bass notes (C2, D2, G2, A2) are struck at %(bass)s, mean %(bm).0f; everything above at
%(rlo)d to %(rhi)d, mean %(rm).0f. So the bass was not struck harder than the rest: what you heard as too full and loud was the model.</li>
</ul></div>

<h2>1. One key, three velocities</h2>
<div class="clips">%(keys)s</div>
<h3>1b. Bass, middle and top at one touch</h3>
<p>A1, C2, C4, E4, C6 and E6 each struck at 1 m/s, then again at 2.2 m/s, in one clip matched as a whole.</p>
<div class="clips">%(regs)s</div>

<h2>2. The top alone, C5 to C7</h2>
<div class="clips">%(top)s</div>

<h2>3. The phrase, alone (and in mono)</h2>
<div class="clips">%(alone)s</div>

<h2>4. Over your bed</h2>
<div class="clips">%(bed)s%(over)s</div>

<h2>5. Measured</h2>
<p><code>measures4.py</code>, the research's own measures (its 1.4, 2.4 and 3.5); each was first seen to fail on a known-wrong input.</p>
<h3>The bass</h3>
<p>The fundamental against the strongest of partials 2 to 10 in the first 300 ms. Fletcher, Blackham and Stratton measured -23 dB at A0,
-26 at G1 and about 0 at G2 (an upright, so give or take 5).</p>
%(l1)s
<p>Level against middle C's at the same hammer speed. Goebl and Bresin: the higher the pitch, the louder at the same velocity.</p>
%(lvl)s
%(more)s
<h3>The top</h3>
<p>Bensa et al.'s fitted strings: C7's fundamental 80 to 100 dB/s, partials 2 to 4 at about 1.5, 2.5 and 3.8 times that. A dash is a partial
more than 50 dB under the fundamental, which cannot be timed.</p>
%(top_t)s
<h3>Stereo</h3>
<p>Coherence of L and R in third octaves over the phrase (a 30 cm spaced pair's would be about 0.9 at 144 Hz, 0.5 at 350 Hz and near nought
above 600), the phrase's broadband correlation, and over thirty single notes the worst loss on folding to mono and the notes whose L and R
are out of phase.</p>
%(st_t)s
<h3>Clicks</h3>
<p>The core's own click measure (<code>core/tests/pieces/clicks.py</code>, run unchanged: a millisecond whose energy above 15 kHz is eight
times the median of the 80 ms around it), on the phrase and the top alone matched to -23 LUFS. Round 2's Full is its null.</p>
%(clk_t)s
<div class="box numbers-box"><b>What it costs.</b> A voice: %(v).2f per cent of a core, as round 3's. Shared, once for the instrument, on top
of the base: the radiation weighting %(c_rad).2f, the top's losses %(c_b).2f, the frame %(c_f).2f, the halo %(c_h).2f, mid and side %(c_ms).2f,
and all of them together %(c_best).2f per cent of a core (a dash or a negative is under what timing can read).</div>

<h2>6. Questions for you</h2>
<div class="box decide-box"><ol>
<li><b>The bass:</b> in section 1b, is its level against the middle now right? Is <i>a. Bass radiation</i> a piano's bass?</li>
<li><b>The top:</b> does <i>b</i>, <i>c</i> or <i>d</i> take the last of the electric piano out of it, and does the best?</li>
<li><b>Stereo:</b> is <i>e</i>'s width right, and does its mono fold still sound right to you (it is the centred base's body exactly)?</li>
</ol></div>
</main></body></html>
"""
def cc(m):
    v = cost.get(m); return 100 * v if v is not None else float("nan")
open(os.path.join(HERE, "index.html"), "w").write(page % dict(
    css=CSS, keys=row("keys"), regs=row("regs"), top=row("top"), alone=alone_row(), bed=clip("bed", "ref"), over=row("over"),
    bass=", ".join(str(v) for v in pv["bass"]), bm=pv["bass_mean"], rlo=min(pv["rest"]), rhi=max(pv["rest"]), rm=pv["rest_mean"],
    l1=bass_l1, lvl=bass_lvl, more=bass_more, top_t=top_t, st_t=st_t, clk_t=clk_t,
    v=100 * cost["base_per_voice"], c_rad=cc("base+rad"), c_b=cc("base+bensa"), c_f=cc("base+frame"), c_h=cc("base+halo"),
    c_ms=cc("base+ms"), c_best=cc(BEST)))
print("index.html")
