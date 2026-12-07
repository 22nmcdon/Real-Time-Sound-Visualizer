"""Round 9's page in words: the prose of page9.py, with its numbers read from the results so that it cannot drift from them."""
import numpy as np

def words(R, P, M):
    v = P["validate"]; pl = v["plate"]; base = v["base"]; ev = M["evenness"]; bal = M["balance"]; sh = M["board_share"]
    BEST, PLATE = "r9+eta2+alloc+plate=24+voiced", "r9+eta2+alloc+plate=24"
    vo = np.array([R["voicing"][str(k)] for k in range(21, 109)])
    td = M["treble_decay"]; cost = M["cost"]; st = M["stereo"]
    w = {}
    w["intro"] = """<div class="box judgement-box"><p><b>In short.</b> The board is rebuilt as the research says: a loss factor of 2 per cent, its modes
spaced for an overlap of one, and each key driving it through a ribbed plate's table at rank 24. It meets the research's checks: a swing of ±%.0f dB
with frequency at a key (±%.0f at its peaks; the base's board, ±%.0f, was the "box"), the bass bridge 10 dB under the long one, neighbours' mobility
%.1f dB apart. Voiced, neighbouring keys sit %.1f dB apart at most at 80. <b>What sits behind the top notes, measured (a finding, not a target; nothing was tuned for it):</b> how each treble note's
fundamental stands against its knock runs %.1f dB rough from key to key on the plate board, against %.1f on round 8's regions and %.1f on the base's one
point. So the plate board keeps most of the character regions gave the top; how it sounds now is your question below. And it costs %.0f per cent of a core here.</p>
<p><b>A correction to round 8</b> (its page and the doc are corrected): section 6 said that the strike was unchanged and only the sustain lifted. At C6
regions lift the fundamental 9.8 dB in the first 100 ms and 9.2 held; what stays is the rest of the strike, the knock and upper partials, within 2 dB.
The halo is each treble note's fundamental, all through the note, louder or softer against its own knock.</p></div>""" % (
        pl["swing_db_median"], pl["peaks_db_median"], base["peaks_db_median"], pl["neighbour_db_median"], ev[BEST]["neighbour_max_db"],
        bal[PLATE]["rough_rms_db"], bal["r9+regions"]["rough_rms_db"], bal["r9"]["rough_rms_db"], 100 * cost[BEST])
    w["checked"] = """<ul>
<li><b>Damping: as read.</b> DenseBoard's loss factor is 0.015 + 0.02 &radic;(f / 1 kHz): 2.1 per cent at 100 Hz, 3.5 at 1 kHz, 5.5 at 4 kHz
(read back from the poles). The research's is a flat 2 &plusmn; 1.</li>
<li><b>Spacing: as read, one figure corrected.</b> 32 modes log-spaced from 45 to 300 Hz, then 224 at 52 Hz. At 500 Hz the bandwidth is 14.6 Hz,
an overlap of 0.28 (not 0.24): under Schroeder's third, so single modes stand out there.</li>
<li><b>Per-key drive: as read.</b> The base drives every mode alike from one point; round 8's regions used six points of random cosine weights.</li>
<li><b>Evenness: the base fails it too.</b> Struck at 80, the base's neighbouring keys step by a median %.1f dB and up to %.0f (G#6 to A6), %.0f per
cent of steps over 1 dB: the one point's wolf notes, which the research names. So the voicing is fitted to the base's register trend, not to the
base.</li></ul>""" % (ev["r9"]["neighbour_median_db"], ev["r9"]["neighbour_max_db"], 100 * ev["r9"]["neighbour_over_1db"])
    w["changes"] = """<p>Each is held to the base's power in every third of an octave, so a change is in the board's structure - its damping, its spacing,
which key drives which mode - and not its tonal balance (<code>piano9.h</code>). They are cumulative: the allocation is set for a loss of 2 per cent,
so it is heard on top of change 1.</p><ol>
<li><b>Damping:</b> each mode's loss factor drawn from 1 to 3 per cent.</li>
<li><b>Spacing:</b> 25 modes from 60 Hz (a concert grand's first, assembled: Conklin) to 400 Hz at a plate's constant density; 161 log-spaced from
400 Hz to 10 kHz, an overlap of one at 2 per cent; the other 70 log-spaced in the knock's band, 1 to 4 kHz. Its keys' loudness against the base
swings %.1f dB RMS with one point: each note's partials fall on or between other modes, the average unchanged.</li>
<li><b>Each key's drive from a ribbed plate</b> (<code>plate9.py</code>): a 2.2 by 1.45 m board, 17 ribs at 12.7 cm with 0.9 cm of scatter, the long
bridge (B&flat;1 to C8) and the bass bridge (A0 to D2) with their strings evenly spaced. Under f<sub>g</sub> = 1355 Hz each mode is a plate wave of the
research's wavelength (92 cm at 100 Hz), and under 300 Hz each bridge moves rigidly; over f<sub>g</sub> each mode lives in one inter-rib zone and the two
beside it, with a sign per zone, lower where a string sits on a rib. The bass bridge 10 dB under the long in mobility, its heavier strings pushing
10 dB harder, so a bass key drives the board about as the base's does. Through 16 or 24 buses.</li>
<li><b>Voicing:</b> each key trimmed so it is as loud at 80 as a cubic in the key fitted to the base's loudness - the register's trend, without the
base's wolf notes. Trims from %.1f to %+.1f dB, %.1f RMS; the largest are B&flat;3 to D4, whose fundamentals fall between the board's low modes, sparse at
a plate's density (an overlap of about 0.4 at 260 Hz) and the same for neighbours there, where the bridge moves rigidly.</li></ol>""" % (
        ev["r9+eta2+alloc"]["vs_base_rms_db"], vo.min(), vo.max(), float(np.sqrt((vo ** 2).mean())))
    r = P["rank"]
    w["rankwords"] = """<p>The research put K at 16 to 24 by the bending wavelength at f<sub>g</sub>. Localisation raises the table's rank: at 24 the median key's
drive is %.0f dB clean but the worst key's error is %.0f dB under it, and at 16 a key is %.0f dB under - half wrong. 32 gives a worst key %.0f dB clean,
48 %.0f. The renders use 16 and 24 as asked; 24 is in the best. Cost below.</p>""" % (
        -r["24"]["median_key_error_db"], -r["24"]["worst_key_error_db"], -r["16"]["worst_key_error_db"], -r["32"]["worst_key_error_db"], -r["48"]["worst_key_error_db"])
    w["validwords"] = """<p>Each key's drive-point mobility, from its row of the table and the board's modes, unit modal masses. The model has no mass, so
the one modal mass that puts the long bridge's mean at 10<sup>3</sup> kg/s is a calibration, not a check (%.1f kg for the plate board); what can be
checked is relative. <b>The plate meets the research's figures</b> where the base cannot: a swing of ±%.1f dB (10 to 90 per cent) and ±%.1f at its
peaks against the research's ±10-15; the bass bridge %+.0f dB (set by the fit: a plain 10 dB put it 15 under, plate9.py says why); neighbours' mean
mobility %.2f dB apart (worst %.1f). Over f<sub>g</sub> neighbours in one zone are alike (%.2f) and neighbours across a rib less so (%.2f): the board
decorrelates by zones of five or six keys, not key by key. Note that drive-point mobility goes as the drive squared, so round 8's balanced regions,
signs only, read exactly as the base.</p>""" % (
        pl["modal_mass_kg"], pl["swing_db_median"], pl["peaks_db_median"], pl["bass_vs_long_db"], pl["neighbour_db_median"], pl["neighbour_db_max"],
        pl["corr_over_fg_same_zone"], pl["corr_over_fg_across_rib"])
    lo = P["localisation"]
    w["locwords"] = """<p><b>The research's two asks conflict at 256 modes.</b> It asks each key to see an overlap of at least a half over f<sub>g</sub>
(Schroeder's third at least), and each mode there to live in about three inter-rib zones. With the bridges crossing %d zones, a key sees about a
tenth of what one point sees over f<sub>g</sub>: an overlap of %.2f, against %.2f for one point. Spreading each mode until a key sees 0.33 makes
neighbours across a rib %.2f alike - the decorrelation gone. A real board has ten times the modes. The build keeps the research's localisation; if the
top rings with single pitches ("tok"), this is why.</p>""" % (
        P["geometry"]["zones_crossed"], lo["1/1"]["overlap"], P["overlap_over_fg"]["one_point"], lo["2/3"]["corr_across_rib"])
    hl = M["halo"]
    w["halowords"] = """<p>The difference clips are round 8's section 6: each render minus the base's, sample for sample, under the base clip's gain (two
renders of the base agree to the sample; the check is in <code>study9.py</code>). Against the base, every rebuilt board moves each treble fundamental
against its strike as much as round 8's regions did (%.1f dB RMS for the plate, %.1f for the regions, the table below) - and so does the new spacing
with one drive point (%.1f). That is not the halo: it is a fundamental falling on or between some other board's modes, and the base's own board did the
same, by its own draw. The question is how even each board is on its own terms, which is the table after.</p>""" % (
        hl[PLATE]["rms_db"], hl["r9+regions"]["rms_db"], hl["r9+eta2+alloc"]["rms_db"])
    w["balwords"] = """<p><b>On each board's own terms</b>, every key from C5 to C8: the fundamental held against the rest of the strike, and how roughly it
runs about its own trend. The base %.1f dB; round 8's regions %.1f; the plate %.1f, voiced or not (voicing moves a key's whole level, not this
balance). By this measure the plate board keeps most of the regions' character at the top. The board's share of a held treble note
(the next table) is why it shows at all: the base's board sits %.1f dB under the string's direct sound at the median key, but key by key it runs from
%.0f to %+.0f dB, and the plate's from %.0f to %+.0f.</p>""" % (
        bal["r9"]["rough_rms_db"], bal["r9+regions"]["rough_rms_db"], bal[PLATE]["rough_rms_db"], -sh["r9"]["median_db"], sh["r9"]["min_db"], sh["r9"]["max_db"],
        sh[PLATE]["min_db"], sh[PLATE]["max_db"])
    vt = M["voicing_other_touch"]
    w["voicewords"] = """<p>Unvoiced, the plate board's keys step by a median %.1f dB (worst %.0f); voiced, %.2f (worst %.1f) at 80, where the trim was fitted.
<b>The voicing is not touch-proof:</b> at 110 the worst step is %.1f dB, at 40 %.1f (%.0f per cent over 1 dB), because a softer strike's spectrum
falls on other modes. A real voicer evens by ear across touches, so a fitted trim at one velocity is a first step.</p>""" % (
        ev[PLATE]["neighbour_median_db"], ev[PLATE]["neighbour_max_db"], ev[BEST]["neighbour_median_db"], ev[BEST]["neighbour_max_db"],
        vt["110"]["neighbour_max_db"], vt["40"]["neighbour_max_db"], 100 * vt["40"]["neighbour_over_1db"])
    w["stereowords"] = """<p>The best (4): the phrase's correlation %.2f and mono loss %.2f dB, against the base's %.2f and %.2f; the top passage's %.2f and
%.2f dB against %.2f and %.2f. The plate widens the top, and costs it %.2f dB in mono: Board4's side weights were made so that a sound
driving every mode alike leaves no side, and a treble key that drives only its own zone's modes leaves one.</p>""" % (
        st[BEST]["phrase"]["corr"], st[BEST]["phrase"]["mono_loss_db"], st["r9"]["phrase"]["corr"], st["r9"]["phrase"]["mono_loss_db"],
        st[BEST]["top"]["corr"], st[BEST]["top"]["mono_loss_db"], st["r9"]["top"]["corr"], st["r9"]["top"]["mono_loss_db"], st[BEST]["top"]["mono_loss_db"])
    w["costwords"] = """<p><b>The plate drive is dear here:</b> %.0f per cent of a core at rank 24, %.0f at 16, %.0f for the whole table. The research's
"a few per cent" is for 256 x 24 multiply-adds a sample in single precision on AVX2; these loops are scalar double precision. Vectorised, a quarter
to an eighth of this is a fair guess, not measured.</p>""" % (100 * cost[PLATE], 100 * cost["r9+eta2+alloc+plate=16"], 100 * cost["r9+eta2+alloc+plate=88"])
    w["sharewords"] = """<p><b>Measured, not answered.</b> Held (0.1 to 1 s), the base's board sits a median %.1f dB under the string's direct sound across C5
to C8, from %.0f to %+.0f dB by key. In a real piano almost all the sound comes through the board - the strings themselves radiate very little
(Fletcher and Rossing) - so our "direct" path is a stand-in, for the board's smooth response where 256 modes cannot reach a real board's overlap.
That balance decides how audible any per-key board structure is: the more of the note through the modal board, the more each key's wolf shows.
The research gives no figure for it; round 10 could set it by measuring the halo against it.</p>""" % (-sh["r9"]["median_db"], sh["r9"]["min_db"], sh["r9"]["max_db"])
    w["decaywords"] = """<p><b>They agree.</b> From each note's early spectrum, Bensa et al.'s losses (the fit across the keyboard, their Eq. 37) predict
partial 2 against the fundamental after a second; ours is that at C5, 5 dB richer at C6 and 19 dB richer at C7, where both are far under. Above C5 a held note is nearly bare fundamental because the upper
partials' losses rise steeply with frequency there, as Bensa's do. Nothing to flag for round 10. (Weinreich's two-stage decay is in the strings
already; Conklin's treble decay figures were not in hand to check.)</p>"""
    return w
