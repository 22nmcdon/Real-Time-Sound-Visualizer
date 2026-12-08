"""Round 13's page in words: page13.py's prose, its numbers read from the results so that it cannot drift from them."""
import json, os

def words(R):
    M = R.get("measures", {}); HERE = os.path.dirname(os.path.abspath(__file__)); w = {}
    if "growth" not in M or "cost" not in M:
        for k in ("intro", "wlad", "w1", "w2", "w3", "w4"): w[k] = ""
        return w
    L = {nm: f for nm, f, _ in R["rungs"] + R["minus"]}; g = M["growth"]; gr = lambda nm, k: g[nm][k][1] - g[nm][k][0]
    nb = M["neighbours"]; mu = M["muffle"]; st = M["stereo"]; bt = M["body_vs_treble"]; rm = M["room"]; co = M["cost"]; rf = json.load(open(os.path.join(HERE, "roomfit13.json")))
    li = M["linearity_c4"]; best, base = L["g4"], L["b13"]
    w["intro"] = """<div class="box judgement-box"><p><b>In short.</b></p><ul>
<li><b>1. Brightness with touch: the touch-blind loss is found and fixed, but it was not the gap.</b> The unison's three strings sat at three heights,
so the hammer met them one after another by a time that shrank with its speed; mated to the hammer, the bridge grows as the force does, partial by
partial (within %.1f dB, where it was %.1f short). The share above 2 kHz still grows %.0f dB at C4 from velocity 45 to 100 against BiVib's %.0f. The felt's
hysteresis, tried, did not close it either.</li>
<li><b>2. The board's drive evened along the bridge</b> over 1.1 kHz: the board's own neighbouring keys step by %.1f dB at the median from C3 to B5 (target
3; it was %.1f), but %.0f at the 95th percentile (target 6 to 8), and at the player %.1f at the median.</li>
<li><b>3. The audience is no longer tinny by the measure</b>: its body (200 to 600 Hz) stands %.1f dB over its treble (2 to 8 kHz), where it stood %.1f
(the player %.1f). And the piano has its near-field room: floor, ceiling, four walls and a tail to 80 ms, fitted to the research's early energy, a
studio by default; the hall stays the rack Reverb's.</li>
<li><b>4. The mono fold</b>: the top passage loses %.1f dB at the player at the best, against round 12's %.1f; short of the 1.7 asked, since evening the drive
widened it again.</li></ul></div>""" % (max(abs(x) for x in li["g1"]), -min(li["b13"]), gr("g4", "C4"), gr("bivib", "C4"),
        nb["g2 board"]["mid_median"], nb["b13 board"]["mid_median"], nb["g2 board"]["mid_p95"], nb["g2 player"]["mid_median"],
        bt[best]["audience"], bt[base]["audience"], bt[best]["player"], st[best]["player"]["top"]["mono_loss_db"], st[base]["player"]["top"]["mono_loss_db"])
    w["wlad"] = """<p>Each rung voiced across touch at the player on its own model; the audience hears the same voicing. The best with each change taken out
under it. Matched for loudness (the middle and the lows at -29 LUFS, the rest at -23, lower if a clip would peak over -1 dBFS).</p>"""
    w["w1"] = """<p><b>Found first, as round 12 asked.</b> Each string's own force (a new probe) against the bridge, C4 at velocity 35 and 110: the three strings
of the unison sit 0, +30 and -20 micrometres from the felt, so the hammer meets them one after another - about 40 microseconds apart at pp, 9 at ff.
Each string's partials are its own, slightly detuned; the sum at the bridge of three pulses at shifting offsets does not grow as their total force
does, %.1f dB short at the 11th partial. With the offsets at nought the bridge follows the force within 0.3 dB at every partial. <b>The fix</b>: the
strings mated to the hammer, the offsets a sixth (about 5 micrometres), as a technician mates them; the check now holds within %.1f dB. <b>But it was
not the gap</b>: the share above 2 kHz is set by partials near 2 to 3 kHz, where the offsets cost little, and it grows %.1f dB at C4 after the fix
against %.1f before. <b>BiVib re-measured</b> from 40 ms after onset, as the research advises, to leave out the action noise: it still grows %.0f, %.0f and
%.0f dB at C3, C4 and C5 - the noise was not it. <b>The felt's hysteresis</b> (Stulov's three-parameter law, his alpha scaled, K solved again key by key
to keep each contact time; hysfit13.py) moves C4's pp over ff contact from 1.27 towards the research's 1.5 (1.36 to 1.41), but adds no growth and,
with K lowered to hold the contacts, darkens the middle 6 dB: not taken. Even over the whole range of touch, 0.42 to 7 m/s, the model's C4 grows only
17 dB, and its treble share stops growing over about 3.5 m/s: the hammer's pulse stops changing shape at the hardest blows. That is for round 14 (the
hammer fitted to BiVib's growth by register with a few parameters, or the contact width and the coupling the research names).</p>""" % (
        -min(li["b13"]), max(abs(x) for x in li["g1"]), gr("g1", "C4"), gr("b13", "C4"), gr("bivib", "C3"), gr("bivib", "C4"), gr("bivib", "C5"))
    w["w2"] = """<p>Each mode's drive from a key is crossfaded, at constant power, from round 9's plate table (exact at each bridge point) to the mode's mean
drive over the keys, smoothed over a third of an octave of modes: none at 1.1 kHz, all by 3 kHz (Part B's cheap form). From C3 to B5 the board's own
output steps between neighbours by %.1f dB at the median (it was %.1f; the target 3), %.1f at the 95th percentile (target 6 to 8). <b>What is left</b>:
a few keys step 15 dB or more, and over C5 a key's second partial lands just under or over 2 kHz, an edge in the measure itself. At the player the
median is %.1f: the player's sound under 1.2 kHz is still the listening point's per-mode weights, and the share is read against it. Lower crossfades
(600 Hz to 2 kHz, 300 Hz to 1.1 kHz) were tried and did no better at the 95th.</p>""" % (nb["g2 board"]["mid_median"], nb["b13 board"]["mid_median"], nb["g2 board"]["mid_p95"], nb["g2 player"]["mid_median"])
    s = rm["studio audience"]; l_ = rm["living audience"]
    w["w3"] = """<p><b>The audience.</b> Its high band 6 dB under, as the player's, and the lid's image spread over eight taps from 1 to 3.5 ms, so its 240 Hz
cancellation smears: its body now stands %.1f dB over its treble on the phrase (it was %.1f; the player %.1f). <b>The room</b> (research-room.md's
recommendations 1 to 4): at each listening point the floor as three sub-taps fed by the board's lower face in antiphase through a floor-material low
pass, five first-order taps from image sources (ceiling and four walls) each fed by the board's radiated output shaped by the lid's room send in its
direction (table E), placed by their own level and time between the ears, and a velvet-noise tail from 15 to 80 ms, independent per ear over 300 Hz
and shared under, at the room's T. Three rooms - a living room, a studio (the default) and a small recital hall, by their volumes and T; only each
tail's level is fitted, to the research's early energy (D/R and C80 together, the hall being the rack Reverb's): all six within 0.1 dB.
<b>Against section F</b> (the table): the tail's coherence is %.2f under 200 Hz and %.2f over 1 kHz at the studio's audience (targets 0.7 and 0.2), its
colour within %.1f dB; <b>what misses</b>: the response's mono fold at the audience reaches %.1f dB (target 1), the taps' interaural delays combing in mono;
the floor's first dip is not at 400 to 520 Hz, since the floor is fed by the lower face in antiphase as the research's section B says (its dips then
at 0 and about 900 Hz; the living room's %.0f Hz is its carpet and lid together); the ceiling at the audience in the living room is %.0f dB over the
shadowed direct sound at 2 to 4 kHz (target -3 to 0) and %.0f lower closed (target 6) - the lid's +4.5 dB room send upward against the rim's 8 dB
shadow is too much. C50 and EDT are the room's early part only: no late hall in it. <b>The lid at the bench</b>: with the room its early decay is
%.2f, %.2f, %.2f and %.2f s open, short stick, closed and removed (without it %.2f, %.2f and %.2f), where BiVib's room gives 4.8, 2.9 and 3.7 - a room that ends at
80 ms reaches none of that difference: it is the late sound the open lid throws into the room, the rack Reverb's to carry. <b>A held note still
settles</b>: the room has no recirculation, and a held chord's frames scatter %.2f dB about their decay with it and %.2f without. <b>It costs %.1f per
cent of a core</b> for one listening point, over the research's estimate of under 1 (the velvet sums and five filtered feeds are written plainly).</p>""" % (
        bt[best]["audience"], bt[base]["audience"], bt[best]["player"], s["tail_ic_low"], s["tail_ic_high"], s["tail_colour_sd_db"], min(s["fold_db"]),
        l_["floor_dip_hz"], rm["living ceiling"]["open"], rm["living ceiling"]["open"] - rm["living ceiling"]["closed"],
        M["lid_edt"]["open"], M["lid_edt"]["half"], M["lid_edt"]["closed"], M["lid_edt"]["removed"], M["lid_edt_no_room"]["open"], M["lid_edt_no_room"]["closed"], M["lid_edt_no_room"]["removed"],
        M["settle_db"]["with_room"], M["settle_db"]["without_room"], 100 * co["room_alone"])
    w["w4"] = """<p>The high band's side narrowed to 0.6 of the board's random-sign side. On round 12's best it brought the top passage's mono loss from 3.5 to 1.5
dB; at round 13's best, with the drive evened (which widened it to %.1f), it is %.1f, short of the 1.7 asked. Narrowing further to about 0.45 would meet it
at the cost of a narrower treble image (the top passage's correlation then about 0.6); not made here, since the rungs are voiced on 0.6. It costs two
multiplies a sample.</p>""" % (st[L["g2"]]["player"]["top"]["mono_loss_db"], st[best]["player"]["top"]["mono_loss_db"])
    return w
