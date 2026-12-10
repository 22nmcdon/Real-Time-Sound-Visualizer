# The piano, round 32: a page for this round only, C5's knock at its source, A2 (11 Dec)

    python3 web/docs/listening/lead-over-bed/piano32/unison32.py     # each key's drive spread over its unison: unison32_table.h
    python3 web/docs/listening/lead-over-bed/piano32/study32.py c5   # C5's candidates by round 27's and 28's tables
    python3 web/docs/listening/lead-over-bed/piano32/study32.py a2   # A2 among F#2 to C#3
    python3 web/docs/listening/lead-over-bed/piano32/a2fix32.py      # A2's fix solved: a2fix32.json
    python3 web/docs/listening/lead-over-bed/piano32/sweep32.py      # the sweep on the new base and with each fix: flags32.json
    python3 web/docs/listening/lead-over-bed/piano32/page32.py       # the sweep onto the page
    python3 web/docs/listening/lead-over-bed/piano32/blind32.py      # the blind: piano26/audio/blind32-*.mp3

The owner, on round 31:
> "The issue was actually A2, I misspoke before, D2 sounded fine to me before. [...] there are too many setting changes on the page,
> lets get rid of most of them and include only things that are useful for each testing round. I think maybe taper at 1.5s sounds best.
> [...] C5 still has the same knock. It is still coming through from the string setting, and what makes it really apparent is C5 and D5
> next to it don't have it at all [...] on C5 it is almost as loud as the note itself."

**The base** is now everything accepted: round 25's piano, the hammer from C6 crossfaded (round 29) and the top dampers tapered to
1.5 s (round 31). Round 31's D2 fixes are not in it: D2 was fine.

## 1. The page, stripped

The top line states the base. Under the keys, **"This round"** has four switches, each named for what it is for:

- **C5 fix**
- **A2 fix**
- **Treble levels:** F#6 up, or F#6 up with the fall eased 1 dB an octave
- **Room moving:** for B6

**"How you listen"** has the string solo and the listening point (player or audience). The trill player has only this round's pairs:
B4-C5, C5-D5, C#5-D5, G#2-A2, A2-A#2, G#3-A3, F6-F#6, F#6-G6, A#6-B6, B6-C7, and E6-F6 for the new damper edge. The release player
stays. The sweep is the new base's, with what each fix does to it. The blind covers only what would change the base.

Every earlier switch (the trims, the places, the board's loss, the seeds, the averaged listener, round 28's ladder, the fills and the
rest) is off the page and still in the engine and its tests.

`test26.py` checks four things about the page:
- **The base:** the page sends the accepted base.
- **The switches:** the page offers no switch outside this round's list. Its null is a page with an old switch put back.
- **The trill pairs:** they are this round's keys only. Their null is an old pair put back.
- **The script:** it still parses.

## 2. C5's knock: it is the trim, lifting the blow

**Nothing else in the base makes it worse.** On the new base, C5's thud over its body in the string solo is 31.2, as before (round 28's
fill brought it to 24.0; D5 is 8.5, B4 15.5).

**The source-side idea, measured.** A real key drives the bridge through three strings at three places, over a bridge cap about 2 cm
wide. `unison32.py` replays round 9's plate model with each key's drive the mean of its unison's three points: the outer strings a third
of a key's spacing either side, as the model's own layout spaces its strings. A second version also averages across the bridge, 8 mm
either side. Every key is treated alike, and every mode's shape comes from the model itself. The null holds: with no spread it gives
the base's table to the last digit.

The spread changes each key's row by **-45 dB (along) and -28 dB (across)**, and C5's thud over body by under 0.1 dB (31.2 either way).
At 523 Hz our board's waves are 41 cm long, so 7 mm between strings is a tenth of a radian. A unison is a point to the board at C5's
fundamental, so the antiresonance is no more filled by the source than by the ear. Both versions are switch 31, off the page.

