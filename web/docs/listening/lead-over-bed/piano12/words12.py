"""Round 12's page in words: page12.py's prose, its numbers read from the results so that it cannot drift from them."""
import json, os

def words(R, DG, LR):
    M = R.get("measures", {}); HERE = os.path.dirname(os.path.abspath(__file__))
    fit = json.load(open(os.path.join(HERE, "lidfit12.json")))
    dg = DG["grid_4cm"]; fine = DG["grid_1.5cm"]; hi = [b for b in fine if float(b) >= 1500]   # the finer grid over 1.5 kHz (the 4 cm one aliases over 4.3 kHz)
    pdi = [-fine[b]["player_di_db"] for b in hi]
    pl = lambda k: sum(LR["plath"]["%s %d" % (k, t)]["bright"][0] for t in (0, 1)) / 2
    w = {}
    pa = M.get("player_vs_audience", {}); h3 = pa.get("h3")
    inside = lambda v, a, b: -b <= v <= -a
    win = (" At the best, player minus audience reads %+.1f at 2 kHz, %+.1f at 4 kHz and %+.1f at 8 kHz: %s." % (h3["2000"], h3["4000"], h3["8000"],
           ", ".join("%s kHz %s" % (k, "inside the research's window" if inside(h3[b], lo, up) else "%.1f dB short of it" % min(abs(h3[b] + lo), abs(h3[b] + up)))
                     for k, b, lo, up in (("2", "2000", 3, 8), ("4", "4000", 5, 12), ("8", "8000", 6, 15))))) if h3 else ""
    w["intro"] = """<div class="box judgement-box"><p><b>In short.</b></p><ul>
<li><b>Why the player was dark</b> (0a): the board radiates its treble efficiently - its radiation efficiency is about one over 1.3 kHz, as the
physics says - but its 256 smooth modes beam it in narrow lobes, and the player's ears, low and off the keyboard's end, sit %.0f to %.0f dB under
the hemisphere's mean in every band from 1.6 to 10 kHz. The research's verdict, measured: the board's representation, not the bench.</li>
<li><b>The recordings agree</b> (0b): at the bench a firm strike puts %.0f dB of a middle C's first 300 ms above 2 kHz (an anechoic dummy head);
round 11's best put %.0f.</li>
<li><b>1. The high band and the player's seat:</b> over 1.2 kHz the points hear the board as a statistical radiator with a broad directivity, and
the player gets an explicit occlusion for the desk, 3 to 8 dB by register.%s</li>
<li><b>2. The lid, rebuilt</b> by point: the upper face only, a cavity of seven modes fitted to BiVib's closed minus open at the bench, image
taps for the open lid, the wedge for the short stick, the faces' cancellation when it is off.</li>
<li><b>3. The knock by key:</b> a key-bottom pulse per voice into a shared keybed bank through each key's own weights, timed by touch, the shank's
260 Hz from A4 up and a tick at every key, at the old knock's level under your -20 dB.</li></ul></div>""" % (
        min(pdi), max(pdi), pl("C4"), LR["model"]["the best"]["C4 100_110"][0], win)
    w["w0a"] = """<p>The research's first recommendation: before tuning the player, compute the board's radiated power and its on-axis response. From
round 11's 256 modes (up to %.0f Hz) and their shapes over the whole board, the Rayleigh integral with its full constant, each mode at unit
velocity (diag12.py). <b>Radiation efficiency</b> (the power radiated over the power a piston of the same mean velocity would): under -10 dB to
500 Hz, rising through 1 kHz, about +4 to +6 dB over 1.3 kHz - the board's power is right, as Suzuki and Ege and Boutillon have it. <b>Directivity</b>
(each point against the hemisphere's mean, the modes in a band weighted alike): the player's ears, 55 cm over the keyboard and off the board's
end, sit %.0f to %.0f dB under the mean in every band from 1.6 to 10 kHz (on the finer grid; most bands 8 to 17), and the on-axis point and the audience swing by 10 dB and more from band to band. Smooth
global modes over their coincidence are plane waves leaving at one angle each: a few narrow lobes and deep nulls, where a real board's
rib-localised, overlapping modes broaden the cone (Chaigne, Cotte et al.). Round 11 then scaled each band's six microphones to their mean, which
put the player under the close pair and the audience's beams and deepened it. On the 4 cm grid the weights used, the integral is coarser than half
the air's wavelength over 4.3 kHz: the last column reads the player on a 1.5 cm grid, several dB away at 6 to 10 kHz.</p>""" % (DG["f_top_hz"], min(pdi), max(pdi))
    w["w0b"] = """<p>Measured from recordings, numbers only, under the owner's rules (round 11's page has the method and the licences): BiVib's Yamaha grand
at a KEMAR in the pianist's seat in a room, and Plath and Bader's concert grand at a dummy head in the player's position in an anechoic room. A
firm strike puts %.0f, %.0f and %.0f dB of C3, C4 and C5's first 300 ms above 2 kHz at the anechoic bench. Allow the dummy heads' ear canals 10 to 15 dB
over 2 kHz and the model's best should read about -30 to -35 at C4 and velocity 100. BiVib's lid moves the bench's treble by 1 to 4 dB.</p>""" % (pl("C3"), pl("C4"), pl("C5"))
    w["wlad"] = """<p>As you asked: the base, then each change on top of the one before, each rung voiced across touch on its own model; then the best with
each change taken out, so what each brings is heard in the whole. Every change is measured in its own section, and none has a clip of its own over
the base. Matched for loudness (low notes and the middle at -29 LUFS, the rest at -23, lower if a clip would peak over -1 dBFS).</p>"""
    w["w1"] = """<p><b>The high band.</b> Over a crossover at 1.2 kHz (a fourth-order Linkwitz-Riley pair, its halves summing flat), each listening point
hears the board's own output - the power law it already had, round 11's radiation in it, its random-sign side for the stereo - in place of the
smooth modes' lobes; under it the Rayleigh weights stay. Each point has a broad directivity gain: the player's ears at their shallow elevation 6 dB
under (the top of the research's 2 to 6: at 4 dB the 4 kHz band read -2.8 against the window's -5), the others nothing, the lid then acting on the audience's. 1.2 kHz is just under the board's f_g of 1355 Hz, where the
player's directivity first falls away in diag12. <b>The player's seat:</b> an explicit shelf over 2 kHz for the desk and keyframe, -3 dB for what the
bass drives to -8 for the treble (the research's 3 to 8), weighted by how much of the board's treble each register is driving at that moment, so a
treble run is shadowed most and not by cancellation. <b>The window</b> (player against audience in front of the open lid, the research's estimate,
held to unless the recordings say otherwise) is read on the phrase as tilts against 1 kHz; the checks after it: the brightness check, evenness and
the mono fold (round 11's best lost 1.5 dB on the top passage).%s</p>""" % ((
        " <b>The mono fold gets worse</b>: the high band's stereo is the board's own random-sign side, wider than the player's two ears 18 cm apart heard "
        "it through the smooth modes, and the top passage loses %.1f dB in mono at the best against %.1f at the base. A narrower side for the high band "
        "(its correlation set from the ears' spacing) is the fix if you hear it as too wide; not made this round." % (
            [v for k, v in M["stereo"].items() if "kk=" in k and "lid12" in k and "hb=" in k][0]["top"]["mono_loss_db"], M["stereo"]["r12+vt=b12"]["top"]["mono_loss_db"]))
        if M.get("stereo") else "")
    w["w2"] = """<p>From research-lid.md, by listening point. The board's upper face is what the points hear; its lower face reaches them by the floor, in
antiphase and low-passed, and no state touches it. <b>Open:</b> the rim's shadow on the audience's direct sound, the lid's image as three taps across
the board high-passed at 130 Hz (Rindel's limit) and, where the point is outside the treble lobe, a shadow edge. <b>Short stick:</b> the image 3 dB
weaker and its highs 3 dB down, and the wedge a weak feedback comb. <b>Closed:</b> the upper face through a cavity of four lateral modes and a cross
mode (90 to 236 Hz, Q 10) and two height modes (650 and 880 Hz, Q 4), beside a leak shelf at 200 Hz: at the audience 10 dB down above and 4 up below
(DPA's), at the player near flat, since BiVib's bench hears the closed lid within about 1.5 dB over 200 Hz - the desk's opening. <b>Removed:</b> no
image, and a share of the lowest notes taken off for the faces' cancellation. The cavity's seven gains and the player's leak are fitted to BiVib's
closed minus open at the bench, the median of fourteen notes (lidfit12.py: nine numbers to a measured ratio, nothing of the recording in the model):
%.2f dB RMS against %.2f unfitted. The lateral mode at 118 Hz takes most of it; BiVib's dips at 99 and 157 Hz beside its rise at 125 cannot be made by
resonators that only add, and are left.%s</p>""" % (fit["rms_db"], fit["rms_unfitted_db"], (
        " <b>The tests</b> (the tables): closed, the cavity's tail is %.2f s at 150 Hz; the fit gave the two height modes almost nothing, so at 800 Hz the "
        "tail is the leak's own, %.3f s, and no boxy height ring was found at the bench. Closed is %+.1f LUFS at the player and %+.1f at the audience: about as loud. "
        "At the player every state moves the treble by a dB or less, inside the research's 1 to 3." % (
            M["lid"]["tail_t60_s"]["player"]["150"], M["lid"]["tail_t60_s"]["player"]["800"], M["lid"]["level_closed_minus_open_lufs"]["player"],
            M["lid"]["level_closed_minus_open_lufs"]["audience"])) if M.get("lid") else "")
    w["w3"] = """<p>From research-knock.md, in place of one knock board struck by the hammer's force - one 91 Hz tap on every key. Each voice's key meets
the keybed in a half-sine pulse, 2 ms wide at p to 0.5 ms at ff, its height the key's speed times the hammer's mass (Conklin's 11 g to 3.5 g) over
its width, timed by touch: about 20 ms after the hammer's contact at p, with it from mf. <b>Before it at f is held at with</b>: a live instrument
has no look-ahead, and 4 ms of latency to place it would cost every note. Each key has its own 1 to 2 ms of regulation. The pulse drives a shared
keybed and rim bank of twelve modes (60 to 1000 Hz: Keane's 60, Askenfelt's keybed, board and rim and the key's own) through the key's weights
sin(m pi x / L) along the keybed, the board through the key's own bridge weights, and per voice the hammer shank's 260 Hz from A4 up and a
tick - the impact's own broadband through the keyframe - at every key, more of it in the treble. <b>Two corrections, from the tests:</b> with the tick
in the treble only and the keybed's four lowest modes at full, the knock alone fell 31 dB an octave over 800 Hz and stood 20 dB higher at 100 Hz
than at 500 - a thud, where Keane's residual is flat to 800 Hz and falls 12 dB an octave over; the tick at every key and those four modes at a
tenth bring it to about -14 an octave, flat within a few dB under 400 Hz. Its level is the same at every key, and the strings mask it where they are loud. Placed by key a little wider than the tone:
up to 4 dB and 0.5 ms between the ears. <b>Its level</b>: matched to the old knock's under 150 Hz after a strike in the middle run at your -20 dB,
contribution against contribution - the whole sound with the knock less the whole sound without it, exact since the knock never reaches the
strings (kkcal12.py). A first match on the knock alone left out its path into the board, and the whole sound came out 20 dB over: the measures
caught it before you heard it.</p>"""
    VG = json.load(open(os.path.join(HERE, "velgrow12.json"))); gr = lambda st, k: VG[st][k][1] - VG[st][k][0]
    w["wvel"] = """<p>You asked to see again, after change 1, how much the treble grows from velocity 45 to 100: BiVib's bench grows %.0f, %.0f and %.0f dB above
2 kHz at C3, C4 and C5; the model at the player with change 1 grows %.0f, %.0f and %.0f. <b>The gap is still there, and change 1 does not close it</b>:
the high band carries the board's treble as it is, so it cannot add growth the board is not given. Read stage by stage (velgrow12.py), the growth is
lost <b>in the strings, not the hammer or the board</b>. The hammer's force on the string grows %.0f, %.0f and %.0f dB above 2 kHz - its power law
gives about what Russell and Rossing's f_max = a v^b implies over the model's 0.81 to 3.45 m/s - but the strings at the bridge grow only %.0f, %.0f and
%.0f, and at C5 the soft note's strings carry %.0f dB more treble than its hammer gives them, which points to something in the voice adding treble that does not
follow the touch. The board passes what it is given (%.0f, %.0f, %.0f). <b>What would fix it</b>, for round 13 if you choose: find that touch-blind
treble in the string model - the candidates are the treble's laid-on upper partials (round 3's top partials and their hardness), the strike's own
comb and the loss filter's shape at the first strike - and let the hammer's spectrum through; then voicing can set the rest. A wider map from velocity
to hammer speed would also add growth, but BiVib's Disklavier map is not published, so it is not the first thing to move.</p>""" % (
        gr("bivib_open", "C3"), gr("bivib_open", "C4"), gr("bivib_open", "C5"), gr("player_change1", "C3"), gr("player_change1", "C4"), gr("player_change1", "C5"),
        gr("hammer_force", "C3"), gr("hammer_force", "C4"), gr("hammer_force", "C5"), gr("strings", "C3"), gr("strings", "C4"), gr("strings", "C5"),
        VG["strings"]["C5"][0] - VG["hammer_force"]["C5"][0], gr("board", "C3"), gr("board", "C4"), gr("board", "C5"))
    J = lambda n: json.load(open(os.path.join(HERE, n)))
    ck, le, au, br = J("costkk12.json"), J("lidedt12.json"), J("audience12.json"), J("brightness12.json")
    g = lambda load, n, k="knock_total": 100 * ck["%s %d" % (load, n)][k]; gg = lambda load, n: 100 * ck["guarded %s %d" % (load, n)]["knock_total"]
    ed = le["edt"]; bv = le["bivib_edt"]; ln = le["level_notes"]; bl = le["bivib_level_notes"]
    edb = [ed["bench %s C4" % st]["all"] for st in ("open", "half", "closed", "removed")]; eda = [ed["audience %s C4" % st]["all"] for st in ("open", "half", "closed", "removed")]
    lvb = [ln["bench %s" % st] - ln["bench open"] for st in ("half", "closed", "removed")]; lva = [ln["audience %s" % st] - ln["audience open"] for st in ("half", "closed", "removed")]
    bt = au["body_vs_treble_db"]; li = br["linearity"]["C4"]; d4 = [b - f for b, f in zip(li["bridge_db"], li["force_db"])]
    ne = br["neighbours"]; bo = br["board"]; t = ck["tests"]
    w["wafter"] = """<p>Your answers to round 12: the treble at the player good, better than before; the lid's states hard to tell apart; the knock by key hard to
tell but better. Four things measured for your decisions, nothing changed: (a) to (c) on round 12, (d) for round 13 from your research on brightness
(<code>research-brightness.md</code>).</p>
<p><b>(a) The knock by key costs about 1 to 2 per cent of a core, once a fault is fixed.</b> As built it cost %.1f per cent with 16 voices held and %.1f with
32 voices struck every 150 ms (the tick %.1f of that), and nearly all of it was not the knock's work: each resonator, rung by a pulse, decays into
numbers under 1e-308 - a 2.2 kHz tick in about 8 ms, the keybed's 60 Hz in seconds - where the processor slows many times over. A constant 1e-30 at
their inputs (the sound within 1e-32) brings the whole knock to %.1f, %.1f and %.1f per cent at 8, 16 and 32 busy voices, and to within the timing's
noise when they are held: a little more with more voices, never in proportion. Parts, guarded: the keybed bank about 1 to 1.5, the board drive, the
shank and the tick each under 1. <b>The cheaper versions are not cheaper in kind:</b> most of the knock's low band reaches you through its drive into
the board, so without it the whole knock must rise %.0f dB to meet your -20 dB - its tick and keybed with it - and four shared board modes in its
place need %.0f dB; as built they also cost more, computing their weights every sample. Both keep Keane's slope (%.1f) and spread neighbours %.1f and
%.1f dB, inside the research's 1 to 3, where the knock as built, measured whole, spreads them only %.1f (its board part is the same at every key). So the
cheapest version that keeps the tests is the knock as built, with the guard: about 1 to 2 per cent.</p>
<p><b>(b) The lid does not reproduce the recordings' early decay.</b> At the bench, C4 at velocity 100 decays to -10 dB (times six) in %.2f, %.2f, %.2f and %.2f s
open, on the short stick, closed and removed - the same within 0.03 s - where BiVib's room gives %.1f open, %.1f closed and %.1f removed. The model has
no room: its lid changes the sound that leaves the piano, not the room's answer to it, and BiVib's open lid throws more of the piano into its room.
The cavity's 0.15 s tail at 150 Hz moves no early decay. At the audience the states differ more (%.1f to %.1f s), from the lid's image alone. <b>Levels
before matching:</b> at the bench the states are within %.1f dB of open on BiVib's own measure (BiVib: closed %+.1f, removed %+.1f), so the bench matches; at the
audience %+.1f, %+.1f and %+.1f dB for the short stick, closed and removed - the audience's clips were matched over differences of 1 to 2 dB, which is part
of why they sound alike. To hear the lid as a lid at the bench the model needs the room the lid throws sound into: a short shared reverberation,
which the lid's image feeds more when open.</p>
<p><b>(c) The audience is tinny because the high band is too strong there, and its body has a notch.</b> Neither BiVib (a dummy head at the bench) nor
Plath and Bader (at the player) recorded an audience, so the research's figures are the reference. On the phrase the audience's body (200 to 600 Hz)
stands only %.1f dB over its treble (2 to 8 kHz), the player's %.1f. Taken out in turn: <b>without the high band</b> the body stands %.1f dB over - most
of it; the high band gives the audience the board's full statistical treble at 0 dB, and the lid's image, at nearly the direct sound's level, adds
it again. <b>The 250 Hz dip</b> is the lid's image: arriving 2.1 ms after the direct sound at -2 dB, it cancels near 240 Hz, a comb notch the round 11 lid
(weaker there) did not have; closed, the leak's lows fill it. <b>A thin low-mid</b> against the treble is the same two things. <b>The room</b>: at 4 m a hall's
reverberant sound carries the body, and the model's audience is dry - its early decay %.1f s against the bench's %.1f. What I would change: the
audience's high band 6 dB under, as the player's (body over treble %.1f dB), the lid's image spread over more taps across the board's 1 to 3.5 ms so the
notch smears, and a short shared reverberation for the audience; the last is the one that makes 4 m sound like 4 m.</p>
<p><b>(d) For round 13.</b> <b>The hammer is not the fault.</b> Its force's tail already falls %.0f dB an octave at pp and %.0f at ff at C4 (steeper than
-12, pp steeper), and contact times are %.1f, %.1f and %.1f ms at C2, C4 and C7 at mf, as measured on real pianos; only C4's pp over ff, %.2f, is short
of about 1.5. <b>The linearity check finds the loss after the hammer</b>: at C2 the bridge's partials grow as the force does (within a dB; the phantom
partials add a half), but at C4 they grow less the higher the partial - %.1f dB short at the fifth, %.1f at the tenth - and taking the phantom partials,
the duplex and the knock out moves nothing. So something in the voice between the hammer's force and the bridge does not scale with the touch, and
round 13 would find it first (a probe of each string's input, the unison's three strings, the voice's own upper-partial filters by key). At C6 the
check cannot be read: the soft blow's force spectrum has zeros near the partials. <b>The board is right where the research measures it</b> - its loss
factor %.1f per cent, its modal overlap %.2f at 1 kHz - <b>and wrong from key to key</b>: the board's own output steps by %.1f dB between neighbours above 2
kHz at the median and %.1f at the 95th percentile (the research: 3 and 6 to 8), the best at the player %.1f and %.1f. With the overlap high, the steps are
not too few modes but each key's drive weights: rank 24 of the plate's per-key drive, exact at the bridge points, does not average over the bridge as a
real board's does over 1.1 kHz.</p>
<p><b>What I would put in round 13, and what each costs.</b> (1) Find the touch-blind loss at C4 (the research's first recommendation): measure only,
no cost a sample. (2) The board's drive weights over 1.1 kHz crossfaded to their mean along the bridge, flat by 3 kHz (Part B's recommended method,
in its cheap form): a change to the drive table, nothing a sample; checked against the neighbour targets, the brightness check and the window. (3)
Only if (1) leaves a gap: the felt's hysteresis (Stulov's four parameters, fitted to the contact times and the spectral limits) and a contact a
centimetre wide, a few operations a voice during the 1 to 4 ms of contact, about nothing averaged. Not (4) the hammer loop oversampled or a
finite-difference segment until (3) is shown short: the force's tail already passes. Out, under your rule: common-pole filters from measured
responses.</p>""" % (
        g("held", 16), g("busy", 32), g("busy", 32, "tick"), gg("busy", 8), gg("busy", 16), gg("busy", 32),
        t["no_board"]["kk_db"] - t["full"]["kk_db"], t["few_board_modes"]["kk_db"] - t["full"]["kk_db"], t["full"]["keane_slope_db_oct"],
        min(t["no_board"]["neighbours_rms_db"], t["few_board_modes"]["neighbours_rms_db"]), max(t["no_board"]["neighbours_rms_db"], t["few_board_modes"]["neighbours_rms_db"]), t["full"]["neighbours_rms_db"],
        *edb, bv["open C4"]["all"], bv["closed C4"]["all"], bv["removed C4"]["all"], min(eda), max(eda),
        max(abs(x) for x in lvb), bl["closed"] - bl["open"], bl["removed"] - bl["open"], *lva,
        bt["audience"]["phrase"], bt["player"]["phrase"], bt["audience, no high band"]["phrase"], au["edt_c4"]["audience"], au["edt_c4"]["bench"],
        bt["audience, its high band 6 dB under"]["phrase"],
        -br["tail_db_oct"]["C4"]["pp"], -br["tail_db_oct"]["C4"]["ff"], br["contact_ms"]["C2"]["mf"], br["contact_ms"]["C4"]["mf"], br["contact_ms"]["C7"]["mf"], br["contact_ms"]["C4"]["pp_over_ff"],
        -d4[4], -d4[9], 100 * bo["eta_median"], bo["overlap"]["1000"], ne["board_own"]["median_db"], ne["board_own"]["p95_db"], ne["best_player"]["median_db"], ne["best_player"]["p95_db"])
    return w
