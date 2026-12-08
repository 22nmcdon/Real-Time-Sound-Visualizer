"""Round 14's page in words: page14.py's prose, its numbers read from the results and the diagnosis so that it cannot drift from them."""
import json, os

def words(R, D, X=None, RC=None):
    M = R.get("measures", {}); HERE = os.path.dirname(os.path.abspath(__file__)); w = {}
    keys = ("intro", "wlad", "w1", "w2", "w3", "w4", "port", "wadd", "wclk", "w15")
    if not all(k in M for k in ("growth", "neighbours", "room", "cost", "stereo")) or not D:
        for k in keys: w[k] = ""
        return w
    L = {nm: f for nm, f, _ in R["rungs"] + R["minus"]}; g = M["growth"]; gr = lambda nm, k: g[nm][k][1] - g[nm][k][0]
    nb = M["neighbours"]; rm = M["room"]; co = M["cost"]; st = M["stereo"]; bt = M["body_vs_treble"]; mp = D["map"]
    best, base = L["h3"], L["b14"]
    def dshare(hr, key, a, b, what="force"): return D["%s %s" % (hr, key)][b][what] - D["%s %s" % (hr, key)][a][what]
    c = rm["14 ceiling"]; a13, a14, p14 = rm["13 audience"], rm["14 audience"], rm["14 player"]
    XE = (X or {}).get("e", {}); AUD4 = XE.get("aud4k", {"h3": float("nan"), "b14": float("nan")})
    w["intro"] = """<div class="box judgement-box"><p><b>In short.</b></p><ul>
<li><b>1. Why a loud note stopped brightening, and a rung for it.</b> Not the map from velocity to speed (45 to 100 is %.1f times the speed, over the
research's 2.5 to 4), and not the strings (the bridge follows the hammer's force within about 2 dB above 2 kHz): the hammer itself. Round 12's hammer
is so heavy for its felt that from about 1 m/s the strings end its contact, not the felt, and its pulse stops changing shape. Lighter by register
(its felt solved so each key keeps its contact time), the share above 2 kHz grows %.1f, %.1f and %.1f dB at C3, C4 and C5 from velocity 45 to 100,
against BiVib's %.1f, %.1f and %.1f (it grew %.1f, %.1f and %.1f); the lighter hammer alone gave %.1f, %.1f and %.1f, and change 2's treble voicing takes some of C5's back. C4 reads %.1f dB at 45 and %.1f at 100 (round 13's %.1f and %.1f).</li>
<li><b>2. The worst neighbours</b> were three things, each fixed: the board's treble heard as a sum of random-sign modes (a key stood 15 to 20 dB off its
neighbours by chance), the undamped top strings rung by some keys and not others by an accident of tuning, and loudness voicing leaving the treble
uneven. At the player, C3 to B5, the steps are now %.1f dB at the median and %.1f at the 95th percentile (they were %.1f and %.1f); at the board %.1f and
%.1f; <b>at the audience %.1f and %.1f, little better</b> (%.1f and %.1f): its lows are its own point's, so voicing for the player cannot even it.</li>
<li><b>3. One studio, %.2f per cent of a core</b> (it was %.2f): its ceiling %.1f dB under the direct sound with the lid's (section F: -3 to 0) and %.1f dB
lower with the lid closed (6 or more); the floor's first dip at %.0f Hz (400 to 520); the audience's fold %.1f dB at worst (it was %.1f; the target 1,
which the tail's decorrelation over 1 kHz, itself a target, will not allow); the top passage %.2f dB in mono at the player and %.2f at the audience
(the target 1.7: short, the room's reflections most of it). <b>Worse than round 13</b>: the room's tail is cut over 5.5 kHz, so its colour fails section F (a deviation of %.1f and %.1f dB against 2); and the audience's treble is much darker (4 kHz %.1f dB against 1 kHz, round 13's %.1f).</li>
<li><b>4. The lid</b> is as it was; a proposal for later is written down below.</li></ul></div>""" % (
        mp["ratio"], gr("h3", "C3"), gr("h3", "C4"), gr("h3", "C5"), gr("bivib", "C3"), gr("bivib", "C4"), gr("bivib", "C5"), gr("b14", "C3"), gr("b14", "C4"), gr("b14", "C5"), gr("h1", "C3"), gr("h1", "C4"), gr("h1", "C5"),
        g["h3"]["C4"][0], g["h3"]["C4"][1], g["b14"]["C4"][0], g["b14"]["C4"][1],
        nb["h3 player"]["median"], nb["h3 player"]["p95"], nb["b14 player"]["median"], nb["b14 player"]["p95"], nb["h3 board"]["median"], nb["h3 board"]["p95"],
        nb["h3 audience"]["median"], nb["h3 audience"]["p95"], nb["b14 audience"]["median"], nb["b14 audience"]["p95"],
        100 * co["room14_alone"], 100 * co["room13_alone"], c["open"]["vs_direct_db"], c["open"]["abs_db"] - c["closed"]["abs_db"], a14["floor_dip_hz"],
        a14["fold_db"][0], a13["fold_db"][0], st[best]["player"]["top"]["mono_loss_db"], st[best]["audience"]["top"]["mono_loss_db"], p14["tail_colour_sd_db"], a14["tail_colour_sd_db"],
        AUD4["h3"], AUD4["b14"])
    w["wlad"] = """<p>Each rung voiced for loudness across touch at the player on its own model; the audience hears the same voicing. The best with each change
taken out under it. Matched for loudness (the middle and the lows at -29 LUFS, the rest at -23, lower if a clip would peak over -1 dBFS).</p>"""
    w["w1"] = """<p><b>The map.</b> Velocity 45 strikes at %.2f m/s and 100 at %.2f, %.1f times; the whole range runs %.2f to %.1f m/s, against the research's about
0.4 to 5. If anything it is a little wide, never short. <b>Where the brightness stops.</b> Struck at fixed speeds (so each key's level trim is the
same), C4's hammer force gains %.1f dB above 2 kHz from 0.9 to 1.8 m/s, %.1f from 1.8 to 3.5 and %.1f from 3.5 to 7; the bridge follows it (the
strings, mated in round 13, pass it on), and the player follows the bridge. Its contact shortens only from %.2f to %.2f ms over 0.9 to 3.5 m/s: a hard
blow's contact is ended by the strings' reflections, not by the felt springing back, so the pulse's shape - its steepness, which the research names
as what the treble's growth needs - stops changing. The hammer is heavy: round 12 took PASP's masses, two to three times Chaigne and Askenfelt's.
<b>Tried at C4</b> with each contact held: a steeper felt (its exponent 3 and 3.5) grew less; round 13's hysteresis grew no more; <b>a lighter head on a
softer felt</b> grew more - 0.8 of the mass 16 dB, 0.7 19, 0.6 23. <b>The rung</b>: the mass 0.89, 0.71 and 0.52 of round 12's at C3, C4 and C5
(log-linear between, held to B5, where the research hammer ends; easing in from G2, since the owner settled the bass), each key's felt solved again so
its contact at velocity 70 is round 12's (lighter14.py), the three chosen so the player's growth from 40 ms meets BiVib's. Struck at fixed speeds
the lighter hammer's force gains %.1f, %.1f and %.1f dB over the same doublings. C4's contact from velocity 35 to 110 now shortens %.2f times
(round 12's %.2f; the research about 1.5). <b>What it costs</b>: a lighter hammer on a softer felt is darker at the same speed, most at pp - the table
gives the levels, BiVib's beside them; the clips are the same figure at pp, mf and ff in three registers, with and without it, each at its own
loudness, so the touch is heard as touch.</p>""" % (
        mp["v45"], mp["v100"], mp["ratio"], mp["v1"], mp["v127"], dshare("bs1", "C4", "0.9", "1.8"), dshare("bs1", "C4", "1.8", "3.5"), dshare("bs1", "C4", "3.5", "7.0"),
        D["bs1 C4"]["0.9"]["contact_ms"], D["bs1 C4"]["3.5"]["contact_ms"], dshare("lt14", "C4", "0.9", "1.8"), dshare("lt14", "C4", "1.8", "3.5"), dshare("lt14", "C4", "3.5", "7.0"),
        M["contact_ratio_c4"]["h1"], M["contact_ratio_c4"]["b14"])
    w["w2"] = """<p><b>Which keys, and why.</b> At the board, C3 to B5, single keys stood 10 to 17 dB off both neighbours - A3, C#4, F#5, A#5 among them - and at
the player G#4 stood 30 dB over G4. Three causes, found one under another. <b>The board's treble</b>: its own output, which round 12's high band
carries to both listening points, reads every mode through a weight of random sign, and a sum of overlapping random-sign modes is Rayleigh
(Schroeder's 5.6 dB about the mean): a key whose treble is one or two partials lands on a peak or a hole. Above 2 kHz the board's waves die near the
bridge (the research's impedance falloff), and what is heard is the drive point's neighbourhood, whose modes add with one sign: its response computed
from the modes stays within 2.7 dB under and 2.8 over its smooth curve (5th and 95th percentiles, 2 to 6 kHz), where the random-sign one swings 9.6 under and 7.3 over. Each mode's mid weight crossfades to that, from
1.5 to 3 kHz, each third of an octave brought back to its old power (piano14.h's NearBridge). <b>The undamped strings</b> (the halo, G#6 to C8, round
4's) were tuned at equal temperament while the voices' partials are stretched by their stiffness, so whether a key's fourth or eighth partial fell
within a string's 2 Hz was chance: G#4's did, by 30 dB. Tuned as a tuner tunes - each octave's fundamental on the second partial of the one under
(round 6's stretch, never used until now), the undamped strings with it - they ring for every key alike. <b>The loudness voicing</b>: each key is
trimmed to sound as loud as its neighbours, and its loudness is its lows, which the board's sparse low modes make uneven; a key on a strong mode was
trimmed down 10 dB, its treble with it. Even loudness left uneven tone - what a technician evens by hardening or needling a hammer (Conklin; Boutillon
and Ege: makers remove such steps). Each key's treble is voiced: two first-order shelves over 1.2 kHz, the gain fitted at the player from C2 to C6 to
a cubic through the shares as they were (tone14.py; capped at 15 dB). <b>What is left</b>: the player is where it was fitted, so its numbers are not
evidence; the board, not fitted, went from a 95th percentile of %.1f to %.1f; the audience, not fitted, only from %.1f to %.1f - its lows reach it
through its own point's weights, a different draw of the same modes, so a key on a strong mode at the player is not on one there. Voicing for the
audience instead would trade one for the other; the research's maker voices at the bench.</p>""" % (
        nb["b14 board"]["p95"], nb["h3 board"]["p95"], nb["b14 audience"]["p95"], nb["h3 audience"]["p95"])
    tv = p14.get("tail_vs_13_db", {})
    w["w3"] = """<p>Round 13's studio, rebuilt for cost and corrected where section F found it wrong; the living room and the recital hall are dropped.
<b>The cost</b>: round 13's room took 22 powers of ten a sample for gains that never change, and three velvet sums of a hundred impulses at the full
rate. Its gains are now worked out once, its buffers read by a mask, and its tail runs at a third of the rate, low-passed at 5.5 kHz in and out (the
studio's treated walls already take the top over 3.5 kHz), the rate's losses over 2 kHz made up: %.2f per cent of a core where it was %.2f. The tail
matches round 13's within a decibel from 200 Hz to 4 kHz (%s) and is cut above, so the impulse response's early energy reads lower than round 13's
fit and the sound does not change. <b>The ceiling</b>: its level against the direct was read in round 13 from the first 0.4 ms, before the lid's own
reflection (1 to 3.5 ms at the audience), and in a window shared with a wall that arrives 0.05 ms later; read alone against the direct sound with the
lid's, it was about 4 dB over. Its send over 1 kHz is 4.5 dB lower, and the lid's room send by class is now true shelves (Bristow-Johnson's): round 13's
first-order split let a third of the band past its gain, which is why closing the lid took only 3 to 5 dB off the ceiling. Now %.1f dB against the
direct, and %.1f dB lower closed. <b>The floor</b>: fed by the lower face in antiphase (research section B), its first dip was at nought and 900 Hz;
section F's 400 to 520 Hz is the upper face's sound reflected in phase, so the floor is fed in phase over 100 Hz and in antiphase under it, its image
the upper face's (room14.py): %.0f Hz, %.1f dB. <b>The fold</b>: the lid alone folds to %.1f dB at the audience - the room's was all of it. The room's
early taps had a delay between the ears as well as a level difference; the level differences are kept, the delays gone, and the tail is shared up to
700 Hz (from 300): %.1f dB at worst (%.0f Hz), from %.1f. The rest is the tail's independence between the ears over 1 kHz, which section F asks for
(coherence %.2f, target 0.2 or less); meeting 1 dB would want about 0.45. <b>Mono</b>: the high band's side narrowed from 0.6 to 0.3 (round 13's 4):
the top passage loses %.2f dB at the player and %.2f at the audience, its correlation %.2f and %.2f. <b>A held note still settles</b>: a chord's frames
scatter %.2f dB about their decay with the room and %.2f without; nothing recirculates. <b>What it lost</b>: the tail over 5.5 kHz, 11 to 12
dB under round 13's from 4 to 8 kHz, so its colour fails section F (a deviation of %.1f dB at the player and %.1f at the audience, against 2) - the
price of the third rate; at half the rate it would reach 9 kHz for about half as much again. The top passage still loses more than 1.7 dB in mono: of
its %.2f dB at the player, the room alone takes it to %.2f without it, and the side at nought with no room to %.2f.</p>""" % (
        100 * co["room14_alone"], 100 * co["room13_alone"], ", ".join("%s Hz %+.1f" % (k, v) for k, v in tv.items()), c["open"]["vs_direct_db"], c["open"]["abs_db"] - c["closed"]["abs_db"],
        a14["floor_dip_hz"], a14["floor_dip_db"], a14["lid_fold_db"], a14["fold_db"][0], a14["fold_worst_hz"], a13["fold_db"][0], a14["tail_ic_high"],
        st[best]["player"]["top"]["mono_loss_db"], st[best]["audience"]["top"]["mono_loss_db"], st[best]["player"]["top"]["corr"], st[best]["audience"]["top"]["corr"],
        M["settle_db"]["with_room"], M["settle_db"]["without_room"], p14["tail_colour_sd_db"], a14["tail_colour_sd_db"],
        st[best]["player"]["top"]["mono_loss_db"], XE.get("mono_top", {}).get("player", {}).get("no room", {}).get("mono_loss_db", float("nan")),
        XE.get("mono_top", {}).get("player", {}).get("no room, side nought", {}).get("mono_loss_db", float("nan")))
    w["w4"] = """<p>No clips this round. <b>The proposal, for later</b>: rounds 11 to 13 found the lid's audible effect in the recordings is on the long ring
(BiVib's early decay 4.8 s open, 2.9 closed, 3.7 removed, against the model's 2.9 to 3.0 in every state, with or without a room that ends at 80 ms).
That ring is the hall's, which is the rack's Reverb. So the lid's state would set how much the piano feeds the Reverb, and with what colour: open, the
treble thrown up and out into the room, the most send; the short stick a little less; closed, the least and darkest (the cavity's lows, the top
shadowed); removed, broad and bright but without the lid's upward throw. Table E's room sends by class are the start for its colour, and BiVib's
decay ratios the measure. It would act on the loop as a send level, which the rack already has, rather than as a new effect.</p>"""
    w["port"] = """<p>What the port into the core with the voice editor would need from this round:</p><ul>
<li><b>The hammer table by key</b> (K, exponent, mass, strike point; tables/hr_lt14.txt) and the solve that keeps each key's contact time when the mass
moves (lighter14.py): an editor that moves a hammer's mass must solve its felt again, or the contacts drift.</li>
<li><b>The board's near-bridge weights</b> are worked out once from the modes (a 48th-octave response sum, twice): at start-up, not per block.</li>
<li><b>The stretched tuning</b> is a per-key offset in cents (round 6's stretchCents) on the voices and on the undamped strings alike; one without the other
brings the accidents back.</li>
<li><b>The halo's denormals</b>: a muted undamped string's fade weight falls into the denormal numbers about 3 s after it is muted; this round flushes
it every 64 samples (it cost 2 to 5 per cent of a core with the keyboard stretched). Round 5's halo, in the base, has the same latent cost.</li>
<li><b>The key's treble voicing</b> is a table by key (tables/tone_t14.txt) and two one-pole states a voice: cheap, and the natural place for a voice
editor's brightness by key.</li>
<li><b>The room</b> runs part at a third of the rate: a block size divisible by three keeps its phase simple. Its tail's velvet sequences are made once
from a seed, its gains once: nothing allocates in a block.</li></ul>"""
    RC = RC or {}; a1 = RC.get("a1", {}); c = RC.get("c", {}); dd = RC.get("d", {}); X = X or {}
    if a1 and c.get("bivib_steps") and dd and X.get("a2"):
        sp = lambda k, v: a1[k]["speed"][str(v)]; gg = lambda k, w_: a1[k]["growth_45_100"][w_]
        a2 = X["a2"]; f = lambda k, s_: a2[k][s_]["force"]
        ph = X.get("a3", {}); phm = max(abs(v["with"] - v["without"]) for v in ph.values()) if ph else float("nan")
        bb = X.get("b", {}); bands = [r["band_hz"] for rs in bb.values() for r in rs]
        def band(k, b_): return dd[k][b_]
        w["wadd"] = """<p><b>A. Velocity, with the Disklavier's curve taken out.</b> Matched on loudness - each of BiVib's ten velocities given the speed at which the
model's peak has grown from velocity 67 as BiVib's has - velocity 45 lands at %.2f to %.2f m/s and 100 at %.2f to %.2f across C3, C4 and C5: the base's
own map (0.81 and 3.45) to within a few tenths. <b>So it was not the map.</b> At those speeds round 13's hammer still brightens %.1f, %.1f and %.1f dB
from 45 to 100 where BiVib does %.1f, %.1f and %.1f: the gap stays, so it was in the hammer and strings, which the diagnosis above found it was (the
lighter hammer: %.1f, %.1f and %.1f; both on the best's other changes, whose treble voicing was fitted
with the lighter hammer, which is why C5 reads so low with round 13's). Goebl, Bresin and Galembo's measured curve of MIDI velocity against hammer speed was not reached in this
session, so it is not the check here; loudness is. <b>Past the map</b>: struck at 4 and 5 m/s the hammer's force still brightens, %.1f and %.1f dB over
3.5 m/s's (round 13's hammer), and the bridge and the player follow it - nothing downstream caps it: the bench's high band and its occlusion and the
strings' loss filters are linear and cannot cap a growth, only shift it. The whole model at 96 kHz (twice the contact's rate and more) reads the
force within %.1f dB of 48 kHz at every speed: not the contact's sampling. <b>The phantoms</b> move the share above 2 kHz by %.2f dB at most, at 45 or
100.</p>
<p><b>B. The worst 5 per cent of pairs</b> (two a place, at the board, the player and the audience, round 13's and round 14's) are carried by a third
octave at 2 to 3.2 kHz in %d of %d - the partials just over 2 kHz, where a key has one or two, not above 3 kHz where the board thins. The ones near a
structure are listed: two strings to three and the occlusion's bus at C3, the darker bass's end and the lighter hammer's point at C4, its C5 point.
Most are not near one.</p>
<p><b>C. Against the recordings, C3 to B5.</b> BiVib's own neighbouring steps (at velocity 67, the bench, binaural, the room in them) run %.1f dB at
the median and <b>%.1f at the 95th percentile</b> - over the literature's 6 to 8. Round 13's best ran %.1f and %.1f; the best %.1f and %.1f, inside
BiVib's spread. Each key's growth of the share from 45 to 100: BiVib's median %.1f dB (10th to 90th %.1f to %.1f); round 13's %.1f; the best %.1f, the
%.0fth percentile of BiVib's. Each key's mono loss alone: BiVib's median %.2f dB (90th %.2f), Plath and Bader's anechoic grand at the player %.2f to %.2f
over its C's (%.2f at C6): <b>a real piano at a dummy head loses more in mono than the model does</b> (the best's median %.2f) - the literature's 1.7
for a passage is stricter than the recordings. Which to hold the model to is the owner's.</p>
<p><b>D. The lid.</b> BiVib, C1 to C8 at 45 and 100: closing the lid moves the bench's treble %+.1f, %+.1f and %+.1f dB at 2, 4 and 8 kHz; the model
%+.1f, %+.1f and %+.1f - near it. Removing it moves BiVib's %+.1f, %+.1f and %+.1f, with %+.1f at 1 kHz and %+.1f at 3.2 kHz; the model's barely moves
(%+.1f, %+.1f and %+.1f): <b>the removed lid is under-modelled</b>, not accurately quiet.</p>
<p><b>E. The misses, part by part.</b> The top passage's mono loss is mostly the room's reflections (see 3). The player's treble against the
audience's: round 12 read -3.9 dB at 4 kHz; round 13's best reads %+.1f and the best %+.1f, because the audience's treble has darkened far more
than the player's (the table) - it is not the player's body cut: taking the occlusion or the player's high band's 6 dB away makes the player
brighter still.</p>""" % (
            min(sp(k, 45) for k in a1 if k.endswith("bs1")), max(sp(k, 45) for k in a1 if k.endswith("bs1")), min(sp(k, 100) for k in a1 if k.endswith("bs1")), max(sp(k, 100) for k in a1 if k.endswith("bs1")),
            gg("C3 bs1", "model"), gg("C4 bs1", "model"), gg("C5 bs1", "model"), gg("C3 bs1", "bivib"), gg("C4 bs1", "bivib"), gg("C5 bs1", "bivib"),
            gg("C3 lt14", "model"), gg("C4 lt14", "model"), gg("C5 lt14", "model"),
            f("bs1 48000", "4.0") - f("bs1 48000", "3.5"), f("bs1 48000", "5.0") - f("bs1 48000", "3.5"),
            max(abs(a2[h + " 96000"][x]["force"] - a2[h + " 48000"][x]["force"]) for h in ("bs1", "lt14") for x in a2["bs1 48000"]), phm,
            sum(1 for x in bands if 1900 < x < 3300), len(bands),
            c["bivib_steps"]["50"], c["bivib_steps"]["95"], c["b14"]["steps"]["50"], c["b14"]["steps"]["95"], c["h3"]["steps"]["50"], c["h3"]["steps"]["95"],
            c["bivib_growth"]["50"], c["bivib_growth"]["10"], c["bivib_growth"]["90"], c["b14"]["growth"]["50"], c["h3"]["growth"]["50"], c["h3"]["rank_in_bivib"]["growth_median"],
            c["bivib_mono"]["50"], c["bivib_mono"]["90"], min(v["mono_loss"] for k, v in c["plath"].items() if not k.startswith("C6")), max(v["mono_loss"] for k, v in c["plath"].items() if not k.startswith("C6")),
            c["plath"]["C6 0"]["mono_loss"], c["h3"]["mono"]["50"],
            band("bivib closed-open", "2000"), band("bivib closed-open", "4000"), band("bivib closed-open", "8000"), band("model closed-open", "2000"), band("model closed-open", "4000"), band("model closed-open", "8000"),
            band("bivib removed-open", "2000"), band("bivib removed-open", "4000"), band("bivib removed-open", "8000"), band("bivib removed-open", "1000"), band("bivib removed-open", "3175"),
            band("model removed-open", "2000"), band("model removed-open", "4000"), band("model removed-open", "8000"),
            X["e"]["player_vs_audience"]["round 13's best"]["4000"], X["e"]["player_vs_audience"]["the best"]["4000"])
    else:
        w["wadd"] = ""
    w["wclk"] = """<p><b>Two candidates at the best, in the top passage</b>, both at 3.625 s: a fortissimo chord of C7, E7, G7 and C8 at velocity 110, 6.7e-4 and
9.4e-4 RMS over 15 kHz in a millisecond - under the core's floor of 1e-3. They come only with the keyboard stretched and the board heard near the bridge
together (either alone, none), and round 13's room hid them in its tail. The count's test of a bright start reads the power near the notes'
harmonics at their equal-tempered pitch; these notes' partials over 15 kHz stand 600 Hz to 6 kHz from those (their stiffness, and the stretch's 11 to 33
cents), so it cannot tell a bright start from a click here. For your ear: the last chord of the top passage at the player.</p>"""
    w["w15"] = """<p>What round 14 bears on the pedal and polyphony: <b>the halo is the sympathetic bank's seed</b>, and it must be tuned as the voices are (the
stretch, this round), or a shared bank rings some keys and not their neighbours; its muted strings' weights must be flushed of denormals (this round's
flush); <b>a voice costs %.2f per cent of a core</b> on this machine (sixteen held), so a pedalled passage's budget is mostly the voices, and the room
is %.1f per cent once, not per voice; <b>the lighter hammer</b> changes a soft note's spectrum most, which is where a half-pedal's sympathetic ring is
heard; and <b>the near-bridge board</b> is computed once at start-up, so it does not move with the pedal.</p>""" % (
        100 * co["base_per_voice"], 100 * co["room14_alone"])
    return w