**What it is, then.** The thud is C5's own: in the string solo, its first 40 ms under 0.7 f0 is **-11.1 dB, 16 dB over B4's and 20
over D5's**. C5's body is ordinary (-42.3 dB against B4's -42.8). The board's low response from C5's place is the same as its
neighbours' (impulse, within 2 dB, 40 to 450 Hz). What differs is how hard the voice pushes. **C5's loudness trim is +7.3 dB and
C#5's +5.2, against B4's -13.5 and D5's -8.0** (round 27's dump). The trim makes up the board's dip at C5's fundamental, and it lifts
the hammer's blow with it. The blow is broadband and never went through that dip.

Round 27's lift-the-fundamental moved the trim onto f0 alone, which is why it sounded like an EP.

**The candidates** (string-solo thud over body, the EP test, loudness and the trill, all at the player on the new base):

| | C5 | C#5 | EP C5 | loud C5 / C#5 (B4, D5) | trill B4-C5 / C5-D5 / C#5-D5 |
|---|---|---|---|---|---|
| base | 31.2 | 30.1 | 6.6 | -28.1 / -28.7 (-27.4, -28.0) | 0.3 / 0.6 / 0.6 |
| unison spread (either) | 31.2 | 30.0 | 6.5 | as the base | as the base |
| trim's excess above 0.6 f0 (a crossover) | 26.1 | 25.3 | -0.6 | -30.1 / -30.6 | |
| trim's excess after 30 ms | 21.7 | 20.9 | 6.6 | -29.7 / -30.8 | 1.6 / 2.4 / 2.9 |
| round 28's fill | 24.0 | 27.9 | 13.5 | -23.4 / -28.2 | 1.9 / 1.2 / 0.6 |
| **C5 fix: after 15 ms, the fill, levels** | **19.3** | **16.1** | **15.3** | **-27.0 / -27.2 (-27.0, -27.4)** | **0.8 / 0.3 / 1.5** |

**The C5 fix** (the page's "C5 fix"):
- **The attack:** every key trimmed over the smooth trim line plays its first 15 ms at that line and has its own trim by 30 ms (switch
  32 = 3).
- **The fill:** at the player, round 28's fill on the board's dip at C5's fundamental.
- **The levels:** C5's and C#5's plain levels re-solved to B4's and D5's loudness (-4.7 and +2.7 dB).

At the player, C5's thud over its body goes from 31 to 19, and C#5's from 30 to 16; the neighbours run from 7.5 (D5) to 25.7 (E5). The
EP test is within its neighbours' range (A4 13.8, D5 22.8), the loudness matches, and the trill steps are 1.5 dB at most.

At the audience C5 was not out (18.3), and the fill there leaves C5 thin (EP -13.6), so the fix is only the first part there.

**The rule tried both ways** (every attack at the smooth trim, switch 32 = 4) evens A2's attack, but backfires around C5. B4 and D5,
trimmed far under the line, then attack hard: B4's thud over its body goes to 24.3, and its loudness rises 3 dB. Doing that properly
means refitting every trim, which is not this round. It is not on the page.

**Against the sweep** (player, base 34 keys): 28. It clears C5's, C#5's and D5's flags, and F#4, F5, F#5 and G5's cause-and-effect
flags. It adds B4's whole-sound thud and the loudness of B3, G5 and G6. At the audience: 28 against 27.

## 3. A2, not D2

The owner meant A2; D2 was fine, so round 31's D2 fixes stay out of the base.

**A2 is C5's opposite.** Its thud over its body in the string solo is **5.2, against 13 to 20** for F#2 to C#3, and its onset over its
tail is **-8.8 dB against about -1**: almost no attack. Its loudness is ordinary. At the player the board's path at A2's **second
partial (219.9 Hz) is a peak 17.7 dB over its line**, and A3's fundamental, at the same 219.9 Hz, is 14.5 over (A3 is flagged too). The
loudness fit trimmed A2 and A3 down to make up that peak, and took their attacks down with it.

The other suspects:
- **The bridge break** is at D2/D#2, not near A2.
- **A1's +63% contact step** is a semitone-and-an-octave away; A2's own contact is in line.
- **The room** has a mild dip at A2 (-2 to -3 dB against 4 to 7).

The sweep did not flag A2 on the base. Its measures read a weak attack with ordinary loudness as nothing wrong, so the ear found what the
rule missed.

**The A2 fix** (the page's "A2 fix"): the 219.9 Hz peak cut at the point (Bristow-Johnson's peaking filter, -12 dB at the player, -5
at the audience, Q 25), with A2 and A3 brought back to their neighbours' loudness (+11.7 and +7.1 dB at the player), so their trims and
attacks come back. A short note's loudness is matched, as the trill hears it.

| player | G#2 | **A2** | A#2 | G#3 | **A3** | A#3 |
|---|---|---|---|---|---|---|
| thud over body, string, base | 15.9 | **5.2** | 20.2 | 6.7 | **-6.1** | 6.8 |
| with the fix | 16.7 | **16.8** | 21.1 | 8.1 | **5.4** | 8.0 |
| onset over tail, base | -1.1 | **-8.8** | 3.1 | 2.0 | **-6.4** | -0.5 |
| with the fix | -2.1 | **3.1** | 1.4 | 0.8 | **3.2** | 0.0 |

**Costs.**
- **Loudness:** the cut takes about 1.2 dB off the neighbours (Q 25; at Q 12 it was 3).
- **Trill steps:** G#2-A2 3.6 and A2-A#2 4.0, where the base read 2.9 and 0.7. This measure is uneven in the bass to begin with, and
  matching on short notes did not move it.
- **Against the sweep:** A3's flag clears, but A2 now flags as 1.5 dB quiet over 0.8 s and thuddier in the whole sound, and five bass
  keys' release flags flip, since the cut takes some of the room's bass tail.

It also **overshoots**: test26.py's check (A2's onset within 3 dB of its neighbours' mean) reads +3.5 and fails; the bound was set
before it ran and is not changed. A smaller re-level might land it. The ear decides.

## 4. Still from round 31

- **F#6** up 4.15 dB, optionally with the fall over C6 eased 1 dB an octave: one switch.
- **The moving room** for B6: one switch.

## 5. The blind

Only what changes the base, at both points, -23 LUFS, one version twice, orders differing:
- **The damper taper:** the 1.5 s taper (now the base) against the old base, on short notes through D#6 to G6.
- **The C5 fix:** against the new base, on a phrase around C5 and C#5 with a short trill.
