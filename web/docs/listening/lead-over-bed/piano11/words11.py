"""Round 11's page in words: page11.py's prose, its numbers read from results11.json so that it cannot drift from them."""

def words(R):
    M = R["measures"]; ks = M["knock_share"]; ds = M["dry_switch"]; oc = M["open_minus_closed_aud"]; co = M["correlation"]; cb = M["comb"]
    ev = M["evenness"]; st = M["stereo"]; cost = M["cost"]; BEST = R["models"]["BEST"]; D1 = R["models"]["D1"]
    g = lambda d, f: d[str(f)] if str(f) in d else d[f]
    mid = lambda m: [ks[m]["%d-%d" % (k, v)] for k in (48, 57, 60, 64) for v in (35, 70, 110)]
    w = {}
    w["intro"] = """<div class="box judgement-box"><p><b>In short.</b></p><ul>
<li><b>The knock is loud in the middle, measured:</b> in the first 40 ms of a note from C3 to E4 it carries %.0f to %.0f dB of the whole, against %.0f
at C2. At -6 dB it carries %.0f to %.0f. Which level is right is your first question.</li>
<li><b>The direct path at -25 dB under the board</b> is close to inaudible, as you found in round 10: switched off and on, the phrase's bands move
by %.2f dB at most to 5 kHz (the research's limit is 0.2). Above 8 kHz the board has no modes and the direct path is all there is, so there it shows.</li>
<li><b>The board's radiation after Suzuki and Giordano</b> raises its highs a long way (the base's board fell about 7 dB an octave from 300 Hz).</li>
<li><b>Three listening points</b> from two virtual microphones each, the board's modes heard at each by a Rayleigh integral: the close pair's
channels correlate %.2f at 250 Hz and %.2f at 500 (DPA: 0.40 at 50 cm), the player and the audience 0.85 to 1, a narrow image as the research has them.</li>
<li><b>The lid</b> passes the research's open-against-closed test at the audience, and its own comb stays under 2 dB at the close pair and the player.</li>
<li><b>The knock placed by key, and the key and damper noise:</b> no clicks; the knock's second board costs about %.0f per cent of a core.</li>
<li><b>The best</b> at the player: its top passage is wide, losing %.1f dB in mono (section 6).</li></ul></div>""" % (
        max(mid("r11")), min(mid("r11")), ks["r11"]["36-70"], max(mid("r11+kn=-6")), min(mid("r11+kn=-6")), ds["mono"]["to_5k"],
        g(co["close"], 250), g(co["close"], 500), 100 * cost["r11+kn=-6+kp"], st[BEST]["top"]["mono_loss_db"])
    w["w0"] = """<p>The knock - the hammer's blow through the keybed and frame, its own small board and the frame's bank - is at its first level up to
C4 and tapers above. Cut here by 3, 6 and 9 dB from A0, the taper taking over wherever it is already lower, so the knock never rises across the
keyboard (at -6 it is flat to about D#6). <b>Measured</b> (the table): the knock's energy against the whole note's in the first 40 ms, a note alone.
From C3 to E4 it is within %.0f to %.0f dB of the whole note: the attack there is nearly as much knock as string. The research names the knock among
what gives a synthesis away (Fletcher's jury heard "the noise of the piano hammer striking the string", and preferred the real tones with it at G2
and G3) but gives no level for it, and Askenfelt's precursor (20 to 25 ms, with a keybed thud) is a duration, not a share; <b>no published figure for
the knock's share of the attack was found</b>, so the owner's ear is the measure. The middle runs at pp, mf and ff, and the phrase, at each level:</p>""" % (
        max(mid("r11")), min(mid("r11")))
    w["w1"] = """<p>The research: the strings' own sound is negligible, at most -20 dB under the board in the most favourable case, and the path should
be a tap 25 to 30 dB down, high-passed near 500 Hz. Ours sat %.1f dB over the board in a held treble note; it is now %.1f dB on its old level (25
under the board there), high-passed at 500 Hz, and the board made up by %.2f dB to keep the phrase as loud - nothing, since the phrase is the board's.
<b>The research's test:</b> switching the path should move no third of an octave by more than 0.2 dB. In mono the largest move to 5 kHz is %.2f dB
(0.20 at 2 kHz, 0.26 at 5 kHz), but at 8 and 10 kHz %.1f dB: the board's 256 modes stop at 10 kHz, so up there the direct path is the instrument.
At the listening points the moves to 5 kHz are %.2f (close), %.2f (player) and %.2f (audience): each hears the board through its own weights, with
thin bands where the modes cancel at that place. You heard no difference in round 10; expect none here.</p>""" % (
        -M["base_board_share_db"], float(D1.split("dry=")[1].split("+")[0]), float(D1.split("bd=")[1].split("+")[0]), ds["mono"]["to_5k"],
        ds["mono"]["all"], ds["+mic=close"]["to_5k"], ds["+mic=player"]["to_5k"], ds["+mic=aud"]["to_5k"])
    w["w2"] = """<p>The base's board, from the strings' force to the sound, fell about 7 dB an octave from 300 Hz (round 10). The research: Suzuki found the
board radiates "fairly efficiently" from 100 Hz to 1 kHz and "very efficiently above 1.4 kHz", Giordano that p / v_b is largest near 1 kHz and falls
above about 5 kHz. Each third of an octave is set to that shape: level from 150 Hz to 1 kHz, up 2 dB by 1.4 kHz, level to 5 kHz, falling 6 dB an
octave above; under 150 Hz the base's radiation weighting stays. It raises the board's highs a long way - the board alone renders about 10 dB louder overall, most of it above 1 kHz - so the
whole instrument is much brighter (the clips are matched for loudness), re-voiced. Heard alone it is section 6's 2; with the direct path demoted it is
the best's treble.</p>"""
    w["w3"] = """<p>Board4's stereo was a random sign per mode for the side. Here each listening point is two microphones, and each of the board's
modes is heard at each by the Rayleigh integral over the board (round 9's plate shapes, over the whole board), so the two channels differ by where
they are, and their correlation falls with frequency by itself. <b>Close pair:</b> two omnis 25 cm up, 50 cm apart; <b>player:</b> two ears 18 cm
apart, 55 cm up over the keyboard; <b>audience:</b> a pair 30 cm apart, 4 m out on the lid's side and 2.5 m up. Geometry, not measurement. Each
point is re-voiced, and scaled so its mono sum carries the base's power. <b>DPA's figure</b> for a close pair 50 cm apart along a string is a
correlation of 0.40: the close pair reads %.2f at 250 Hz and %.2f at 500 on a held chord, and climbs over 0.9 above 1 kHz, where the base's direct path,
the same in both channels, still dominates the treble (with it demoted, in the best, the treble decorrelates). The player and the audience read 0.85
to 1: a narrow image, as the research has them. <b>The mono fold:</b> the close pair loses %.2f dB in mono on the phrase (the base %.2f), the player
%.2f and the audience %.2f.</p>""" % (
        g(co["close"], 250), g(co["close"], 500), st["r11+mic=close+vt=mclose"]["phrase"]["mono_loss_db"], st["r11"]["phrase"]["mono_loss_db"],
        st["r11+mic=player+vt=mplayer"]["phrase"]["mono_loss_db"], st["r11+mic=aud+vt=maud"]["phrase"]["mono_loss_db"])
    w["w4"] = """<p>Round 7's lid, rim and floor taps go; in their place the research's: one lid tap spread over three sub-taps 0.6 ms apart (a wide
reflector's shallow comb), high-passed, and the board's underside by way of the floor, in antiphase and low-passed. By listening point (geometry and
assumption, as the research says of its own table): at the close pair and the player the lid is weak (-14 and -16 dB, 4.5 and 2.5 ms); at the audience
the rim shadows the direct sound above 300 Hz by 8 dB and the lid is the main path (-2 dB, 2.5 ms, a second-order high pass at 300 Hz for the
diffraction under it). Closed: no lid, the cavity's lows up (4, 3 and 1.5 dB) and the highs down. <b>The research's test</b> at the audience, open minus
closed by octave: %s; within 1.5 dB under 250 Hz and at least 3 down at 2 to 4 kHz, it passes. <b>The comb</b> (the lid against the same path
without it): the ripple on a held chord is %.1f dB in mono, %.1f at the close pair and %.1f at the player, under the research's 2; at the audience %.1f,
where the lid meets the shadowed direct sound. A first pass, with the lid at -9 dB and the audience's lid level with the direct sound, combed by 4 to 6
dB and moved single keys by up to 6.7: a few partials meeting a comb's peaks or notches. The lid's own effect on each key's loudness is now %.2f dB
RMS in mono (%.2f at the audience).</p>""" % (
        ", ".join("%s Hz %+.1f" % (k, v) for k, v in oc.items()), cb["mono"]["ripple_db"], cb["+mic=close"]["ripple_db"], cb["+mic=player"]["ripple_db"],
        cb["+mic=aud"]["ripple_db"], cb["mono"]["keys_rms_db"], cb["+mic=aud"]["keys_rms_db"])
    w["w5"] = """<p>Listeners place a note by its knock and key noise, not its sustained tone (Fontana et al.: notes located by key noise alone). The
knock, at -6 dB as asked (pending your answer to question 1), now goes through two knock boards, placed by key at the player: up to 3 dB between
the channels and the far one up to 0.4 ms late, bass to the left. And the key and damper noise is round 7's - the key bottoming and the damper
returning, timed by touch, at a quarter of round 2's level - so it is the switch you asked about in round 7. The pedalled passage has a chord under
the pedal, released, short notes and another chord let go: the releases Fletcher's jury heard. No clicks in any of them. The second knock board costs
about %.0f per cent of a core.</p>""" % (100 * cost["r11+kn=-6+kp"])
    B = R["bass11"]; bm = B["bass"]; mu = B["muffle"]; BV = [m for m, _, _ in B["variants"]]; bj = R["bass11_fit"]
    pt = lambda m, k: "%d and %d" % (bm[m]["partials"]["%d-pp" % k], bm[m]["partials"]["%d-ff" % k])
    w["w0b"] = """<p>You heard 6R's bass as perhaps a little too bright. Not a filter: the hammer is fitted again to a darker target. Russell and
Rossing's f_max at 1 and 4 m/s (their a v^b, the target 6R was fitted to) is scaled down at and under C2, easing back to theirs by C4, and each key's
felt solved again as before (the power law, Stulov's masses), so pp and ff darken together and the felt's own law makes the onset. The measure is
the bass's brightness: the energy above 1 kHz in a note's first 300 ms against all of it, at A0, C1, E1 and C2, at 0.5 and 5 m/s, the mean in dB.
6R reads %.1f dB and round 10's base, the old felt, %.1f. <b>A third of the way back</b> (%.1f dB) is f_max times %.2f; <b>two thirds</b> (%.1f dB)
times %.2f; each re-voiced across touch. At A0 the partials within 40 dB, pp and ff, go from %s (6R) to %s and %s; the old felt had %s.
<b>Both steps are softer than the published spread:</b> the darkest maker in Stulov's four is 2.7 times softer than the stiffest at one key, which
at the bass's p is f_max times %.2f, and that moves the brightness only %.0f per cent of the way back (Russell and Rossing's unvoiced soft hammers are
lower still, by an amount they do not give). So a third darker is a soft but plausible voicing, and two thirds darker a hammer softer than any
measured. The middle register keeps its brightness within %.1f dB at any touch in either step (section 0c), so the bass darkens without the middle
going muffled.</p>""" % (
        bm["r11"]["brightness_db"], bm["old"]["brightness_db"], bm[BV[1]]["brightness_db"], bj["steps"]["bs1"]["scale"], bm[BV[2]]["brightness_db"],
        bj["steps"]["bs2"]["scale"], pt("r11", 21), pt(BV[1], 21), pt(BV[2], 21), pt("old", 21), bj["makers"]["scale"], 100 * bj["makers"]["fraction"],
        max(abs(mu[m][t]["above_2k_db"] - mu["r11"][t]["above_2k_db"]) for m in BV[1:] for t in ("pp", "mf", "ff")))
    d = {t: mu["1b"][t]["above_2k_db"] - mu["1"][t]["above_2k_db"] for t in ("pp", "mf", "ff")}
    w["wmu"] = """<p>You heard round 10's 1 as almost muffled and 1b as very pure, and the evenness measure called them alike: it reads each key's
loudness, and the two were voiced to the same loudness. What it could not see is brightness. In the middle register, each key alone over its first
300 ms, 1 has %.0f dB less of its energy above 2 kHz than 1b at pp, %.0f at mf and %.0f at ff, and its centroid sits at %.0f, %.0f and %.0f Hz against
1b's %.0f, %.0f and %.0f. 1's felt is round 2's, fitted to a 4 ms contact time and 2 to 3 times too soft (round 10's correction); its top end is lost
most at soft touches, where a voiced hammer is meant to be darkest but not dull. <b>So this is now a check every change is read on</b>: the share
above 2 kHz and the centroid in the middle at pp, mf and ff, beside the evenness. The base reads as 1b (it is 1b's hammer), and the two bass steps
below it within a dB.</p>""" % (d["pp"], d["mf"], d["ff"], mu["1"]["pp"]["centroid_hz"], mu["1"]["mf"]["centroid_hz"], mu["1"]["ff"]["centroid_hz"],
        mu["1b"]["pp"]["centroid_hz"], mu["1b"]["mf"]["centroid_hz"], mu["1b"]["ff"]["centroid_hz"])
    T = R["thump11"]; tp = T["parts"]; tl = T["levels"]; ak = T["askenfelt"]; TM = T["muffle"]; TE = T["evenness"]; ev = M["evenness"]
    akr = lambda m: [x["db"] for x in ak[m].values()]
    w["wup"] = """<div class="box judgement-box"><p><b>The update, 8 Dec</b>, after your first hearing of round 11 and of round 10 again. Not round 12:
the same page, three things added and one checked.</p><ul>
<li><b>The thump after every key is our knock</b> (section 0a). What you were asking to reduce was the thump, and in this model that is
what we called the knock: the hammer's blow reaching the board through the keybed and frame, a low tap at 91 Hz. A real piano's is about 40 dB
under the strings' partials (Askenfelt); ours is %.0f to %.0f, too loud and not only too often, and the same tap on every key, which a slow run lays
bare. Round 11's -9 dB still left it %.0f to %.0f under. A ladder: as now, halved, at Askenfelt's level, -20 dB (your second ask), gone. What you may have meant by the knock
- a click as a key bottoms and the damper's soft landing - is the key and damper noise, which section 0a2 lets you hear at last.</li>
<li><b>The bass a third darker</b> (0b, your choice) is the base for every clip of the update.</li>
<li><b>What 1b changed that the evenness measure missed</b> (0c): brightness. 1 has %.0f dB less above 2 kHz in the middle at pp. Now a check.</li>
<li><b>The ladder</b>: the changes heard one on top of another, base to the best, and the best with each taken out, as you asked, with
the knock at Askenfelt's level throughout (round 11's -6 dB was aimed at the wrong sound, and the knock is back on its round 10 law, only lower).</li>
<li><b>Checked: the base is already 1b's.</b> Round 10's 6R, round 11's base, carries 1b's hammer (the research hammer, each felt set at pp and ff)
and its voicing across touch, refitted at rank 24; on the brightness check it reads as 1b to a tenth of a dB at every touch (0c). So section 0
and the best did not need rendering again. The best's 3.5 dB step at 64 is between B7 and C8 (key noise and the top hammer, between the
voicing's touches), not the middle, whose worst step there is %.1f dB.</li>
<li><b>Round 11 as first sent</b> follows the update, from section 0, unchanged: its single changes over the old base are kept for their measures.</li></ul></div>""" % (
        min(akr("r11")), max(akr("r11")), min(akr("r11+kn=-9")), max(akr("r11+kn=-9")),
        R["bass11"]["muffle"]["1b"]["pp"]["above_2k_db"] - R["bass11"]["muffle"]["1"]["pp"]["above_2k_db"], ev[BEST]["64"]["middle_max_db"])
    w["wth"] = """<p>You heard a thump after every key, loud in the middle runs, and the knock's cut did not touch it. <b>How it was found:</b> the middle
run at mf, its notes held 0.2 s so each release lands 250 ms before the next strike, rendered with each part alone or taken out (the first table).
A3 to E4 all have their fundamentals over 200 Hz, so under 150 Hz in the 100 ms after a strike is none of their partials. In the base that band
carries %.1f dB of everything in those 100 ms; 100 ms later, held, %.1f; after a release %.1f. Take the knock out and the strike's band falls by
%.0f dB, to the held note's; take the board's modes under 150 Hz out instead and it does not move (they carry the held note's and the release's,
quietly). The knock alone is %.1f dB of its own band. The strings' direct path, the halo and round 7's key noise add nothing there. <b>So the
thump is the knock</b>, and the releases are not it.</p>
<p><b>Too much, or just too often?</b> Too much. Askenfelt (1993) measured the structure-borne knock at the bridge about 40 dB below the string
partials, with keybed and board resonances at 95, 100 and 330 Hz. On his scale (the second table: the partials' spectral peak over the knock's, a
note's first 100 ms) ours is %.0f to %.0f dB under, so %.0f to %.0f dB too loud, worst at C3, C4 and E4. It is also the same tap on every key - one
knock board, its peak at %.0f Hz on all of them, ringing 20 dB down in %.0f ms - and a slow chromatic run puts it bare after every note, where a
phrase's overlapping notes cover it: too often in this test as well, but the level is the fault. Round 11's -9 dB moved it to %.0f to %.0f under,
still short of 40 on most keys, which is why it seemed untouched; at -15 dB it is %.0f to %.0f. <b>The ladder</b>, under the two tables, on the new base (the bass a
third darker), the middle run and the phrase:</p>""" % (tp["r11"]["onset_db"], tp["r11"]["held_db"], tp["r11"]["release_db"], tp["r11"]["onset_abs_db"] - tp["r11+kn=-300"]["onset_abs_db"],
        tp["r11+solo=knock"]["onset_db"], min(akr("r11")), max(akr("r11")), 40 - max(akr("r11")), 40 - min(akr("r11")), ak["r11"]["60-70"]["knock_hz"], T["ring_ms"]["20"],
        min(akr("r11+kn=-9")), max(akr("r11+kn=-9")), min(akr("r11+kn=-15")), max(akr("r11+kn=-15")))
    kp = T.get("key_parts", {}); KL = [m for m, _ in T.get("key_labels", [])]
    w["wkey"] = """<p>You did not hear the knock placed by key or the key noise in round 11. The first was the thump, cut by 6 dB and spread
over two boards, so of course; the second, round 7's key bottoming and damper landing at a quarter of round 2's level, sat under a thump 6 to 16
dB too loud. Here they are with the thump at Askenfelt's level: the knock alone, then placed by key (up to 3 dB and 0.4 ms between the ears), then
the key and damper noise, then that noise 6 dB louder, so you can hear what the switch does.%s</p>""" % (
        (" Under 150 Hz after a strike the four read %.1f, %.1f, %.1f and %.1f dB of the whole: the key noise is a click and a soft landing, mostly above "
         "the thump's band." % tuple(kp[m]["onset_db"] for m in KL)) if KL else "")
    import json as _j, os as _o
    TD = _j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "thump11d.json")))
    a20 = [x["db"] for x in TD["askenfelt_20"].values()]
    w["wth"] += """<p><b>-20 dB, which you asked to try:</b> %.0f to %.0f dB under the partials on Askenfelt's scale, so <b>below his bridge figure of
about 40</b>. He measured at the bridge and says the radiated sound gets more thump than the bridge does, from the rim and keybed, so the research
would put a radiated knock louder than his figure, not quieter: at -20 your ear is choosing against it. That may be right for this piano and this
listening point - his is one note on one Steinway C - but the page should say so. It is in the ladder between -15 and gone.</p>""" % (min(a20), max(a20))
    kd = TD["key"]; KD = [m for m, _ in TD["key_labels"]]
    w["wkey2"] = """<p>You did not really notice the key noise at -15 either. So once more, at the thump of -20: off, as now, 6 and 12 dB louder.
What it adds to a note's first 100 ms in the middle run is %.1f, %.1f and %.1f dB against the note, and <b>none of them trips the core's click
rule</b>, even at +12, in the middle run or the phrase: at +12 it is a noise 12 dB under the note's onset, not a click of its own. Whether that is
heard as a key and a damper, or as nothing, is the ear's: if even +12 cannot be told from off, the recommendation is to leave the key noise out of
the default and keep it as a switch for later, as round 7 first asked.</p>""" % tuple(kd[m]["onset_db"] for m in KD[1:])
    up = [r for r in T.get("ladder", []) if not r[0].startswith("y")]
    w["wlad"] = """<p>You found most single changes hard or impossible to tell from the base, and the best drastically different: they add up. So here
they are one on top of another, each rung voiced on its own model: the new base (the bass a third darker, the knock at Askenfelt's level), then
the direct path demoted, then the board's radiation, then heard at the player, then the lid open (as round 11 had it: the lid waits for its
research), then the knock placed by key, then the key and damper noise, which is the best. Under them, the best with
each change taken out (and re-voiced), so that what each brings can be heard where it matters, in the whole. Each change keeps its measures in
sections 1 to 7. The table reads every rung on the brightness check and the evenness: from the base to the best the middle's share above 2 kHz at
mf goes from %s.</p>""" % ("%.1f to %.1f dB" % (TM[up[0][1]]["mf"]["above_2k_db"], TM[up[-1][1]]["mf"]["above_2k_db"]) if len(up) > 1 else "(rendering)")
    L = {nm: full for nm, full, _ in T.get("ladder", [])}
    if all(k in L for k in ("n2", "n3", "y3")):
        g = lambda nm, t: TM[L[nm]][t]["above_2k_db"]
        w["wlad"] += """<p><b>The brightness check found something on the ladder</b>, which is what it is for. Heard at the player (3b) the middle
loses %.0f, %.0f and %.0f dB above 2 kHz at pp, mf and ff against the rung before it, and the best is %.0f dB darker there at mf than the base; the
best without the player is %.0f dB brighter than the best. That is more than 1 lost against 1b. The player's ears sit 55 cm over the keyboard,
off the board's edge, and the Rayleigh integral that places them hears the board's short waves cancel there; each point keeps the base's power, so
what it loses above 2 kHz goes to the lows. The research has the player hearing "mids dominate, highs reduced", so the direction is right; the
amount was never measured against anything, and you chose the player. Nothing is changed for it this round: it is a question for the port's
editor, where you will place the microphones, and a check for round 12.</p>""" % (g("n2", "pp") - g("n3", "pp"), g("n2", "mf") - g("n3", "mf"), g("n2", "ff") - g("n3", "ff"),
            g("n0", "mf") - g("n6", "mf"), g("y3", "mf") - g("n6", "mf"))
    LR = _j.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "lidrec11.json")))
    pl = lambda k: sum(LR["plath"]["%s %d" % (k, t)]["bright"][0] for t in (0, 1)) / 2
    w["wrec"] = """<p>Read to measure and never kept: no recording, excerpt, impulse response or curve from them is in this repository or
the instrument (the owner's rule); only these numbers. <b>BiVib</b> (S. Papetti, F. Avanzini and F. Fontana, Zenodo 2573232, CC BY-NC-SA
4.0): a Yamaha Disklavier grand at a KEMAR dummy head in the pianist's seat, in a room, lid open, closed and removed; only the C keys at
velocities 45 and 100 were fetched, six of the archive's seventeen blocks by HTTP range. <b>Plath, Bader et al.</b> (ISMA 2019, Zenodo
3271370, CC BY 4.0): a concert grand at a dummy head in the player's position in an anechoic room, one firm strike a key. Cambridge-MT's
multitrack sits behind a challenge for automated clients and was not fetched.</p>
<p><b>The treble at the bench.</b> A firm strike puts %.0f, %.0f and %.0f dB of a note's first 300 ms above 2 kHz at C3, C4 and C5 at the
anechoic player, and BiVib's lid open %.0f, %.0f and %.0f at velocity 100; the model's best, at its player, puts %.0f, %.0f and %.0f there.
Both dummy heads' ear canals lift 2 to 5 kHz by 10 to 15 dB, which the model's points do not have, so the recordings read high by up to
that: even so <b>the model's player is 15 to 30 dB too dark</b> in the middle, as the player research judged (10 to 15 dB too much
loss). The model's base, with no listening point, is nearer at velocity 45 but its brightness grows far less with touch than the
recordings' (BiVib's C4 gains %.0f dB from 45 to 100; the model's base %.0f).</p>
<p><b>The lid at the bench</b> (the research's test: 1 to 3 dB): closed or removed against open moves the treble third octaves by up
to about 4 dB, and mostly 1 to 3, in the second table. <b>The early decay at the bench is shorter with the lid closed</b>, not longer:
C4 decays to -10 dB in about %.1f s closed against %.1f open at velocity 100 (times six); the closed lid's tail the research expected is
not what the bench hears as decay, which the rebuilt lid will have to answer to.</p>""" % (
        pl("C3"), pl("C4"), pl("C5"), LR["bright"]["open C3 100_110"][0], LR["bright"]["open C4 100_110"][0], LR["bright"]["open C5 100_110"][0],
        LR["model"]["the best"]["C3 100_110"][0], LR["model"]["the best"]["C4 100_110"][0], LR["model"]["the best"]["C5 100_110"][0],
        LR["bright"]["open C4 100_110"][0] - LR["bright"]["open C4 45_55"][0],
        LR["model"]["the model's base"]["C4 100_110"][0] - LR["model"]["the model's base"]["C4 45_55"][0],
        LR["edt"]["closed C4 100_110"]["all"], LR["edt"]["open C4 100_110"]["all"])
    w["wclk"] = """<p>None survives the core's rule for a click that is not a note's, in any variant (the top passage's raw counts are its treble strikes,
as before).</p>"""
    w["best"] = ""
    return w
