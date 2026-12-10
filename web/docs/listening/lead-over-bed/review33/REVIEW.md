<!-- An independent review of the piano model, made before round 33 in a session that had seen none of the study's conversations.
     Its three reports follow as sent, in order: stage 1, stage 2, and stage 2's addendum with stage 3. Parts 2 and 3 came from the
     reviewing session; parts 1 and 4 (the scripts, in scripts/) were forwarded by the orchestrating session. Only the HTML escapes
     the messages picked up on the way (&gt; and the like) are undone. The scratch paths the reports cite are the reviewer's and are
     not in the repository. -->

STAGE 1 REPORT (independent piano review, cold). Waiting for stage 2 after this.

# Stage 1 — independent review of the piano model (cold)

Scope: piano25_render.cpp → piano26/engine.cpp (regenerated in a scratch copy, identical to the committed one), the headers it includes (piano.h, piano2.h and the round headers as far as they matter), the tables it embeds (cs_s1, hr_lt15, vt_n5, tone_t16, trim_table, plate9), plate9.py, and test26.py. I built the native api in a scratch copy and rendered every key A0–C8 at velocities 40, 80 and 115, at playerR and audR, with the page's base (24=2, 28=2) at 48 kHz, plus chords and passages. I also built a scratch-only copy of the engine that dumps each voice's raw bridge force (`yv0`), its hammer force and its trim, so the string and hammer can be measured apart from the board and listener. I changed nothing in the repository.

Disclosure: one grep of `piano26/index.html` showed me part of the page's round-32 table of flagged keys and "likely causes". I did not read any further, and none of the findings below rests on it.

Notation: "voice" means the bridge force before trims or filters. "Ear" means the engine's output at the listening point. "p2 re p1" means partial 2's level relative to partial 1, in dB.

## Findings, ranked

### 1. The listener's path is very uneven, and the model evens it out key by key with gains, shelves and EQ peaks. This is the main structural problem.
Where: plate9.py; `sd`/`plate` and the mic weights in engine.cpp; `l.g` (trimDb + vt_n5); tone_t16; the switches c5Db, cs5Db, a2Db, a3Db, treble31, bassFill, cutDb and fix27.

