"""Round 10's page in words: page10.py's prose, its numbers read from results10.json so that it cannot drift from them."""
import numpy as np

def words(R):
    M = R["measures"]; ev = M["evenness"]; e80 = M["evenness80"]; b = M["bass"]; bal = M["balance"]; cost = M["cost"]; st = M["stereo"]
    BEST = "r10+hm=pub+cs=s1+plate=32+vt=best"
    base, v1 = ev["r10"], ev["r10+vt=v1"]
    t = np.array([R["fits"]["v1"][v] for v in ("40", "80", "110")])
    bd6 = float(R["models"]["DRY6"].split("bd=")[1]); bd12 = float(R["models"]["DRY12"].split("bd=")[1])
    sh = M["board_share"]["r10"]
    def fb(m, k): d = b[m][k]; return d["force_bw_ff"] / d["force_bw_pp"]
    keys = ("21", "24", "28", "36", "43", "48")
    w = {}
    w["intro"] = """<div class="box judgement-box"><p><b>In short.</b></p><ul>
<li><b>Voicing across touch works.</b> The worst step between neighbouring keys at 40 falls from %.1f dB to %.1f, at 110 from %.1f to %.1f, and in the
middle (A3 to E4) at 40 from %.1f to %.1f. It costs nothing a sample.</li>
<li><b>The bass hammer was not what sounds synthesized.</b> Ours already brightens as the published law says: its force's bandwidth rises %.1f to
%.1f times from 0.5 to 7 m/s, where Russell and Rossing's v<sup>0.41</sup> gives 2.95. Refitted to the published felt, little changes. What keeps the bass
narrow is downstream of the hammer, and not yet found (section 2).</li>
<li><b>The bass's bridge share is fitted:</b> the upper partials now fall %.1f to %.1f times Bensa's at A0 to G2, from %.1f to %.1f.</li>
<li><b>Rank 32</b> makes the worst key's drive 14 dB clean, from 6, for about %.0f per cent of a core more; it is barely heard.</li>
<li><b>Less direct sound</b> needs almost no make-up (the phrase is the board's already) and shows the board's own unevenness, key to key.</li>
<li><b>The best is 1 to 4 together.</b></li></ul></div>""" % (
        base["40"]["max_db"], v1["40"]["max_db"], base["110"]["max_db"], v1["110"]["max_db"], base["40"]["middle_max_db"], v1["40"]["middle_max_db"],
        min(fb("r10", k) for k in keys), max(fb("r10", k) for k in keys),
        min(b["r10+cs=s1+vt=s80"][k]["upper_fall"] for k in keys[:5]), max(b["r10+cs=s1+vt=s80"][k]["upper_fall"] for k in keys[:5]),
        min(b["r10"][k]["upper_fall"] for k in keys[:5]), max(b["r10"][k]["upper_fall"] for k in keys[:5]), 100 * cost["r10+plate=32+vt=k80"])
    w["w1"] = """<p><b>How the fit works.</b> At each of three touches, 40, 80 and 110, every key is struck alone and held 1.5 s, and its loudness
(BS.1770, ungated) is set against a target: a cubic in the key fitted to round 8's base at that touch, so the register's trend is kept and the one
point's wolf notes are not (round 9's target, now at three touches). The trims, 88 keys by three, are read when a note starts, linear in the velocity
between 40, 80 and 110 and held beyond them; a key struck again takes its new touch's trim. The trims differ by touch: %.1f dB RMS between 40 and 80,
up to %.1f. <b>It costs nothing a sample</b>: one interpolation when a note starts. The pp run is at 35, under the lowest fitted touch, so it takes
40's trim.</p>""" % (float(np.sqrt(((t[0] - t[1]) ** 2).mean())), float(np.abs(t[0] - t[1]).max()))
    w["w2"] = """<p><b>What was fitted to what.</b> The hammers' masses are PASP's, after Stulov (about 11 g in the bass), the felt's exponent Chaigne and
Askenfelt's at C2 (2.3), in the range published for used hammers (Hall and Askenfelt, 2.2 to 3.5; Giordano, about 2 in the bass rising to 4 at the
top), and Stulov's hysteresis at his fitted eps of 0.9 (round 2 had 0.8) and tau0 of 10 microseconds; the felt's stiffness is refitted key by key
so that a strike at 100 meets Askenfelt and Jansson's contact times, as round 2's was. The strike point is round 1's, an eighth in the bass. The 2009
table of a bass hammer's parameters (Kartofelev and Stulov) could not be reached from this session, nor Giordano and Winans's or Conklin's papers;
Hall's small-hammer work is not used. Higher exponents and longer hysteresis (to 3.5 and 0.3 ms) were tried (hammer10.py): C1's strike widened to
69 partials with the longest, but its brightening by touch fell and C2 did not move at all.</p>
<p><b>The hammer was already right.</b> Its force's bandwidth, 40 dB down, rises %.1f to %.1f times from 0.5 to 7 m/s at A0 to C3 in the base, and
%.1f to %.1f refitted, where Russell and Rossing's v<sup>0.41</sup> gives 2.95. The diagnostic's "barely brightens" (round 7) read the whole note's
centroid, which rises only %.2f to %.2f times. And the strike is as narrow either way: %d to %d partials within 40 dB.</p>
<p><b>What the hammer search found instead.</b> At C2 the string's direct path holds partial 10 at -44 dB, the board path at -80, and the board
carries most of the bass. The board's mean response from the strings' force falls about 7 dB an octave, 40 dB from 300 Hz to 8 kHz: round 3's
weights falling as 1 / &radic;f with a loss rising with frequency (round 9 kept that balance band for band), where a point-driven plate below its
coincidence radiates a power independent of frequency (Heckl; Cremer, Heckl and Petersson). <b>2b, a study,</b> takes that slope out: the bass's
partials barely move (G2 %d to %d, to %.0f Hz; C3 %d to %d), so the slope is not what keeps the bass narrow either; it brightens the whole
instrument (the top passage's correlation %.2f against %.2f). What narrows the bass is still open: the board's lowest partials standing far over the
rest, and the direct path's high pass at 90 Hz, are round 11's candidates.</p>""" % (
        min(fb("r10", k) for k in keys), max(fb("r10", k) for k in keys), min(fb("r10+hm=pub+vt=h80", k) for k in keys), max(fb("r10+hm=pub+vt=h80", k) for k in keys),
        min(b["r10"][k]["centroid_ratio"] for k in keys), max(b["r10"][k]["centroid_ratio"] for k in keys),
        min(b["r10"][k]["partials_40db"] for k in keys), max(b["r10"][k]["partials_40db"] for k in keys),
        b["r10"]["43"]["partials_40db"], b["r10+flat=1+vt=f80"]["43"]["partials_40db"], b["r10+flat=1+vt=f80"]["43"]["highest_hz"],
        b["r10"]["48"]["partials_40db"], b["r10+flat=1+vt=f80"]["48"]["partials_40db"], st["r10+flat=1+vt=f80"]["top"]["corr"], st["r10"]["top"]["corr"])
    s1 = b["r10+cs=s1+vt=s80"]; ff = M["fund_fall"]
    w["w3"] = """<p><b>The fit.</b> The bridge's prompt stage is the bridge's coupling, a multiple of the aftersound's rate that every partial loses
alike each pass. At A0, C1, E1, C2, G2 and C3 it is bisected (as a factor on today's coupling, down to a floor of 5 per cent) until the upper
partials' first-stage fall (round 8's measure) is Bensa et al.'s, and interpolated in the key, back to today's by F#3 (which has no upper partial
standing to fit). A0 to G2 reach the floor:
the upper partials then fall %s times Bensa's (from %s). C3 keeps %.1f, its factor 0.08. <b>Round 7's reading was right:</b> the prompt stage was most
of the excess. Turning it down takes nothing the base had: neither shows a two-stage fall in the bass's fundamental at 80 (the table, where both hold
or rise for the first second as the board and the duplex fill in), and C2's rise is steeper with less stage (%.0f dB a second against %.0f).</p>""" % (
        ", ".join("%.1f" % s1[k]["upper_fall"] for k in keys[:5]), ", ".join("%.1f" % b["r10"][k]["upper_fall"] for k in keys[:5]), s1["48"]["upper_fall"],
        -ff["r10+cs=s1+vt=s80"]["36"]["early"], -ff["r10"]["36"]["early"])
    w["w4"] = """<p>Round 9's worst key was only 6 dB clean at rank 24; at 32 it is 14. Heard, little moves: each key's evenness at 80 is the same
(its own voicing), what sits behind the top notes as rough (%.1f against %.1f), and the top passage's side %.1f dB against %.1f. It costs %.0f per cent
of a core more on this machine. The best takes it, for the fidelity, at that cost.</p>""" % (
        bal["r10+plate=32+vt=k80"]["rough_rms_db"], bal["r10"]["rough_rms_db"], st["r10+plate=32+vt=k80"]["top"]["worst_side_db_250_5k"],
        st["r10"]["top"]["worst_side_db_250_5k"], 100 * cost["r10+plate=32+vt=k80"])
    w["w5"] = """<p>The string's direct path 6 and 12 dB down, the board and all it drives raised until the phrase is as loud: the make-up is %.2f and
%.2f dB, because the phrase's loudness is the board's already. Held treble notes are where the direct path counted: there the board goes from
%.1f dB under it to %+.1f and %+.1f over. (Measured on the base; the studies move it by exactly their scaling, which the renderer's solo paths do not see.)
What it does: <b>each key's own board shows</b> - unvoiced, the worst step between neighbours at 80 grows from %.1f dB to %.1f and %.1f; and
<b>what sits behind the top notes</b> runs a little smoother (%.1f and %.1f against %.1f), with the strike's knock and upper partials a little stronger
against the held fundamental (%.1f and %.1f dB against %.1f). A real piano is nearly all board; going that way would need its own voicing.</p>""" % (
        bd6, bd12, -sh, sh + 6 + bd6, sh + 12 + bd12, ev["r10"]["80"]["max_db"], e80["DRY6"]["80"]["max_db"],
        e80["DRY12"]["80"]["max_db"], bal["DRY6"]["rough_rms_db"], bal["DRY12"]["rough_rms_db"], bal["r10"]["rough_rms_db"],
        bal["DRY6"]["mean_db"], bal["DRY12"]["mean_db"], bal["r10"]["mean_db"])
    w["wcost"] = """<p>Change 1 is a table read when a note starts. Rank 32 is 8 more buses: 256 x 8 more multiply-adds a sample. The timer's noise is
large here this run (a voice read %.2f per cent, against 1.0 in round 9), so read the small ones as nought.</p>""" % (100 * cost["base_per_voice"])
    return w
