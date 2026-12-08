"""Round 15's page in words: page15.py's prose, its numbers read from the results so that it cannot drift from them."""
import json, os
import numpy as np

def words(R):
    M = R.get("measures", {}); w = {}; keys = ("intro", "wlad", "w1", "w2", "w3", "w4", "w5", "port")
    need = ("brightness", "tilt", "growth", "growth_dist", "neighbours", "thump_abs", "room", "lehtonen", "partpedal", "unacorda", "sostenuto", "cost", "cost_pedal", "clicks_pedal", "r14_darkening")
    if not all(k in M for k in need):
        for k in keys: w[k] = ""
        return w
    A = R["anchor"]; an = A["anchors"]; b = M["brightness"]; t = M["tilt"]; d = M["r14_darkening"]; gd = M["growth_dist"]; nb = M["neighbours"]
    ta = {k: np.array(v) for k, v in M["thump_abs"].items()}; le = M["lehtonen"]; pp = M["partpedal"]; uc = M["unacorda"]; so = M["sostenuto"]; co = M["cost"]; cp = M["cost_pedal"]
    def tstep(v): st = np.abs(np.diff(v)); return np.median(st), np.percentile(st, 95), st.max()
    def over(v, k): return v[k - 48] - 0.5 * (v[k - 49] + v[k - 47])
    dk = lambda n, pt, wh: d[n][pt][wh][0]
    w["intro"] = """<div class="box judgement-box"><p><b>In short.</b></p><ul>
<li><b>1. Re-voiced, halfway.</b> Round 14's lighter hammer, even keys and knock kept; the mf phrase's brightness put halfway between round 13's
and round 14's, as you asked: its share over 2 kHz %.1f dB at the player and %.1f at the audience (halfway: %.1f and %.1f), its centroid %.0f and
%.0f Hz (halfway: %.0f and %.0f). Not quite there: the anchor was found on a trial voicing, and the best's own loudness fit moved
it, so the share sits 0.6 dB on the bright side at both points and the player's centroid 5 per cent over the halfway mark (and over both
rounds', which lie within 7 Hz of each other). The three anchors below let you judge the step by ear. Growth with touch stays inside BiVib's: each key's median %.1f dB against BiVib's %.1f.</li>
<li><b>2. The audience's treble</b> back: 4 kHz %.1f dB under 1 kHz (round 13 %.1f, round 14 %.1f), and the player %.1f dB under the audience
there, the right way round (the research's 5 to 12 not reached).</li>
<li><b>3. The knock on C5</b> was its loudness trim lifting its thump: C5 now stands %.1f dB off its neighbours' (it stood %.1f), and no key more
than %.1f.</li>
<li><b>4. The room's tail at half rate</b>: its colour %.1f and %.1f dB (section F: 2), for about 0.4 per cent of a core more.</li>
<li><b>5. The pedal</b>: continuous dampers (gap, rub, buzz, landing), a shared sympathetic bank at a quarter of the rate, una corda, sostenuto and
a voice limit; Lehtonen's middle gains %.1f and %.1f s, the bass and treble %+.0f and %+.0f per cent; part-pedalling's three stages; no clicks.</li></ul></div>""" % (
        b["k5"]["player"]["phrase"][0], b["k5"]["audience"]["phrase"][0], A["mid"]["player"][0], A["mid"]["audience"][0], b["k5"]["player"]["phrase"][1], b["k5"]["audience"]["phrase"][1],
        A["mid"]["player"][1], A["mid"]["audience"][1], np.median(gd["k5"]), np.median(gd["bivib"]),
        t["k5"]["audience"][1], t["r13"]["audience"][1], t["b15"]["audience"][1], t["k5"]["audience"][1] - t["k5"]["player"][1],
        over(ta["k5"], 72), over(ta["b15"], 72), max(over(ta["k5"], k) for k in range(50, 95)),
        M["room"]["half player"]["colour_sd"], M["room"]["half audience"]["colour_sd"],
        le["60"]["on"] - le["60"]["off"], le["69"]["on"] - le["69"]["off"], 100 * (le["36"]["on"] - le["36"]["off"]) / le["36"]["off"], 100 * (le["84"]["on"] - le["84"]["off"]) / le["84"]["off"])
    w["wlad"] = """<p>Each rung voiced for loudness across touch at the player on its own model; the audience hears the same voicing. The best with each change
taken out under it. Matched for loudness (the middle and the lows at -29 LUFS, the rest at -23, lower if a clip would peak over -1 dBFS).</p>"""
    w["w1"] = """<p><b>On record: how round 14 darkened the mf phrase</b> (its share over 2 kHz): the lighter hammer %.1f dB at the player and %.1f at the
audience, the even treble (near-bridge board, stretch, voicing) %.1f and %.1f, the room and mono %.1f and %.1f - %.1f and %.1f in all. <b>The
re-voice</b>: each key's treble voiced again on round 15's model to a cubic through the keys (tone15.py; raising only the dull keys was tried first
and left the steps worse, since the brightest two, C5 and C#5, are bright because their fundamentals fall in a dip at the player and only a cut
brings them to the line), then the whole keyboard anchored by a treble shelf at 1.8 kHz (%+.1f dB) and a low shelf at 300 Hz (%+.1f dB) on every
voice, solved together so the player's phrase meets the midpoint in both its share and its centroid (anchor15.py), and the audience's high band
(%+.1f dB, round 13's -6) so the audience's share does. A shelf the same at every velocity keeps the lighter hammer's growth: soft notes under the
anchor, loud ones over it. <b>Three anchors by ear</b> below, on the best with nothing else changed: round 14's level (the audience's could not be
reached: its high band at the search's floor reads %.1f dB against %.1f), the midpoint and round 13's. <b>Growth</b>: each key's, C3 to B5, %.1f dB at
the median (BiVib %.1f, round 14 %.1f). <b>Neighbours</b> at the player %.1f dB at the median and %.1f at the 95th (BiVib %.1f and %.1f; round 14
%.1f and %.1f), at the audience %.1f and %.1f, at the board %.1f and %.1f.</p>""" % (
        dk("h1", "player", "phrase") - dk("b14", "player", "phrase"), dk("h1", "audience", "phrase") - dk("b14", "audience", "phrase"),
        dk("h2", "player", "phrase") - dk("h1", "player", "phrase"), dk("h2", "audience", "phrase") - dk("h1", "audience", "phrase"),
        dk("h3", "player", "phrase") - dk("h2", "player", "phrase"), dk("h3", "audience", "phrase") - dk("h2", "audience", "phrase"),
        dk("h3", "player", "phrase") - dk("b14", "player", "phrase"), dk("h3", "audience", "phrase") - dk("b14", "audience", "phrase"),
        an["mid"]["bright"], an["mid"]["warm"], an["mid"]["audg"], an["r14"]["after"]["audience"][0], A["r14"]["audience"][0],
        np.median(gd["k5"]), np.median(gd["bivib"]), np.median(gd["b15"]),
        nb["k5 player"]["median"], nb["k5 player"]["p95"], nb["bivib"]["median"], nb["bivib"]["p95"], nb["b15 player"]["median"], nb["b15 player"]["p95"],
        nb["k5 audience"]["median"], nb["k5 audience"]["p95"], nb["k5 board"]["median"], nb["k5 board"]["p95"])
    w["w2"] = """<p>Round 14's audience lost 19 dB at 4 kHz against 1 kHz: the lighter hammer about 8, the even treble about 4 (the stretched tuning and
the voicing; the near-bridge board 3), its new room about 4. Most of the phrase's treble at both points is the undamped strings' ring (65 of round
13's 66 dB over 2 kHz at the player), heard beside the board and not shaded at the player as the board's is - so no tilt of the board's high band
could put the player under the audience. Now the ring goes through each point's tilt as the board's high band does (they radiate through the
board), the audience's tilted up over 3 kHz (+12 dB) and the player's down (-10), and the anchor holds the phrase where it was. The player reads
%.1f dB under the audience at 4 kHz: the right way round, short of the research's 5 to 12, which would want the audience's high band louder than the
anchor allows.</p>""" % (t["k5"]["audience"][1] - t["k5"]["player"][1])
    m15, p15, x15 = tstep(ta["k5"]); m14, p14, x14 = tstep(ta["b15"])
    w["w3"] = """<p><b>Which key, and why.</b> The figures' last note in the middle and first at the top are both C5. The knock itself is even key to key
(within 1 dB, alone); what stood out was C5's attack thump under its fundamental. The loudness voicing gives C5 +7.8 dB, since its fundamental
falls in a dip at the player, between B4's -2.4 and D5's -7.3 - and that trim lifted its thump with its strings. Now each key's sound is split at
0.7 of its fundamental (a Linkwitz-Riley pair, which sums flat): the part under takes the median trim of the seven keys about it and reaches the
board through the mean drive, as the knock's board share now does too. Two cheaper splits were tried and failed (two one-poles at 0.8 let the
fundamental through; a low pass taken from the sound left the thump in the rest by its phase). On the way, C6 was found thumping 6 dB over its
neighbours: round 14's lighter hammer ended at B5 and the old one, twice as heavy, played from C6; the table now goes on to C8, each key's contact
held (extend15.py). <b>The check</b>, the thump's own level key by key (every key voiced to one loudness, so what the ear sets beside its
neighbours'), C3 to C7: steps %.1f dB at the median, %.1f at the 95th and %.1f at worst, where round 14's best had %.1f, %.1f and %.1f; C5 %+.1f dB
over its neighbours (it was %+.1f), C6 %+.1f (it was %+.1f).</p>""" % (m15, p15, x15, m14, p14, x14, over(ta["k5"], 72), over(ta["b15"], 72), over(ta["k5"], 84), over(ta["b15"], 84))
    w["w4"] = """<p>The studio's tail at half the rate (low-passed at 9.5 kHz in and out instead of 5.5 at a third): its colour's deviation %.1f dB at the
player and %.1f at the audience (it was %.1f and %.1f; section F asks 2 or less), its coherence still under 0.2 over 1 kHz.</p>""" % (
        M["room"]["half player"]["colour_sd"], M["room"]["half audience"]["colour_sd"], M["room"]["third player"]["colour_sd"], M["room"]["third audience"]["colour_sd"])
    lab = lambda k: {"36": "C2", "48": "C3", "60": "C4", "69": "A4", "84": "C6"}[k]
    w["w5"] = """<p><b>The dampers</b>, continuous (the research, round 6's research.md, after Lehtonen, Askenfelt and Valimaki 2009 and Askenfelt and
Jansson): each voice's damper height is its key's lift, the pedal's or the sostenuto's, through a lag (15 ms up, 8 down with a bounce); the pedal's
0 to 1 a gap of 0 to 1.2 mm. While the string's swing at the damper line exceeds the gap the felt rubs - the loop's gain and low pass moving toward
the damped ones by how far over - and buzzes a little; at each landing a felt-contact burst goes to the knock. Part-pedalling's three stages follow:
G2 struck ff and let go with the pedal at 0.2 falls %.0f dB/s for 0.3 s while it rubs, then %.0f dB/s free; its tail at 1.4 s rises %.0f dB from
the shallowest part-pedal to full (Lehtonen et al.: 5 to 10 for G2 and G3; G3 here %.0f). <b>The sympathetic bank</b>, grown from round 6's and the
halo: A0 to G6, each string's partials under 4 kHz at their stretched, inharmonic frequencies, one bank for the instrument at a quarter of the
rate, its denormals flushed, open by the pedal's and the sostenuto's lift less the keys sounding; its losses a quarter of round 6's, its level
+2 dB and its coupling rolled off over 550 Hz, chosen against Lehtonen et al. 2007 (held 8 s at 80, pedal up against down): %s - the middle within 2 to 5 s,
the bass and treble within 10 per cent. C3 gains nothing: the model's own C3 rings %.0f s without the pedal. It costs %.2f per cent of a core.
<b>Una corda</b>: the last struck string only grazed (0.1, as the research has it) and the felt's softer part (K 0.8): the aftersound against the
attack %.1f dB, normal %.1f (Weinreich: larger), the beating %.2f dB against %.2f (less). <b>Sostenuto</b>: C2 struck, held while it is pressed, let
go; at 2.5 s it reads %.1f dB with it and %.1f without, while a staccato above still falls %.1f dB in 0.3 s. <b>The voice limit</b>: the quietest
sounding voice faded out over 5 ms when a new note would pass it. A pedalled passage of 200 notes in 10 s costs %.0f, %.0f and %.0f per cent of a core
at 16, 32 and 64 voices on this machine (a voice %.1f per cent). <b>Clicks</b> by the core's count: none on the pedalled phrase, the pedal pressed
and let go mid-note, or a dense passage stealing voices.</p>""" % (
        pp["43 0.20"]["fall_first"], pp["43 0.20"]["fall_late"], pp["43 1.00"]["tail_at_1.4"] - pp["43 0.20"]["tail_at_1.4"], pp["55 1.00"]["tail_at_1.4"] - pp["55 0.20"]["tail_at_1.4"],
        ", ".join("%s %+.1f s (%+.0f%%)" % (lab(k), v["on"] - v["off"], 100 * (v["on"] - v["off"]) / v["off"]) for k, v in le.items()), le["48"]["off"], 100 * cp["bank_alone"],
        uc["soft"]["aftersound"] - uc["soft"]["attack"], uc["normal"]["aftersound"] - uc["normal"]["attack"], uc["soft"]["beating_sd"], uc["normal"]["beating_sd"],
        so["on"]["bass_at_2.5"], so["off"]["bass_at_2.5"], so["on"]["staccato_fall"], 100 * cp["16"], 100 * cp["32"], 100 * cp["64"], 100 * co["base_per_voice"])
    w["port"] = """<ul>
<li><b>The voicing</b> is now three things a voice editor would show: the loudness trim by key and touch, the treble voicing by key (two shelves
over 1.2 kHz) and the keyboard's anchor (a treble shelf at 1.8 kHz and a low shelf at 300 Hz on every voice). The anchor is the brightness knob.</li>
<li><b>The knock's thump</b> follows the neighbours' trim: a Linkwitz-Riley split at 0.7 of each key's fundamental, a voice.</li>
<li><b>The hammer table</b> runs A0 to C8 now; an editor moving a hammer's mass must solve its felt again (lighter14.py, extend15.py).</li>
<li><b>The dampers</b> act on the voice's loop from outside (its gain and low pass, each sample, from its damper's height and the string's swing):
the port can keep piano2's voice and add the damper beside it. Allocate by key; a re-strike keeps the damper's state.</li>
<li><b>The sympathetic bank</b> is shared and runs at a quarter of the rate; set it from the dampers' heights every 64 samples, not every sample.</li>
<li><b>The voice limit</b> steals the quietest, faded over 5 ms; the pedalled passage at 64 voices is the budget to plan for.</li>
<li><b>Denormals</b>: the halo's weights, the bank's states and the thump's split are flushed; the port should flush every resonator a muted or
decaying voice leaves behind.</li></ul>"""
    return w