Evidence (measured):
- With switch 22=1 I measured each key's path from its own drive point to the ear at its fundamental, H(f0). It swings 59 dB within one bass octave: C1 −32, B1 +5, C2 +27 dB. It falls into notches at C#6 and D6 (−57 and −60 dB) where D#6 and E6 are at −34.
- The per-key trims at v80 run from −31 dB (G1) to +14 dB (C5, B5). Neighbours differ by up to 32 dB: F#5 −21.6 against G5 +10.7; C6 −16.3 against B5 +14.2; B4 −7.5 against C5 +13.9.
- The trims correlate with −H(f0) at only r = 0.51. F#5 takes −21.6 dB although its path is not in a notch.
- The per-key treble voicing (tone_t16, two high shelves over 1.2 kHz) runs from −15 to +20 dB and sits on its limits at nine keys (D3, D4, C5, C#5, G5 at −15; F#4 and C6 at +20). G#3 is +5.4 and A3 is +10.8, but C5 is −15 and C6 is +20. The table stops at C6, so C#6 and up get nought.
- Listener-side peaking filters sit at single fundamentals: 73.3, 109.9, 116.4, 123.3, 146.9 and 164.7 Hz (Q 17), and the cut at 220 Hz. Each acts on every key that has a partial near that frequency, not only on the key it was aimed at.

Why it matters: a gain or shelf on one key moves its attack, its thump and all its partials together, so fixing that key's fundamental breaks something else. C6 shows it: its voice is cut by its trim and the round-29 relevel to −16.3 dB, but its thump below 0.7 f0 uses the median of its neighbours' trims. At the player, C6's sound below 733 Hz is 10 dB over the string itself, and about half its onset energy is below 0.7 f0.

Confidence: high that this is the mechanism behind most of the key-to-key unevenness. Medium on how much of the path's notching is unphysical; see finding 1b.

What I would try: make the path smooth before trimming anything, then refit the trims to stay within about ±3 dB. Ways to do it: average the listener over a larger region, or sum the modes incoherently in power above the modal-overlap frequency; raise the modal overlap; drop the rank-24 truncation; remove the 1.2 kHz stitch (finding 6). Then delete the per-key patches rather than adding more.

### 1b. The "plate model" is a random field, not a solved plate.
plate9.py draws each mode as a product of sines with a random direction and random phases, a random zone and random signs. These shapes are not orthogonal, are not tied to the mode frequencies, and are then cut to rank 24 by SVD. The mic weights are a Rayleigh integral over those random shapes. Any one seed is a valid piano of its own, but its deep fundamental notches come from coherent cancellation over 256 modes at one point. A real listener, with two ears, a body and a room, averages much of that away. This is my reading of the code. I did not compare it with a real plate solution.

### 2. The bridge coupling in the bass is cut to 1/20, which removes the two-stage decay and puts a step in decay rate at C#3–G3.
Where: tables/cs_s1.txt (coupleScale). It is 0.05 for A0 to C3, then a geometric ramp of 0.082, 0.136, 0.224, 0.368, 0.607, reaching 1.0 at F#3. The ramp starts exactly at the bichord/trichord break (key 49).

Evidence: voice p1 decay over 0.05–0.4 s against 1.2–2.0 s (dB/s, early / late): A0 +1.8 (beating) / −1.8; F1 −1.5 / −1.8; C#2 −2.4 / −2.1; A2 −3.1 / −2.8. There is no prompt sound anywhere in the bass, only one slope with T60 of about 40 s at A0. Over the held 0.3–1.5 s, p1 decays at −3.9 dB/s at C#3, −10 at F3, −14 at F#3 and −15 at G3: four times faster in five semitones. The fundamental's decay is also non-monotonic: −25 to −36 dB/s at C4–A#4, but −16 to −18 at C5–D#5.

Why it matters: the two-stage decay is the most characteristic feature of a piano envelope, and it is strongest in the bass and middle.

Confidence: high (table plus measurement).

What I would try: a smooth coupling law across the breaks; make the bridge admittance frequency-dependent rather than one resistive constant; then check early against late decay at every key.

### 3. The board's low modes keep ringing for seconds after a damper falls.
Where: the board is driven one way (strings → board, nothing back), with eta2 loss factors of 1–3 %. The dampers act only on the string loops.

Evidence: C1 v80, voice: 9.5 → −56.8 dB within 0.4 s of release. C1 v80, ear: −26.3 → −32.8 dB over the same 0.4 s. C1's residual at the ear is its second partial at 66 Hz, decaying at about −20 dB/s, and it is the same in the string solo with the room and ring off. Release slopes at the ear are irregular across the bass: C1 −13.5, C#1 −71, D#1 −31, F1 −146, C2 −40, D#2 −31 dB/s.

The same low modes take the treble's sub-f0 "thump" (sent through `sd.addLow`) and hold it. At v40, 30–50 % of the energy of A7–C8 at the player is below 0.7 f0 30–300 ms after the strike, so the thump behaves like a boom. Energy overstates how loud low frequencies sound, so the audibility of this part is my estimate.

Confidence: medium-high.

What I would try: board modes with Q nearer 10–30 below 200 Hz, as in an assembled instrument; or let the damped strings load the board.

### 4. Loud playing clips. The engine has no output gain or limiter, and the page writes its output directly.
Where: worklet.js line 84 copies the output to `outputs`; the node connects straight to `ctx.destination`; the engine scales by 0.004.

Evidence (peak level): C3–E3–G3–C4 at v100 +1.5 dBFS; C4–E4–G4–C5 at v110 +4.4 dBFS; ten notes at v127 with pedal +11.1 dBFS; one C6 at v127 −2.3 dBFS.

Why it matters: the owner's live playing will hard-clip on forte chords. The blind comparisons are matched to −23 LUFS offline, so they cannot reveal it.

Confidence: high.

What I would try: a fixed headroom gain, or a gentle limiter, in the worklet.

### 5. The hammer has breaks in contact time at the string-count changes, the lowest octave is too short, and the "research" table is not what plays above C5.
Where: hr_lt15.txt; `Voice::start` (topHard, topLight).

Evidence:
- Contact at v80: A0 1.77, F#1 2.15, G1 2.56, G#1 3.44, A1 4.00 ms. That is +60 % over two keys at the single-to-bichord change, and the lowest octave is at half of the code's own `contactTarget` of 4 ms.
- At v115, A0's contact is 1.38 ms. The single-string octave's voice centroid is 9–19 × f0, against 4–7 × from A1 up, so it is much brighter.
- C3 → C#3: contact 3.02 → 2.52 ms and peak force 16.4 → 21.1 N (+29 %), at the bichord/trichord change.
- Every key's hr table has alpha = 0. The felt is a lossless power law, not the hysteretic Stulov felt the comments describe.
- `topHard = 1.5` still multiplies the table's K above C5 (×8 at B5, ×31.6 at C8), because `fit` is true when hK3 is set. `topLight` replaces the table's mass with Chaigne–Askenfelt's, down to 2.0 g.
- The table's K falls tenfold from B5 to C6 (4.5e10 → 4.5e9). The page's base patches this with hammer29=2 and relevels C6–F#6 by +6.4 to +9.7 dB at mf only.

Confidence: high on the numbers. My reading is that these breaks are audible as timbre steps at G1–A1 and C#3.

What I would try: refit one smooth hammer law across all keys, with felt hysteresis, before any per-key voicing.

### 6. The treble's tone changes abruptly across C6–F#6, and the top is close to a sine.
Evidence:
- At the ear, p2 re p1 at v80: A#5 +6.0, B5 +10.9, D6 +9.6, D#6 −4.0, E6 −24.5, F#6 −31.4 dB.
- In the voice, p2 re p1 goes from −5 at C6 to −25 at F#6. At C7, p2 is −30 and p3 is −64 dB by 0.1 s.
- Contributors I could identify:
  - The listening point is two models stitched at `hb=1200` Hz: below it the mic-weighted modal sum, above it the board's own output with free gains. That crossover runs through D6's fundamental (1175 Hz), and the two branches are different signals, so the LR4 pair does not sum flat. Moving it to 2400 Hz changed the C#6 path by +7.5 dB and D6's by +13.8 dB.
  - The voicing table ends at C6, with +20 dB at C6 itself.
  - The hammer splice is at C6.
  - The damper edge is at E6/F6.
- The very fast decay of the upper partials in the top two octaves comes from the one-pole loss filter fitted to Bensa's losses. Whether that is too dull is my reading; it agrees with a 0.4–0.5 ms contact.

Confidence: medium-high on the discontinuity, medium on its causes.

### 7. The sympathetic strings and the duplex are driven by the listener's signal, not by the bridge. The room hears only the board.
Where (engine.cpp): inside the mic block, `bl` and `br` are overwritten with the mic-weighted signal, plus the high band, plus the fill and cut EQs. `hk.step(0.5*(bl+br))`, `bank15.step(0.5*(bl+br)+knockM)` and `dx.step(0.5*(bl+br))` then read those values. `roomStep(ownMono, …)` is fed only the board's own output, without the keybed knock, the ring, the duplex or the direct sound.

Evidence: a pedalled chord (D2, D3, D4) heard as the ring solo measures −29.15 dB at the player and −27.23 dB at the audience. With the bass fill on (26=2) it measures −19.91 dB, which is +9.2 dB. With the cut on it measures −29.83 dB.

Why it matters: physically, the sympathetic ring must not depend on where the listener sits or on the listener's EQ.

Confidence: high.

What I would try: drive these from the bridge force (the `mono` drive before the board), and feed the room from the same mix the listener hears.

### 8. Global EQs pull against each other.
Every voice gets a high shelf of +6.2 dB at 1.8 kHz (`bright=6.235`) and a low shelf of +7.5 dB at 300 Hz (`warm=7.475`). At the player, the high band is −6 dB and then tilted −10 dB over 3 kHz. At the audience, the high band is −15.8 dB and then tilted +12 dB over 3 kHz. Values fitted to three or four significant figures (`bd=0.012`, `dry=-30.39`, `kk=8.41`) are anchored to the model's own earlier rounds, not to physics. This is my reading.

### 9. The bass is hardly stretched.
Measured f1 against equal temperament: A0 −2.2 cents, C2 −1.0, A2 −1.4. `piano6::stretchCents` tunes by 2:1 octaves with B of about 1e-4. A tuned grand's bass is usually much flatter, by tens of cents at A0, because tuners match higher partials there. This is my reading, moderate confidence. It matters for how bass octaves beat under a chord.

### 10. The model string is parsed by substring, so some tokens do not mean what they say.
- `has("+d")` (bassBensa) is true whatever the "d" token, because "+dhp", "+dry=", "+duplex" and "+dxg" all contain "+d".
- `has("+i")` also matches "+img8".
- `kn=-20` has no effect while `kk=` is set (F = 0).
- `refl` has no effect while `lid12=` is set.
- `voiced` has no effect while `vt=` is set.
- `trimAt` has dead code after its `return`.
Low audible impact, but anyone editing the string will be misled.

### 11. The tests (test26.py)
- Parity and switches don't test the page's base. The parity and "every switch moves the sound" checks run without the page's base switches (24=2, 28=2), so the configuration the owner actually plays is never covered by parity, and the switch checks measure differences against a different base.
- "Every switch moves the sound" proves only that the output differs (by more than −100 dB). Any change passes, including a wrong one.
- Some checks read stored files and pass whatever the engine does. "Sweep flags C5/C#5/D5/B6", "round 31's sweep flags …", "F7 …" and the splice checks read flags30.json and flags31.json, which were written earlier.
- Some checks only hold that a defect exists. "Thud stands out as built > 6 dB", "as is F#6 lies over 3 dB under", "base's A2 over 5 dB under" and the B6 room notch fail when the problem is fixed. They are diagnostics, not guards.
- Some checks judge a fix by the measure it was tuned on. The F#6 trim (+4.15 dB) is judged by the loudness measure it was fitted to; the C5 fix by its own thud measure and trill-step metric.
- One null cannot fail: "the point's own table against itself reads as the same" (b − b == 0).
- Page checks are text matches (`"const BASE_SW = [[24, 2], [28, 2]];" in page`).
- Nothing checks for clipping, two-stage decay, or smoothness across the keyboard of contact, decay or partial balance.
- The solos-sum test is sound (linear superposition at the audience).

## Questionable information (claims I could not verify, or that the code or measurements contradict)
1. The "research hammer" and Stulov's felt (piano2.h, setup): the table's alpha is 0 for every key, so there is no hysteresis. Above C5 the table's K and mass are changed by topHard and topLight, so the table is not what plays.
2. The two-stage decay "(Weinreich)" (piano.h, piano2.h): there is none in A0–C3, because cs = 0.05 there. Measured early ≈ late.
3. `contactTarget`, "about 4 ms in the bass": the lowest octave measures 1.4–2.5 ms.
4. plate9.py, "a ribbed board with a Steinway-D-like layout": the mode shapes are random draws with independent directions and phases, not solved and not orthogonal. The 10 dB bass-bridge factor is described in the file itself as "a fit".
5. Sympathy's `couple = 6.3e-4` is "set by ear's proxy". Halo gain 0.005, `dxg=-30` and `bank15=2` are fitted gains with no physical basis given.
6. thump25: frequencies "Askenfelt (1993)", Qs "not published", "each at the same peak gain since no weights are published". The bank is invented and labelled as published (it is off in the base).
7. The phantom partials are made quadratic in the bridge force, not in the string's slope or tension. The "16 dB under at hardest" claim is unverified.
8. The comment "A key's trim … makes up a key whose fundamental falls in a dip at the player": the trims correlate with the measured path at f0 at only r = 0.51, and F#5's −21.6 dB has no notch to explain it.
9. `damper31` "nominal: the felt's FIR takes more": the T60 values (1.5 s at E6) are nominal, not measured.
10. Room15 "studio": the tail and taps come from tables (room_studio14) whose origin I did not trace.
11. test26 docstring, "each check is written against its failure, each has its null": several checks read stored JSON, and one null is tautological.
12. "Round 26 … the same to the bit": true for parity without the base switches. The page's base (hammer29 and damper31) exists only in the engine, so no offline reference covers it.

## Not examined in depth
Piano15's Damper (bounce, buzz, rub), Room15's tail synthesis, Lid12, Bank18 and HaloKeyed internals, the KnockKey bank, and plate10/plate11's mic integral. I judged these by what they do to the output, not line by line.

I measured nothing from external recordings, and no "real piano" values here are fitted to anything. Where I compare with a real instrument, that is general knowledge, marked as my reading.

Scratch files (renders, scripts, voice dumps): /tmp/claude-0/s/311988095501/scratchpad/

---

# Stage 2: what causes what the owner hears

Before writing this I made new measurements for observation 1. Each is a string-solo render (switch 15=1) at v80 with the page's base, on keys A4 to G5 plus C4 and C6. I rendered each four ways: as built, with trims flat (9=1), with voicing flat (10=1), and with both flat. I also ran path renders from each key's own place (22=1) and read the voice dumps from stage 1.

## 1. The knock on C5 and C#5 (and D5 at first). It is heard in the string solo, the wrong kind, and it builds up as parts are added.

**Cause, committed.** The knock is the same low thud every key makes through the soundboard's low modes, mostly at 200–310 Hz (a strong board mode at 220 Hz, plus 258 and 308 Hz). At C5 and C#5 it sits 9 to 10 dB higher relative to the note than on other keys, for two reasons:

- **The path to the listener is weak at these keys' fundamentals and second partials, but normal in the low band.** From C5's place the path at f0 is −9 dB and at 2f0 is −35 dB. C#5's 2f0 is −46 dB. Both have the same 60–370 Hz path as their neighbours.
- **A per-key trim (+13.9 and +12.3 dB) puts their loudness back.** The trim is one gain on the whole voice, so it raises the thud by the same amount.

**Evidence.**
- In the string solo, the thud (0–40 ms, below 0.7 f0) relative to the body (0.2–0.4 s) is −6.8 dB at C5 and −7.3 dB at C#5. On the other keys it is −11 to −23 dB (B4 −21.6, D5 −18.4, E5 −11.4).
- This ratio does not move with flat trims or flat voicing. Either would change it if the knock came from the trim or voicing tables alone. The cause is the path's body dip, which the trim then makes up in level.
- The thud at C5 is a burst of about 40 ms, around 10 dB over the low tail that follows it. D5 has the same tail but no burst.

**Why it builds up.** Every added part puts more of the same low energy into the attack. The keybed knock goes onto the board's mean drive. The thump below 0.7 f0 goes there too. The room is fed by the board's own output, which carries these low modes. The pedal's ring takes the listener's signal.

**Why it is "the wrong kind".** It is a resonant board mode at Q 50 to 100 that rings 200–300 ms, a short boom rather than a dull broadband thud. The board modes keep ringing after the first 40 ms.

**Stage 1 findings.** Findings 1 and 3 explain this; finding 7 adds to it.

**How I'd confirm it:**
- Measure the thud over the body with the listener averaged (mic=playerA10). If the cause is the point notch, C5's excess should shrink.
- Render C5's string solo as built, then with the board's loss below 400 Hz raised about 3 times (Q about 20–30), and ask whether the knock's character changes from a boom to a thud.
- Have the owner A/B a C5 string solo against a C5 render with its 220 Hz mode damped. That is the "cut" switch 33–35 (−12 dB at 220 Hz) at the player.

## 2. C6 to E6 had no knock before the hammer change

**Cause, committed.** The hammer table softens tenfold from B5 to C6 (K 4.5e10 → 4.5e9 N/m^p). The contact got longer and the strike lost its bright attack, which is what the ear takes for the knock in the treble.

On top of that:
- **C6's voice is cut by its trim plus the round-29 relevel** (−16.3 dB, against +14.2 dB at B5).
- **The voicing table gives +20 dB at C6 and nothing from C#6 up.**

The crossfaded hammer (24=2) carries B5's stiffness on into C6, so the bright attack comes back. That matches what the owner heard.

**Stage 1 findings.** Finding 5 explains it, with 1 and 6.

**How I'd confirm it.** Measure contact time, and the attack's energy above 2 kHz in the first 20 ms, at B5 to F#6 with 24=0 and with 24=2. Expect a step at C6 with 24=0 and none with 24=2.

## 3. A2 sticks out as too quiet

**Cause, committed.** A2's loudness trim is about 10 dB lower than its neighbours': −25.6 dB at v80, against −15.2 dB at G#2 and −11.1 dB at A#2. Its path is not in a notch (H(f0) +8.9 dB, against +12.0 and +10.0), so nothing in the path explains the trim. It looks like an outlier in the fitted table (vt_n5 key 45 is −19.2 dB, against −8.5 and −5.0).

At the ear, A2's peak is −17.8 dBFS against −14.5 and −11.6 for G#2 and A#2. Its 300 ms level is 1–2 dB under, and its body is equal. So the onset is what is quiet. Its trimmed attack lands on the board unlike its neighbours'.

**Stage 1 findings.** Finding 1 explains it: the trims follow the path only loosely (r = 0.51).

**How I'd confirm it.** Render A2 with the trims smoothed (9=2) or flat (9=1) and measure the onset against G#2 and A#2. Have the owner play a chromatic G2–A#2 figure both ways. I expect flat trims to fix the onset and leave the body about 2 dB loud.

## 4. E6 is quieter than average

**Cause, committed.** E6 is close to a pure sine at the ear: its second partial is −24.5 dB re its fundamental, against −4 at D#6 and +9.6 at D6. Its energy over 2 kHz is −23.6 dB re total, against −4.3 at D#6. Three things contribute:

- **E6 is the last damped key,** and its string's second partial is weak (voice −11 dB).
- **Its fundamental (1319 Hz) is just over the 1.2 kHz handover** between the two models of the listening point.
- **Its trim is −6.3 dB, against +8.9 at D#6 and +2.2 at F6.**

By energy, E6 is not quiet: its 300 ms level is −25.9 dB, against −28.2 and −27.0. It sounds quiet because it is dull.

**Stage 1 findings.** Finding 6 explains it, with 1.

**How I'd confirm it.**
- Measure E6's second partial and loudness with `hb=2400`.
- Render D#6–E6–F6 at the base and with the handover moved, for the owner to hear.

## 5. B5 is a little different

**Cause.** B5 is the other side of the same seam:
- **Its trim is +14.2 dB,** against +4.1 dB at A#5 and −16.3 dB at C6.
- **At the ear its second partial is +10.9 dB over the fundamental,** an octave-heavy, hollow sound.

**Stage 1 findings.** Findings 1 and 6 explain it.

**How I'd confirm it.** Measure B5's p2 re p1 against A#5 and C6 with `hb=2400`.

## 6. F#6 is quieter (later said not very noticeable)

**Cause.** The same dullness as E6: at the ear, F#6's second partial is −31 dB re its fundamental (voice −25 dB), and its 300 ms level is 2 dB under F6 and G6. Moderate, which fits the owner's revision.

**Stage 1 findings.** Findings 6 and 1 explain it.

## 7. Higher notes get quieter

**Cause, committed.** Four effects stack:

- **The path at the fundamental falls about 9 dB an octave** from C4 to C8 (H(f0) +12 dB at C4, −39 dB at C7), and the trims and global shelves make up only part of it.
- **The player takes the high band 6 dB under and a −10 dB tilt over 3 kHz.**
- **The top two octaves are nearly sine-like,** so they have little loudness above the fundamental.
- **The top decays fast:** 0.5–0.7 s T60 above F6.

At v80, the 300 ms level is about −21 dB in the middle, −27 to −29 dB at C6–G6 and −29 to −34 dB at C7–C8. Some of this fall is what a real piano does. How much is too much is my reading.

**Stage 1 findings.** Findings 1, 6 and 8 explain it.

**How I'd confirm it.** Measure loudness (not RMS) per key, at the player against the audience, with the player's tilt removed (ptilt=0).

## 8. From F6 up, notes half-sustain; from E6 down they cut off at once

**Cause, committed.** The edge is physically right: the dampers stop at E6, and F6 up is undamped, as on a real grand. What sounds wrong is how abrupt the damped side is:

- **The dampers' T60 is 0.12 s through the whole middle and treble** (`damperT60`), so the string goes from ringing to silent within 0.1–0.2 s of release, with no taper as the strings get shorter.
- **The undamped keys meanwhile keep the room, their own ring and the halo.**

The base's taper (28=2) softens F5–E6. Release slopes at the ear are now −42 dB/s at D#6, −29 at E6 and −22 at F6. At the voice the step remains.

**Stage 1 findings.** Only partly explained. Stage 1 did not flag the damper edge as a fault.

**How I'd confirm it.** Measure release T60 per key, F5–G6, with 28=0 and 28=2. Let the owner hear a slow staccato scale C6–C7 with the taper and without it.

## 9. Blind A/B comparisons are hard to choose between

**Cause, committed.** The candidates are local patches on one key or a narrow band, played in short phrases and matched to −23 LUFS, so the differences are a few dB at one or two keys. The structural problems are in every take and don't differ between A and B: path notches, the missing two-stage decay, board modes ringing, hammer breaks. Matching to −23 LUFS also hides the live page's clipping.

**What I'd do instead.** Give the owner A/Bs where the structure differs and the difference is large: the bass with real coupling against as built; the board's low modes damped against as built; the listener averaged against at a point. Better still, let the owner play both live, with headroom.

## 10. C2–C4 is the range that matters most

This range is where several stage 1 findings act, though the owner hasn't remarked on them yet:

- **C2–C3 has no two-stage decay:** one slope, T60 about 20–30 s, so held chords sustain like an organ.
- **The decay rate quadruples between C#3 and G3,** so voices in a chord die at very different rates across that span.
- **The hammer steps at C3 → C#3** (contact −17 %, force +29 %).
- **The bass-fill EQ peaks sit on D2–E3 fundamentals.** They act on every note's partials there and on the pedal's sympathetic ring.

A jazz voicing across C3–A3 will have its lower notes hold while its upper notes fall away.

## 11. Keys cleared by ear: D2, F7, B6

This supports finding 1b. The sweep flags D2, F7 and B6 from the path at a single point: a peak or cancellation at the drive point, or a room notch at the player. The ear doesn't confirm them. The one-point path over-predicts what a listener hears. Single-point path measures shouldn't drive fixes unless the ear also hears them.

## Stage 1 findings that explain nothing the owner has noticed yet

1. **Clipping (finding 4).** Play a forte chord of four or more notes live, around v100, or a pedalled fortissimo. Listen for a hard, crackly edge in the attack.
2. **No two-stage decay in the bass, and the step at C#3–G3 (finding 2).** Hold C2, C3 and G3 for 4 s each. The bass hardly falls, with no early drop and later bloom. G3 dies about four times faster than C3.
3. **The board rings after release (finding 3).** Play short staccato C1, D#1 and C2. A low hum (C1's octave at 66 Hz) carries on for 1–2 s after the key is up. Compare C#1, which stops.
4. **The lowest octave's hammer (finding 5).** Play a slow chromatic A0 to B1. A0–F#1 is brighter and twangier, then darker from G#1 to A1 (contact 2.2 → 3.4–4.0 ms).
5. **The pedal's ring depends on the listener (finding 7).** Hold a pedalled low chord, then switch the listening point, or the bass fill. The ring changes level by up to 9 dB, though nothing has changed at the strings.
6. **The bass is hardly stretched (finding 9).** Bass octaves and tenths against the middle sound a little too pure and narrow. This is subtle.
7. **Parsing and dead tokens (finding 10).** Inaudible.
8. **The test weaknesses (finding 11).** Inaudible. They matter for trusting the study's checks.

---

# Stage 2 addendum (observations 12 to 14) and stage 3: the earlier work, and a plan

## Stage 2 addendum

All three are measured with the page's base, v70, at both points.

### 12. Short notes over the damper edge: "they all sound identical, I can hear the edge in all of them"

**Cause, committed.** With 28=2 the edge is no longer in the release decay. What the owner hears is a step in level and timbre that switch 28 doesn't touch, so the clips sound the same.

**Evidence: release.** 150 ms after a 0.15 s note ends:

| Key | Voice falls, 28 off | Voice falls, 28=2 | Ear falls, 28=2 |
|---|---|---|---|
| E6 | 68 dB | 15 dB | 10.8 dB |
| F6 (undamped) | 15 dB | 15 dB | 13.6 dB |

**Evidence: level.** At the audience, the 30–250 ms level is C6 −19.6, C#6 −17.3, D6 −24.8, D#6 −24.0, **E6 −27.6**, **F6 −17.2**, F#6 −23.1 dB. So F6 jumps 10 dB over E6. At the player the levels are even, but E6 is the near-sine of the run: its second partial is −24.5 dB re its fundamental, against −15 at F6.

**What the trims miss.** The trims were fitted at the player, and they leave swings of ±5 to 10 dB at the audience in this register.

**Something new.** The code's dampers stop at E6 (`damped(key) = key < 89`). The halo's own comment (round 4) cites the Steinway D as undamped from G#6. So F6, F#6 and G6 ring undamped as voices but are left out of the halo: the edge sits three keys lower than the study's own source puts it.

### 13. D6 has less knock than C6 and D#6

**Cause, committed.** In this register what the ear calls knock is the bright attack: the energy above f0 in the first 40 ms. It is not the low thud.

At the audience the onset above f0 is C6 −18.8, **D6 −26.5** and D#6 −23.2 dB. D6's is 4–8 dB weaker because D6's path is the deepest notch in the treble: H(f0) is −60 dB at the player, against −34 at D#6. Measured the other way, the low thud is not smallest at D6: C6 −33.8, D6 −38.4, D#6 −43.0 dB.

This is the same per-key path unevenness (finding 1), plus the 1.2 kHz handover running through D6's fundamental (finding 6). It is not switch 24.

### 14. The knock around C5 (the base against the C5 fix)

**Cause, committed.** The fix acts on the first 15 ms of the attack (32=3). It adds a peak of +8.2 dB at 515 Hz at the listener, heard by every key, and changes C5's and C#5's levels. The thud it is meant to remove is a burst of about 40 ms that then rings for 200–300 ms in board modes at 220–310 Hz. The fix reaches neither, so it can only lower the knock.

The "muffled" C5 the owner heard comes from 32=3 holding the onset's brightness at the smooth trim line, and from the level change. Every key with a partial near 515 Hz is changed as well.

---

## Stage 3: issue by issue

### The knock on C5 and C#5 (and D5)

**What the handover says.** The trim makes up the board's dip at C5's fundamental and lifts the broadband blow with it. The board's response from A4 to E5 is the same within 2 dB at 40–450 Hz.

**I agree, and the cause is more specific.** The blow's low end rings a cluster of three board modes at **220, 245 and 258 Hz** (Q about 35). Heard at the player they stand **+18.5, +19.7 and +17.2 dB over the median of the 100–600 Hz band**. The cluster is the same from every key's place, because the board is driven in common below 300 Hz.

It is not the room, the ring or the lid. It is unchanged with room, ring and duplex off (+19.7, +18.9, +16.1), and without lid12 (+21.6 at 220 Hz).

At the audience the same modes are +3.7, +15.4 and +2.8 dB. That is why the C5 knock is a player-point problem; the owner did not mention it at the audience.

C5's thud peaks are exactly 220, 258 and 308 Hz. Every key has this boom; C5 and C#5 carry it about 9–20 dB higher because their trims (+13.9 and +12.3 dB at v80) were set to make up a weak path at their own partials.

**One small difference.** The handover puts C5's thud at 300–366 Hz. My spectra put its strongest part at 220–260 Hz.

### A2 (round 32: a board peak at 219.9 Hz, plus the fitted trims)

**I agree on the peak, and the cause is wider.** The 219.9 Hz peak is the same cluster that carries C5's knock.

The trims answer the cluster. Keys whose fundamental or second partial lands on it are trimmed down against their neighbours:

| Key | Lands on | Trim at v80 | Neighbours |
|---|---|---|---|
| A2 | 2f0 220 Hz | −25.6 dB | G#2 −15.2, A#2 −11.1 |
| A3 | f0 220 Hz | −12.2 dB | G#3 −5.5, A#3 −9.1 |
| C4 | f0 262 Hz, near the 258 mode | −13.7 dB | B3 −5.8, C#4 −7.5 |

So A2's body reaches the player through the peak, and its broadband attack, scaled by the same low trim, lands well under its neighbours' attacks. That is the weak onset the owner hears.

**Why the fix measured louder and sounded quieter.** The fix cut the peak by 12 dB. That cut A2's second partial, A3's fundamental and every partial near 220 Hz from every key. Then it re-levelled A2 by about +12 dB, which mainly raised its 110 Hz fundamental and its tail.

A K-weighted measure over 0.8 s is close to flat at 110 Hz. At listening level the ear hears 110 Hz much less than 220 Hz. So the meter credits the raised fundamental the ear barely hears, and doesn't count the lost 220 Hz partial the ear relied on. The measure could not show what it was taken to show.

### C6 to E6

**I agree with the main cause:** the hammer table's tenfold softening at C6. Two more parts the handover doesn't name:

- **The voicing table** (tone_t16) gives +20 dB at C6, which is its limit, and nothing from C#6 up.
- **C6's voice is cut to −16.3 dB** by its trim and the round-29 relevel, against +14.2 at B5. Meanwhile its thump uses its neighbours' median trim.

The round-29 relevel corrects loudness at mf only (`relevel29.json`). Other velocities are not checked.

### B6 and B5

**I agree** with the owner's own correction: B6's room-notch diagnosis was made on a key the ear never flagged, and the sweep's thresholds were fitted partly to it.

**B5 has its own cause:**
- **Its trim is +14.2 dB,** against +4.1 dB at A#5 and −16.3 dB at C6.
- **Its second partial is +10.9 dB over its fundamental at the ear,** octave-heavy where its neighbours are not.

Both follow from the uneven path and the 1.2 kHz handover.

### The damper edge

**I disagree with the handover's reading** ("E6's and F6's unisons beating differently").

With the taper on, E6's string falls no faster than F6's (both about 15 dB in 150 ms). The edge that remains is:
- **level at the audience:** F6 is 10 dB over E6;
- **timbre at the player:** E6 is near-sine;
- **placement:** the undamped region starts at F6, three keys under the study's own cited G#6.

The base taper itself was chosen by ear on held notes, and it does nothing audible on short ones. That fits: the release is no longer the problem.

**I agree** with the handover that `damperT60` at 0.12 s for every key from C4 up has no source.

### The treble's levels

**I disagree that the meter shows the fall to be gentle.** At v40, 30–50 % of the top octave's energy at the player is below 0.7 f0: the board's low modes, rung by the blow. K-weighted loudness over 0.8 s counts that low boom and the room's tail as the note's loudness. The note itself has:

- a T60 of 0.5–0.7 s above F6;
- a second partial 30–50 dB down from C7 up;
- a −10 dB player tilt over 3 kHz, plus the high band 6 dB under.

So the ear hears the note falling away while the meter measures the boom. Measure the energy above 0.7 f0 only, over a window matched to the note's length, at both points.

**E6** ("heard quieter, not quieter by the meter"): it is dull, not quiet (see finding 6 and observation 12).

### D2

**I agree with dropping the fill.** One more reason: the fill is a listener-side EQ, and the pedal's sympathetic strings and the duplex are driven by the listener's signal. With the C2–C4 fill on, the pedal ring of a low chord rises 9.2 dB, though nothing at the strings changed. Any EQ at the listening point acts on the instrument there.

### What the earlier work treats as settled, and where I differ

- **Round 10's bass bridge share (cs_s1) is settled as "fitted".** The fit sat on its floor of 0.05 at every fitted key from A0 to C3. The code says so ("the floor is kept and said"), but the round summary doesn't. The cost is never stated: the bass has no two-stage decay (early ≈ late at every key A0–C3), and the decay rate quadruples over C#3–G3.
  - **Why it went wrong:** the bridge here is one resistive constant, so the prompt stage takes the same loss per pass at every partial. Bringing the upper partials' fall to Bensa's could only be done by removing the prompt stage.
  - **What it needs:** a frequency-dependent bridge. Round 4's option (f), "the bass's two-stage decay through secondary resonators", is recorded as never tried.
  - **Where it hurts:** the owner's priority range is C2–C4. This is the biggest gap there.
- **The felt without hysteresis is documented** (round 10: Stulov's alpha made clicks). The code comments still describe Stulov's three-parameter felt. The lowest octave's contact of 1.4–2.5 ms comes from round 10's fit to Russell and Rossing's f_max: a brightness target was hit by halving the contact. The handover lists "A1's contact step" as untried, but the cause is that the single-string octave was fitted to a different target from the bichords.
- **"C5's dip is at the source" (round 30)** rests on a listener averaged over a ball 10–20 cm across. At 220–520 Hz the wavelength is 0.66–1.5 m, so averaging that small cannot change a low-frequency, point-specific response. The test could not show what it was taken to show. My audience-against-player numbers show that the 220 Hz cluster's prominence is a property of the point, not the source.
- **Round 29's board loss ×3–6 at 500–600 Hz** acted on the wrong band. The thud lives at 220–310 Hz.

---

## Unsupported conclusions

1. **"C5's dip is at the source."** The test (a 10–20 cm ball) cannot move a 220 Hz response. The 220 Hz cluster is ~19 dB at the player and ~3 dB at the audience.
2. **"The A2 fix brings A2 to its neighbours' loudness."** The K-weighted window over-credits 110 Hz. The owner heard it quieter.
3. **"The treble's fall is gentle by the meter."** The meter counts the board's low boom and the room's tail.
4. **"Part of the edge is E6's and F6's unisons beating."** With the taper, the strings decay alike; the step is in level and timbre.
5. **"The shipped room seed is the most even."** It was judged by a local spread at one point. The cluster that dominates lies under it and is not the room.
6. **Round 10's bass share as an improvement.** It traded away the two-stage decay, unmeasured and unstated.
7. **"No published damper data, so the taper's shape is mine"** is stated honestly. But the base runs an untapered 0.12 s through C4–E5 with no support at all, and nobody questions it.

## Measurements that cannot show their claim

- **The listener-averaging ball at 220–520 Hz** (round 30).
- **K-weighted loudness over 0.8 s,** used for low keys (A2) and for top keys (the treble's fall, E6, F#6).
- **The thud over the body as a sole knock measure.** It cannot tell a resonant boom from a thud, and it is blind to the treble knock (the bright attack, observation 13). Round 27's "trims flat → no change" correctly showed that the ratio cannot move. The conclusion drawn from it, that the trims are not the cause, does not follow: the trims set the absolute thud.
- **The sweep's "path at f0 from the key's own place"** uses the full path at one point, including point-specific modes. It flagged D2, F7, B6 and B5, and the ear cleared all four, which is the predictable result.
- **The trill measure** (mean |step| at 6 notes a second) in the bass: the 220–258 Hz cluster rings longer than a note, so adjacent notes overlap in it. That may be why G#2–A2 reads 2.9 dB on the base too (the handover can't explain this). This is my reading.

## Tests that cannot fail, beyond stage 1

- **"The A2 fix's onset within 3 dB":** left failing by design. Its pass would not mean the ear agrees, as the owner's answer showed.
- **"Thud stands out as built", "trill under 1 dB as built", "B6 in a room notch", "as is F#6 lies over 3 dB under":** assertions that a defect exists. They pass as long as nothing is fixed.
- **"The page sends the accepted base":** a text match.
- **"The sweep flags C5, C#5, D5 and B6" and "round 31 flags D2, C5, E6, F#6 and B6":** these read JSON written before, and the thresholds were fitted to make those keys flag.
- **The cost checks:** they pass or fail with the container's speed, as the handover says. They hold no bound a Raspberry Pi would meet.
- **Parity:** it covers the renderer's base, not the page's (24=2 and 28=2 have no offline counterpart). A regression in those two switches would pass.

## Unflagged inventions

- **plate9.py's "Steinway-D-like ribbed board".** The mode shapes are random draws, not orthogonal, not tied to the frequencies, then cut to rank 24. Conclusions drawn from one key's "drive row" (C5's dip "at the source", "a cancellation in the board's path from its drive place") describe a random draw, not a physical board.
- **thump25's Qs and gains** are invented. The code comment says so, but the round summary attributes the bank to Askenfelt (1993).
- **cs_s1** is described as fitted to Bensa's decays. It is at its floor across the whole bass, so it is a limit, not a fit.
- **The sweep's thresholds** were lowered until four chosen keys flagged (the handover admits this). Its flags are then used as independent evidence in tests.
- **The fitted global anchors** (`bright=6.235`, `warm=7.475`, `audg=-15.822`, `kk=8.41`, `dry=-30.39`, `bd=0.012`) are anchored to the model's own earlier rounds. They read as measured values; they are not.
- **The dampers end at E6 in the code,** while the halo cites the Steinway D's undamped keys as G#6 up.

---

## Recommended plan

The principle is to fix the shared structure that makes the per-key patches necessary, then remove the patches. Work in the owner's range first. Keep cost in view for the Raspberry Pi 5.

**Cost first, as a fact.** Natively on this container, the engine idles at about 29 % of one core with no notes sounding, from the 256-mode board, the mic weights, the pedal bank, the keybed bank, the halo and the room. Sixteen sustained voices add only about 17 %. On a Pi 5 the fixed banks alone would take most of a core. Making the instrument cheaper means making the shared parts smaller, not the voices.

### Round 33: headroom, the board's low modes, and the bass decay

1. **Headroom in the worklet.** A fixed −12 dB, or a soft limiter. A four-note chord at v100 clips today. This is trivial and should go in at once.
2. **The board's low modes, given losses an assembled piano has** (Q about 10–30 below ~400 Hz, rather than 35–100). Check that the 220–258 Hz cluster stands no more than ~6–8 dB over its band at the player.
   - **Expected:** the C5 and C#5 knock drops, and the release hum on C1, D#1 and C2 goes.
   - **Owner listens for:** C5 in the string solo; staccato C1 and C2.
3. **The bass bridge.** Replace the resistive constant and cs_s1 with a frequency-dependent coupling (a one-pole or two-pole admittance), so that the prompt stage is strong on the low partials and the upper partials keep Bensa's fall. Restore cs to one smooth law. Check early against late decay at every key from A0 to C4.
   - **Owner listens for:** held C2, C3 and G3, and a jazz voicing at C3–A3.

### Round 34: one hammer, one listener

1. **The hammer.**
   - Refit the hammer to one smooth law, A0 to C8, with no steps at G#1, C#3 or C6. A contact of about 3.5–4.5 ms in the lowest octave.
   - Fold topHard and topLight into the table, so the table is what plays.
   - This retires switch 24 and the round-29 relevel.
2. **The listening point.**
   - Remove the 1.2 kHz handover: put any handover above ~4 kHz, or use one model.
   - Drive the halo, the pedal bank and the duplex from the bridge force, not the listener.
   - Feed the room the full mix.
   - Move the damped and undamped boundary to the study's own cited G#6, or give F6 to G6 the halo's treatment.
3. **Cost.** Cut the board to the modes that matter below ~1–1.5 kHz (64–96), and replace the rest with the high band's direct path. Run the pedal bank only for lifted dampers. Measure the idle cost natively, against a Pi 5 budget.

### Round 35: refit, then remove

1. **Refit the trims and voicing** to smooth curves (tone_s23 and vt_s23m already exist), with a residual of ±3 dB per key at most. Fit them at both points or at an averaged point; they are fitted at the player alone today.
2. **Remove the per-key patches from the base and the page:**
   - fix27 (16);
   - c5Db and cs5Db (17, 18);
   - the dip fill (19–21);
   - bassFill (26) and breakBlend (27);
   - treble31 (29);
   - roomMove (30) and roomSeed (25);
   - trimSplit (32);
   - the cut (33–35);
   - a2Db and a3Db (36, 37);
   - onset (11);
   - the round-29 relevel.

   Keep them in the engine as diagnostics only if the tests need them.
3. **The damper taper (28=2).** Keep it as the owner's choice for now. Then replace it with one damper law across the keyboard (T60 rising smoothly towards the top of the damped range). Today's form patches one octave.

**What to keep:**
- the waveguide strings and the Stulov or power-law hammer core;
- the solo, impulse and voice-dump diagnostics;
- the blind protocol. Make its candidates structural, with large differences, and add at least one live, playable A/B on the page.

**Tests to add, each nulled:**
- **No clipping** at a ff chord.
- **Two-stage decay** at every key A0–C4: early faster than late by a stated margin.
- **Smoothness across the keyboard** of contact time, decay, p2 re p1, and trims (no neighbour step over a bound).
- **The sympathetic ring is independent of the listening point and any listener EQ.**
- **Idle and 16-voice cost natively,** against a Pi budget.

Drop the checks that assert a defect exists, and the ones that read stored JSON.

Scratch evidence for everything above is in /tmp/claude-0/s/311988095501/scratchpad/ (renders, voice dumps, impulse paths, scripts).

---

## Later additions, from the owner's tests on the page (sent to the orchestrator after this report)

- **The bass hardly decays: confirmed by ear.** This puts the frequency-dependent bass bridge first among the sound changes, with the headroom fix beside it.
- **No hum heard after releasing C2.** That is consistent: C2's after-ring is milder than C1's, D#1's or D#2's, and it sits around 65 Hz, which laptop speakers barely reproduce. Judge it on headphones.
- **The page can't reach the lowest octave, and switching the listening point restarts the sound.** Add octave buttons down to A0, and switch listening points by crossfading two engines, in round 33. The owner's ear is the study's instrument.
- **Clipping not yet tried.** Play a loud four-note chord around C3–C4 at full velocity.
