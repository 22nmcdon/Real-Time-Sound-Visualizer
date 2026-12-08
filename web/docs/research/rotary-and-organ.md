# Research: a drawbar tonewheel organ and a rotary speaker

Research the owner had done before and handed over on 8 Dec, kept as it was given apart from
this note. It is the input to the rotary speaker's design study (`web/docs/rotary-speaker.md`
once written) and, later, the organ's. Its numbers are its own sources', with its own caveats
about which are measured and which are enthusiasts' or its author's derivations; a design built
on it should say which it leans on.

One place where it and this repository's rule part company: its last recommendation offers
measured impulse responses of a cabinet as a route to directivity. Under the owner's rule
(recordings for measuring only), an impulse response is never shipped, filtered with or turned
into a table. Measuring a few numbers off one, and fitting a model's parameters to them, is fine.

---

## Modelling a Drawbar Tonewheel Organ and a Rotary Speaker: Published Numbers, Perceptual Priorities, Cheap DSP and Test Targets

The published record is good enough to pin down the parts of the sound that matter most: rotor speeds, the very different ramp times of the two rotors, the 800 Hz crossover, the scanner rate and depth, the gear-ratio tuning, foldback and the single-trigger percussion. It is thin on crosstalk levels, tonewheel distortion, key-click level and cabinet reflections. Those you will have to set by ear or measure yourself, and you should label them as model choices. Both CPU budgets are easy to meet. A shared 91-wheel oscillator bank, with each voice reduced to about 9–27 multiply-adds, keeps the organ under 0.1% of a core per voice. A two-path Doppler-delay speaker with a few early reflections runs at roughly 0.3–0.5% of a scalar core.

### TL;DR

- **Rotary speaker:** Wikipedia (citing Faragher 2011) gives the horn at "about 50 rpm for 'chorale' and 400 rpm for 'tremolo'" and the drum at 40 and 340 rpm, i.e. about 0.8/6.7 Hz and 0.67/5.7 Hz. John Fisher's measured Leslie 147 gave a 48/400 rpm horn and a 40/342 rpm drum. The horn reaches speed in about 1–2 s. The Leslie 147 service manual says the "lower rotor slows to chorale speed in approximately five to eight seconds", and technicians quote a similar 5–8 s for speeding up. The crossover is 800 Hz at 12 dB/octave. Model the horn with a Doppler delay plus angle-dependent level and EQ, the drum mainly as amplitude modulation, and use coincident virtual mics so the output sums cleanly to mono.
- **Organ:** tune the 91 wheels exactly from the 12 gear ratios × 20 rev/s × teeth (A = 440 Hz exact; worst G# −0.69 cents; the 1⅗′ drawbar ≈ +13.7 cents). Reproduce the foldback map and the per-key taper. Make percussion single-triggered, taken from the 4′ or 2⅔′ busbar, with the 1′ drawbar cancelled. For decay, the Hammond-Leslie FAQ (v1.4.2) says the "FAST decay should decay in about one second, the NORMAL decay... in about four seconds." Model key click as random multi-contact bounce rather than a fixed burst.
- **Scanner:** the Hammond service manual says the scanner is "driven at 412 revolutions per minute" by the synchronous generator motor (6.87 Hz). The same manual says V3 scans the whole LC line in about 1/14 s, giving "about 1-1/2%" frequency shift. The A-100 service manual says V2 and V1 scan "about half" and "about one third" of the line. Chorus mixes the scanned signal with the dry signal. The classic overdrive is mostly the Leslie's 6550 power stage being driven hard, not a preamp fuzz.

---

### 1. The Rotary Speaker

#### (a) Numbers, sources and short quotes

**Rotor speeds and ramps**

| Quantity | Value | Source | Short quote |
|---|---|---|---|
| Horn slow / fast; drum slow / fast (nominal) | ~50 / 400 rpm (0.83 / 6.67 Hz); 40 / 340 rpm (0.67 / 5.67 Hz) | Wikipedia "Leslie speaker" (secondary, cites Faragher 2011) | "treble horn rotates slightly faster than the bass woofer" |
| Measured Leslie 147 (middle pulley) | Horn 48 / 400 rpm; drum 40 / ~342 rpm | Hammond-Leslie FAQ 1.4.2 (John Fisher measurement) | "top rotor had a rotation speed of 400 RPM on Tremolo" |
| Conflicting measurement | Horn 409, drum 396 rpm fast; 48–49 rpm both slow | HammondWiki "Leslie Rotation Speed" (Sal Azz) | "Chorale speed is 48-49 rpm, for both upper and lower" |
| Measured 1967 Leslie 122 | Horn 48 / 388 rpm, drum 40 / 337 rpm. Horn slow→fast 1.25 s; drum slow→fast 5 s (both include the 122 relay delay). Horn fast→slow 1 s; drum fast→slow 7–8 s | Organ Forum, "delaware dave" (enthusiast) | "drum fast to slow: 7 to 8 seconds" |
| Drum deceleration spec | Lower rotor reaches chorale in ~5–8 s | Leslie 147 service manual (scan on Scribd) | "lower rotor slows to chorale speed in approximately five to eight seconds" |
| Modern factory "122-type" defaults | Horn rise 1.8 s, fall 2.4 s, 44 / 402 rpm. Drum rise 7 s, fall 5.5 s, 42 / 372 rpm | Leslie 122H/142H owner's manual (Hammond Suzuki) | "1.8[s] \| 2.4[s] \| 44[rpm] \| 402[rpm]" |
| Mechanism of the ramp difference | Same motor type; drum inertia lengthens the ramp; DC brake on some units | Henricksen, R-e/p, April 1981 | "drum's inertia makes it approach final speed over a much longer time" |

**Modulation, crossover, directivity, cabinet**

| Quantity | Value | Source | Short quote |
|---|---|---|---|
| Doppler law | Peak fractional shift = r·ω/c (approximately sinusoidal, far field) | Smith, Serafin, Abel, Berners, DAFx-02 | "approximately sinusoidal multiplicative frequency shift" |
| Doppler magnitude (enthusiast estimate) | ~10-inch horn at 360 rpm → ~2.9% ("nearly half a semitone") | North Suburban Hammond Organ Service | "frequency shift of roughly 2.9 percent" |
| Derived Doppler at fast speed | r = 0.15–0.25 m at 6.7 Hz → ±1.8–3.1% (±32–53 cents). The diffuser and frequency move the effective radius | Calculation from Smith et al.'s formula (the research's derivation) | — |
| Crossover | 800 Hz, 12 dB/octave, 16 Ω passive; 40 W tube amp | Henricksen 1981 | "a 12 dB per octave, 800 Hz unit" |
| Drum effect band | AM only above ~200 Hz, i.e. 200–800 Hz | Henricksen 1981 | "Frequencies lower than 200 Hz are probably uneffected" |
| Horn response and diffuser | ±5 dB from 400 Hz to 10 kHz. The diffuser makes the horn almost omnidirectional with "lobing"; without it, beamwidth narrows and the AM is "choppy" | Henricksen 1981 | "As the horn revolves, the sound will actually rise and fall" |
| Measured horn directivity | IRs at 15° steps (Golay codes). Below ~12 Bark, mostly level drop off-axis, HF falling faster. An angle-independent "base leakage" path arrives first | Smith et al. DAFx-02 | "the angle-dependence is primarily to decrease amplitude" |
| Cabinet reflections | Multiple reflections at different Doppler shifts. Modelled as extra write pointers plus a "very small room" reverb | Smith et al. DAFx-02 | "listener hears multiple reflections at different Doppler shifts" |
| Measurement-based model | Dense rotational IR sets for horn and drum (Leslie 44W), time-varying FIR | Herrera, Hanson, Abel, AES 127 (2009), preprint 7925 | "A discrete-time emulation of the Leslie speaker acoustics is described" |
| Efficient perceptual model | 4th-order Butterworth crossover at 800 Hz; AM floor α = 0.9; SDF lengths 4 (horn) and 3 (drum); 0.1 Hz detune between rotors | Pekonen, Pihlajamäki, Välimäki, DAFx-11 | "cutoff frequency at 800 Hz" |

**Recording practice**

| Practice | Detail | Source | Short quote |
|---|---|---|---|
| Close mono | One mic about 1 ft from the horn; closer makes AM and wind noise excessive | Henricksen 1981 | "severe amplitude-modulation effect becomes very annoying" |
| Studio examples | Ribbon about 8 in behind the top rotor plus U87 on the drum (Jay Mark). U67 pair 5 ft out, 10 ft apart (Allen Sides). Close U87s (Joe McSorely) | Henricksen 1981 | "The best way I know of recording a Leslie, however, is in stereo" |
| Coincident horn pair | XY on the horn panned hard left and right; drum mic in the centre | Shure, "Miking the Legendary Leslie Tone Cabinet" (Zach Mishur) | "collapses down to mono perfectly" |
| Generic layout | Stereo pair on the horn, drum mic panned centre | ProSoundWeb keyboard recording guide | "Put a mic with a good low end on the bottom speaker" |

#### (b) The three features that matter most perceptually

1. **Separate speeds and inertias for the two rotors.** The horn settles in about 1–2 s while the drum lags for 5–8 s, so for several seconds the beating between them keeps changing. Players use this deliberately, and every measured unit and factory manual shows it.
2. **Horn Doppler together with angle-dependent level and EQ, in phase.** Pitch peaks when the horn moves fastest towards you; level and brightness peak about a quarter-turn later, when it points at you. The cabinet's reflections each carry their own Doppler shift, which is where the "chorus" comes from.
3. **The drum as a low-mid throb, not a vibrato.** Below about 200 Hz the drum does almost nothing, and between 200 and 800 Hz it is mostly AM. Giving the drum strong Doppler is a common giveaway of a fake.

#### (c) Cheap real-time implementation (budget: well under 1% of a core)

Assume 48 kHz and a conservative 1 scalar op per cycle on a 3 GHz core. That gives about 62,500 ops per sample per core, so 1% ≈ 625 ops/sample.

1. **Crossover.** Use a Linkwitz-Riley 4th-order split at 800 Hz (2 biquads LP + 2 biquads HP), which sums flat. Optionally use a 2nd-order version to match the 12 dB/octave passive network. About 36 ops.
2. **Rotor kinematics.** Model each rotor as a first-order (exponential) approach of angular speed to its target, with separate time constants for rise and fall. Starting points: horn τ ≈ 0.4–0.6 s; drum τ ≈ 1.5–2.5 s, giving about 5–8 s to settle within a few percent. Integrate angle at control rate (every 16–32 samples) and interpolate. About 6 ops/sample amortised.
3. **Horn.** Use one de-interpolating write per path into a shared delay line per mic, following Smith et al.'s multiple-write-pointer structure. The delay is the source-to-mic distance divided by c, so Doppler comes out exactly from the geometry. Paths: direct plus 3 first-order cabinet reflections (image sources off the louvre and side walls). Each path has a gain and a one-pole lowpass whose coefficient is looked up from angle, fitted to Smith's finding that below 12 Bark it is mostly a level drop with faster HF loss. About 15 ops per path × 4 paths × 2 mics ≈ 120 ops.
4. **Drum.** Per mic: a short modulated delay with less than 1 ms excursion (a little phase motion near the crossover, per Henricksen), an AM gain and a modulated one-pole lowpass. About 35 ops for two mics.
5. **Cabinet and room tail.** A 4-line FDN tuned as a "very small room" (Smith et al.) with a Hadamard mix and one-pole damping. About 40 ops.
6. **Amp.** A 2×-oversampled static waveshaper for the power stage (see §4). About 40 ops.

**Total: about 280–320 ops/sample**, i.e. 0.45–0.5% of a scalar core, or about 0.15% with 4-wide SIMD over the paths. The SDF alternative (Pekonen et al.: 7 first-order allpasses plus 2 AM multiplies) is cheaper still, under 50 ops. But its "delay" is frequency-dependent and does not follow the r·ω/c law, so expect it to fail the Doppler test in (d).

**Mono compatibility.** Make the two virtual mics coincident: the same delay-line read positions with different polar weights, i.e. an XY or M/S virtual pair. Then L and R carry the same Doppler phase and L+R has no moving comb filter. Spaced virtual mics give each channel a different time-varying delay, and in mono that produces a sweeping comb, the same problem engineers warn about with spaced pairs. If you offer a "spaced" option, high-pass the side difference or keep spacing under about 20 cm, and run the mono test below on it.

#### (d) Objective measures to hold the model to

- **Speed and ramp test.** Feed a 2 kHz sine (horn only) and a 400 Hz sine (drum only) and track the AM envelope period. Pass if the steady state is within ±3% of the chosen target (e.g. horn 0.80/6.70 Hz, drum 0.67/5.70 Hz), the horn reaches 90% of fast speed in 1.0–1.8 s, and the drum takes 4–7 s up and 5–8 s down. These bands span the measured 122, the 147 service manual and the 122H factory defaults.
- **Doppler test.** Estimate the instantaneous frequency of a 3 kHz sine through the horn path (Hilbert transform). The peak deviation must equal r·ω/c for your chosen r within ±10%, be close to sinusoidal at the rotor rate, and peak about 90° of rotation before the level maximum.
- **Drum band test.** AM depth at 100 Hz should be at least 10 dB smaller than at 500 Hz, and FM at 400 Hz should be under 1/5 of the horn's FM at 3 kHz.
- **Crossover test.** The static response with rotors stopped should be −6 dB per branch at 800 Hz ±5%, with skirts of 12 dB/octave (for a passive-network emulation) or 24 dB/octave (LR4).
- **Mono test.** With pink noise in and rotors fast, compute the 1/3-octave spectrum of (L+R)/2 against (L or R) over a 10 s window. The worst band deficit should be under 2 dB for the coincident setting.
- **Against measured data.** If you can license or obtain the Herrera/Hanson/Abel angle-dependent IR sets, compare your per-angle magnitude responses in Bark bands; a target of under 3 dB RMS error is reasonable.

#### (e) What is uncertain

- **Speeds vary from unit to unit and are adjustable by design.** The horn has a 3-step pulley, and belt type and tension matter; reported fast horn speeds run 388–409 rpm. One report has the drum at 396 rpm fast, nearly equal to the horn, which conflicts with the usual ~340 rpm. Leslie motors are AC induction types whose speed "is determined by the 60 Hz frequency input" (Henricksen), so 50 Hz-mains units should run slower. That is the research's inference; it found no published 50 Hz measurement.
- **Ramp times are mostly enthusiast stopwatch figures,** and the 122 adds a relay delay that the 147 lacks. The factory figures for the modern 122H are a reproduction's settings, not measurements of a vintage cabinet.
- **There are no openly published numbers for horn radius or effective radiation radius.** Henricksen notes that without the diffuser, high frequencies radiate from further down the throat (a smaller radius, so less FM). Doppler depth is therefore a derived quantity with about ±30% uncertainty.
- **Cabinet reflections and drum directivity have not been published openly in numeric form.** Smith et al. deferred them; Herrera et al. measured them, but the data sit behind the AES paywall. Wood resonance differs between cabinets (Henricksen).
- **Pekonen's 2 Hz slow / 6 Hz fast and α = 0.9 were chosen to sound pleasant,** not measured. Do not treat them as hardware data.

---

### 2. Key Click and Percussion

#### (a) Numbers, sources and short quotes

| Quantity | Value | Source | Short quote |
|---|---|---|---|
| Click mechanism | Nine key contacts don't close simultaneously, plus contact bounce; dirty contacts make it worse | Electric Druid, "Technical aspects of the Hammond Organ" (enthusiast) | "nine key contacts not shutting simultaneously, and contact bounce" |
| Click depends on touch | Bounce behaviour changes with velocity and type of touch; the click is perceptible | Moro, McPherson, Sandler, JASA 142(5):2808–2822 (2017) | "the velocity, the type of touch... affect different characteristics" |
| Click history | Considered a defect at first; Hammond tried to reduce it with filtering | Wikipedia "Clonewheel organ" (secondary) | "key click was considered to be a design defect" |
| Click as perceptual approximation | 6th harmonic with fast attack and a 70 ms decay to zero | Pekonen et al., DAFx-11 | "adding the sixth harmonic component with an additional amplitude envelope" |
| Click burst model (open-source clone) | Burst length 12.5–62.5% of 128 samples (≈0.3–1.7 ms at 48 kHz); random attenuation 0.5 on close, 0.25 on release | setBfree man page (Kilander/Gareus) | "The maximum length of a key-click noise burst" |
| Percussion source and trigger | 2nd or 3rd harmonic; single-triggered from the all-keys-up state; uses the 9th (1′) busbar contact as the trigger | Hammond-Leslie FAQ 1.4.2 | "triggered only when a note is depressed from an all-keys-up state" |
| Percussion decay | Fast ≈1 s, normal (slow) ≈4 s; adjustable on the preamp | Hammond-Leslie FAQ 1.4.2 | "FAST decay should decay in about one second" |
| 1′ cancel | With percussion on (B preset), the 1′ drawbar is silent | Hammond B-3 owner's manual (Hammond Suzuki reissue) | "When percussion is activated the 1' Drawbar does not sound" |
| Drawbar level drop at NORMAL | Drawbars drop about 3 dB when percussion is set to NORMAL volume (B-3, C-3, A-100, RT-3) | Hammond SK/Drawbars & Percussion manual | "Drawbars will be reduced by -3db (-3 decibels)" |
| Percussion key tracking | B-3/A-100 percussion tapers off slightly at higher notes | Hammond XK-2 Quick Features Guide | "Percussion sounds would taper off slightly at higher frequencies" |
| Percussion harmonics | SECOND = 4′ pitch; THIRD = 2⅔′ pitch (octave plus a fifth) | Hammond B-3 owner's playing guide (Anaphonic copy) | "percussion pitch is up an octave and a fifth" |

#### (b) The three features that matter most perceptually

1. **Single-trigger behaviour.** Legato runs get no new "ping"; detached playing re-strikes it. Musicians play around this, so getting it wrong is obvious immediately.
2. **Percussion decay and the drawbar trade-off.** The fast (≈1 s) versus slow (≈4 s) decay, the 1′ cancel, and the roughly 3 dB drop in drawbar level at NORMAL all shape the classic "888000000 + 3rd, fast, soft" jazz sound.
3. **A click that varies from note to note and with velocity.** Nine contacts bouncing at slightly different times, so no two onsets are identical. A fixed sampled-style burst sounds machine-like. Release clicks are quieter than attack clicks.

#### (c) Cheap real-time implementation (organ budget: under 0.1% per voice ≈ 62 ops/sample)

- **Click via per-contact gating, not added noise.** Keep the 9 drawbar contributions per voice separate for the first ~2–5 ms. For each contact, draw a random closure time (a 0–3 ms spread that scales inversely with key velocity) and a short random bounce pattern of 2–5 on/off toggles within about 0.3–1.7 ms, matching setBfree's burst range. Gating a sine abruptly produces broadband transients by itself, which is the real mechanism. Cost: 9 gate multiplies plus an LFSR random number per sample during the attack only, about 15 ops/voice while active and 0 afterwards. Add a gentle fixed lowpass (one-pole, around 5–8 kHz) on the summed click component so clicks are less glassy. That filter is shared, not per voice.
- **Percussion is one shared envelope per manual, not per voice.** Sum the 4′ (or 2⅔′) wheel contribution of every held upper-manual key into a "percussion bus", already available from the voice loop at 1 MAC/voice. Multiply by a single exponential envelope that retriggers only when the held-key count goes from 0 to ≥1. For "fast ≈1 s" and "slow ≈4 s" to inaudibility, assume roughly a 60 dB fall: τ ≈ 0.145 s and ≈0.58 s respectively. Cost is about 3 ops per sample globally.
- **Couple the switches as the organ does.** Percussion ON forces the 1′ drawbar to zero (stock B-3) and steals the 9th contact. NORMAL applies −3 dB to the drawbar bus; SOFT reduces percussion level without the drop. Apply slight key tracking (a few dB lower over the top octaves).

#### (d) Objective measures

- **Single-trigger test.** Play a legato C–D–E (overlapping); exactly one percussion onset should appear (measure the envelope of the 2nd/3rd-harmonic band). Play the same notes detached; three onsets should appear.
- **Decay test.** Hold one note with drawbars in. Time from onset to −60 dB re peak should be 0.8–1.3 s (fast) and 3–5 s (slow), from the FAQ figures. Fit an exponential; the residual should be under 1 dB.
- **Interlock test.** Percussion ON → no 1′ partial (it should be more than 60 dB down). NORMAL versus SOFT → drawbar bus level differs by 3 ± 0.5 dB.
- **Click variability test.** Over 50 repeated onsets at fixed velocity, the 2–10 kHz onset energy in the first 5 ms should vary (standard deviation ≥ 2 dB), with no two onsets bit-identical. Mean click energy should rise with velocity, the direction Moro et al. report. Their paper is the right reference for designing a listening test against your click model.

#### (e) What is uncertain

- **No published dB level for click relative to tone, and no measured click spectrum,** in any primary source found. The setBfree numbers are model parameters, and Pekonen's 6th-harmonic trick is perceptual. Click level depends heavily on contact condition and busbar lubrication, so per-key variation is real but unmeasured.
- **Percussion decay figures ("about one second", "about four seconds") are technician rules of thumb** for audible decay, not time constants, and they are adjustable on the preamp. Do not borrow the L-100 spinet's figures (under 0.5 s and 3 s); that is a different circuit.
- **The exact −3 dB drawbar drop** is stated by modern Hammond reissue manuals as replicating the B-3. The vintage drop depends on the matching-transformer resistor network (the FAQ describes a jumper that removes it), so it varies between units.

---

### 3. The Tonewheels

#### (a) Numbers, sources and short quotes

| Quantity | Value | Source | Short quote |
|---|---|---|---|
| Frequency formula | F = 20 rev/s × teeth × (driving/driven); A = 20·16·88/64 = 440 Hz exactly | Electric Druid (enthusiast, consistent with gear tables) | "The As are the only notes... agree exactly with the equal tempered scale" |
| Gear pairs | C 85/104, C# 71/82, D 67/73, D# 105/108, E 103/100, F 84/77, F# 74/64, G 98/80, G# 96/74, A 88/64, A# 67/46, B 108/70 | Electric Druid; also quadibloc and Goodeve tables | "a C of about 261.54 Hz is produced by a gear with 85 teeth" (quadibloc) |
| Cents error per pitch class | Worst G# −0.707, F −0.681, C# −0.684; D +0.200 (relative to the 12-TET reference used) | Xenharmonic Wiki "Just Hammond" | "The whole set of frequency ratios is fixed by the design" |
| Top octave | 192-tooth wheels (256 impossible); C# about +1.93 cents | Electric Druid | "the C# is the farthest off pitch, about 1.93 cents sharp" |
| Drawbar ratios | Sub-3rd 1.49882, 3rd 2.99765, 5th 5.04094, 6th 5.99529 | Electric Druid | "Hammond doesn't use a true equal temperament tuning" |
| 1⅗′ detune | About +13.7 cents against a true 5th harmonic | Werner & Abel modal-processor patent (US 10,199,024) | "The 19th is approximately 13.686 cents sharp" |
| Wheel counts | 12 each of 2, 4, 8, 16, 32, 64 and 128 teeth, plus 7 of 192; 91 total; range 32.69 Hz–5924.62 Hz | Münster & Pfeifle, ISMA 2019 (measured Model A); Electric Druid | "the wheels have different numbers of teeth, ranging from 2 to 192" |
| Foldback | 109 tones needed versus 82 or 91 available. Top harmonics reuse a lower octave. The bottom octave of 16′ repeats the next octave on B-3/C-3 (BV/CV and later) | Hammond-Leslie FAQ 1.4.2 | "certain outputs are reused for the upper harmonics" |
| Foldback map (B-3) | 16′: wheels 13–24 repeated in the bottom octave. 1′ (8th harmonic) repeats from wheel 44 upward. The top C contains wheels 80 and 85 three times | Electric Druid | "if you play the top C, it actually includes two of the same tones" |
| Low-octave waveform | Wheels 1–12 are "complex", enriched with odd harmonics (pedal only on B-3) | Hammond-Leslie FAQ, quoting the Service Manual | "a fundamental tone that is enriched with the odd-number harmonics" |
| Low-octave model levels | Truncated-square model: 3rd at −9.5 dB and 5th at −14.0 dB re fundamental (derived from their Eq. 10; model, not a measurement) | Werner & Abel, Applied Sciences 6(7):185 (2016) | "strong 3rd and 5th harmonics, making them closer to square waves" |
| Departure from sine | Measured output "approximately sine-like" with strong AM from wheel wobble; FEM output 40 mV peak, "slightly toothed" | Münster & Pfeifle, ISMA 2019 | "approximately sine-like and has strong amplitude fluctuation" |
| Wheel filtering | LC filters on wheels 49–91 (capacitor plus transformer inductor); 0.255 µF on 49–54, 0.105 µF on 55–91 (enthusiast measurements) | Stefan Vorkoetter (stefanv.com); Organ Forum | "filters for tones #49 to #91 consist of a capacitor and an inductor" |
| Crosstalk geometry | Wheels sharing a compartment (same driven gear, 4 octaves apart) leak into each other | Electric Druid | "harmonic leakage either four octaves above or below" |
| Crosstalk level (model) | setBfree default compartment, terminal-strip and wiring crosstalk = 0.01 (about −40 dB if read as linear amplitude); a port describes leakage "down to −60 dB" | setBfree man page; R-Jeb/setBfree-fm1 (enthusiast) | "Crosstalk between tonewheels in the same compartment" |
| Crosstalk level (paper) | Swept as a free parameter at −24 to −6 dB for effect design (not measured) | Werner & Abel 2016 | "Crosstalk amplitudes of −∞, −24, −18, −12, and −6 dB are simulated" |
| Generator output taper | 3.2–8 mV per wheel, rising about 2 dB/octave above ~250 Hz | HammondWiki "Tone Wheel Generator Output Levels" (Alan C. Young report) | "varying from 3.2 to 8 mV" |
| Manual taper | Per-key, per-drawbar resistance wires (introduced 1937); setBfree's table spans −10 to +7 dB | Organ Forum; R-Jeb/setBfree-fm1 port | "The manual tapering scheme was introduced sometime in 1937" |
| Key-count compression | Gain drop as more keys are held: 1.2 dB for 2 keys up to 9 dB for 61 (setBfree model) | R-Jeb/setBfree-fm1 README (enthusiast port) | "the gain drop when many keys are held" |
| Wheel AM | Small sinusoidal AM at the wheel/shaft rotation rate models eccentricity | Pekonen et al., DAFx-11 | "rotating disks cannot be constructed to be perfectly symmetric" |

#### (b) The three features that matter most perceptually

1. **Gear-ratio tuning with shared, phase-locked wheels.** Drawbar partials are not exact harmonics: the 1⅗′ is about 13.7 cents sharp and the fifths are slightly off. So the mixed waveform drifts slowly from cycle to cycle, which Electric Druid identifies as the difference from a static wavetable. When two keys use the same wheel they add coherently, which independent per-voice oscillators get wrong.
2. **Foldback and taper.** The top octave sounds "thinner and brighter" because high drawbars fold back, and the bottom 16′ repeats. The per-key and per-drawbar taper (3.2–8 mV generator contour plus manual resistance wires) shapes the fat 4th and 5th octaves.
3. **Low-level dirt:** crosstalk from the compartment partner, the slight non-sine shape of unfiltered or complex wheels, and the compression ("signal robbing") when many keys are down. Each is small, but together they give the "alive" quality reviewers ask for in clonewheels.

#### (c) Cheap real-time implementation (under 0.1% per voice ≈ 62 ops/sample)

- **One global bank of 91 wheel oscillators,** not 9 oscillators per voice. Each wheel is a phase accumulator (double-precision or 64-bit integer, frequency exact from the gear formula) reading a 2048-point single-cycle table. Most wheels use a sine table. Wheels 1–12 use a table with a −9.5 dB 3rd and −14 dB 5th (Werner & Abel's model), and the unfiltered top wheels can use a table with about 1–3% 2nd/3rd harmonic as a tunable choice. Cost: about 5 ops per wheel, but only for wheels currently referenced by sounding keys (typically 30–60), so about 150–450 ops/sample globally. With 8-wide SIMD that falls to about 20–60 op-equivalents. Shared across all voices, this is about 0.03–0.08% per voice at 10 voices.
- **Per voice: a precomputed contribution list.** This is setBfree's approach. For each key and drawbar, store (wheel index, gain), where the gain already includes the manual taper, the foldback (a different wheel index) and 1–2 crosstalk entries (compartment partner and wiring neighbours at −40 to −60 dB). At voice-on the list is expanded into a per-voice sparse vector. Each sample costs 9 MACs without leakage, or about 27 with two leakage terms per contact, plus the drawbar multiply. About 15–35 ops per voice is 0.025–0.055% of a core, well under budget.
- **Compression.** Apply a smoothed gain from the number of held keys (lookup table, e.g. 0 dB at 1 key down to −9 dB at 61). This is global and costs about 2 ops.
- **Wheel AM.** Add an optional 0.5–2% AM per shaft at the shaft rotation rate (20 Hz × ratio), applied per wheel in the bank, not per voice. +2 ops per active wheel.

#### (d) Objective measures

- **Tuning test.** Render each of the 91 wheels alone for 10 s and estimate frequency to better than 0.001 Hz. Every wheel must match 20 × teeth × ratio to within 0.01 cents (A wheels exactly 440 × 2ⁿ Hz, G# about −0.69 cents, top C# about +1.93 cents).
- **Foldback test.** Reproduce the FAQ's purchase-check procedure in software. With drawbar 1 only, the bottom octave of keys must output the same wheels as the next octave up. With drawbar 9 only, the keys from C (2nd octave) up to the top F# must rise, and then repeat. Assert the exact wheel index per key and drawbar against Electric Druid's foldback table.
- **Taper test.** With all drawbars at 8 and one key at a time, the RMS of each wheel's contribution should follow your declared taper curve to within ±0.5 dB. The generator contour should rise about 2 dB/octave above about 250 Hz across 3.2–8 mV if you adopt the Young contour.
- **Coherence test.** Play two keys that share a wheel (e.g. C3 with 4′ and C4 with 8′). The shared partial must be 6.0 dB louder than either alone (coherent sum), not 3 dB.
- **Crosstalk floor.** With one wheel driven, the spectrum must show its compartment partner (4 octaves away) at your declared level (e.g. −40 ± 1 dB) and nothing else above −80 dB.

#### (e) What is uncertain

- **Crosstalk level.** No peer-reviewed or factory measurement in dB was found. The "−40 dB" figure appears only as the research's reading of setBfree's 0.01 default, Werner & Abel's −24 to −6 dB values are illustrations, and Pekonen et al. say the leakage pattern depends on wheel ordering. Real units vary with age and calibration.
- **Departure from sine.** There are no measured per-wheel 2nd/3rd-harmonic levels for the main 79 wheels. Münster & Pfeifle measured a 1938 Model A and report only qualitative "slightly toothed" output plus wobble AM. The complex low wheels' harmonic levels are modelled, not measured, and Werner & Abel's paper is internally inconsistent about whether it is one or two octaves.
- **Output table provenance.** Hammond technicians on the Organ Forum dispute whether the service-manual output-level table is an official standard or a ballpark figure. Ageing wax-paper filter capacitors change the outputs of wheels 49–91.
- **Model differences.** Foldback differs by model and serial number: early 91-wheel consoles have no bottom foldback, and 82-frequency generators fold the lowest 9 notes. Choose B-3/C-3 behaviour explicitly.
- **Phase relationships.** These are "fixed-but-not-fixed" because of the generator's spring couplings (Electric Druid). The perceptual effect is not quantified.

---

### 4. Scanner Vibrato/Chorus and Preamp Overdrive

#### (a) Numbers, sources and short quotes

| Quantity | Value | Source | Short quote |
|---|---|---|---|
| Scanner rate | 412 rpm, synchronous with the generator motor (6.87 Hz); 16 stator plates | Hammond service manual (Benton Electronics transcription) | "driven at 412 revolutions per minute" |
| Rate commentary | 411.94 rpm, i.e. 6.87 Hz; later H-100/X-66 used 360 per minute | North Suburban Hammond Organ Service (enthusiast) | "Running a vibrato at 412 per minute is 6.87 per second" |
| Rate conflict | The paper models the rotor at "≈ 6 Hz" | Werner, Dunkel, Germain, DAFx-16 | "driven at a constant rate of ≈ 6 Hz by a synchronous motor" |
| Depth (V3) | Whole line scanned in about 1/14 s, giving about 1.5% frequency shift up then down | Hammond service manual (Benton) | "about 1-1/2% decrease in frequency" |
| V1/V2 | V2 about half the line, V1 about a third. The Ken Griffin page says roughly 60% and 30% | Benton manual; theatreorgans.com (Ken Griffin) | "about half of it for #2, and about one third for #1" |
| Chorus | Scanned signal mixed with an unshifted part across a series resistor; shorted for vibrato | Hammond service manual (Benton) | "vibrato output signal is mixed with a portion of signal without vibrato" |
| Line | Coupled-coil type, 18 sections (earlier 25); LC low-pass sections | Hammond service manual (Benton) | "requires only 18 sections to give the same amount of vibrato" |
| Ladder values (late B-3) | L = 500 mH (×18); C = 0.004 µF (C18 = 0.001 µF); Rt = 15 kΩ; Rc = 22 kΩ; 19 taps | Werner, Dunkel, Germain, DAFx-16 | "the circuit's 36 reactances create magnitude responses with numerous salient features" |
| Tap tables | V1/C1: taps 1–9. V2/C2: 1,2,3,5,7,9,11,12,13. V3/C3: 1,2,4,7,10,13,16,18,19 | Werner et al. DAFx-16 (Table 2) | "The setting (V1/V2/V3/C1/C2/C3) controls these switches" |
| Scanner interpolation | Crossfade between two plates in proportion to overlap area, i.e. linear interpolation (not allpass) | Werner et al. DAFx-16 | "the scanner... essentially implements linear interpolation" |
| Total delay | About 1 ms; triangle-like scan 1→9→1 | Electric Druid | "It can produce only a very short delay of around 1mS" |
| Sweeping low-pass | Line also acts as a moving low-pass, with amplitude ripple | Hammond-Leslie FAQ 1.4.2 | "the vibrato... also acts as a sweeping low-pass filter" |
| Derived per-section delay and cutoff | √(LC) = 44.7 µs per section → 18 sections ≈ 0.80 ms. Ladder cutoff 1/(π√LC) ≈ 7.1 kHz. 0.80 ms swept in 1/14 s ≈ 1.1% shift, consistent in order of magnitude with the manual's 1.5% | The research's calculation from Werner's component values | — |
| Overdrive source | Leslie amplifier distorts at high volume ("growl") | Smith et al., DAFx-02 | "the Leslie amplifier distorts at high volumes, producing a pleasing growl" |
| Amp | 40 W tube amp with 6550 output tubes | Henricksen 1981 | "a warm rich distortion like nothing you've heard" |
| Where the distortion is | AO-28 preamp drive trimmer sets the level into the Leslie; the classic growl comes mostly from the 6550s; preamp distortion is "buzzy" | Hammond-Leslie FAQ 1.10.3; Music Player Network forum (enthusiast) | "The classic Hammond/Leslie overdrive is all in the 6550s" |
| Hard-ish clipping | 6550s stay clean until a threshold, then clip fairly hard | Music Player Network forum (enthusiast) | "6550s will stay undistorted with more power until you exceed a certain threshold" |
| Preamp response measured | Organ preamp transfer function measured with a 2 Hz–20 kHz sweep at 0 dBu (figure only) | Moro et al., JASA 2017 (Fig. 3) | "Transfer function of the organ preamplifier" |

#### (b) The three features that matter most perceptually

1. **The fixed 6.87 Hz rate with a triangle-like delay sweep.** The scan goes 1→9→1 per revolution, giving near-constant pitch offsets of ±(0.5–1.5)% that switch abruptly at the ends rather than a sinusoidal wobble. This is why a standard digital chorus does not sound right.
2. **The C3 chorus: dry plus scanned.** Mixing an unmodulated copy with the scanned line gives the shimmering, slightly out-of-tune "celeste" texture plus moving comb filtering. C3 is the default jazz and gospel setting.
3. **The line's colouration.** Each tap is low-passed and rippled, and linear scanner interpolation adds its own lowpass and AM. This produces the slight dulling and amplitude flutter the FAQ calls a "sweeping low-pass".

For overdrive the three features are: a soft-knee but fairly abrupt power-stage compression on chords; level-dependent onset, so that pushing the 16′/8′ drawbars in two clicks cleans it up (the FAQ's adjustment test); and the crossover sending the distortion products of low notes into the horn, which spreads them with Doppler.

#### (c) Cheap real-time implementation (global, after the voice mix, so not per voice)

- **LC line, simplified.** Approximate each of the 18 sections with a second-order lowpass-plus-allpass section. A bilinear-transform discretisation of a single LC section, warped at about 7 kHz as Werner et al. do, costs about 5–9 ops. That is 18 × 9 ≈ 160 ops/sample, exposing the 19 node signals. The full WDF of Werner et al. models loading exactly at roughly 2× this cost; it is optional.
- **Scanner.** Compute the rotor angle at 6.87 Hz. Map the angle to a pair of adjacent "plates" (16 positions → 9 terminals, there and back) using the tap table for V1/V2/V3, then crossfade linearly: out = η·v_a + (1−η)·v_b, about 6 ops. For chorus, add the dry path: out_C = g_d·x + g_s·scanned, with g_d chosen so that C3 sounds close to an equal mix (an unspecified ratio; tune by ear or against a recording).
- **Overdrive.** Model the preamp as a clean gain with a fixed tone filter. Model the power stage as a 2×-oversampled odd-symmetric soft-clip (e.g. tanh or a cubic-then-hard curve, about 15 ops). Add a small DC-bias term (about 2–5% of full scale) before the curve for push-pull mismatch, so a little 2nd harmonic appears, plus a one-pole supply-sag envelope modulating the drive (about 5 ops). Put the overdrive before the crossover, which is where the Leslie amp sits.
- **Total:** about 200 ops/sample (≈0.3% of a scalar core), shared by all voices.

#### (d) Objective measures

- **Rate test.** Through V3, track the instantaneous frequency of a 1 kHz sine. The fundamental modulation period should be 145.6 ms ±0.5% (6.87 Hz).
- **Depth test.** The peak-to-peak instantaneous frequency deviation at V3 should be about ±1.5% (±26 cents), with V2 ≈ 0.5× and V1 ≈ 0.33× of V3 (±20% tolerance, given the service manual's "about"). Check that the frequency-versus-time trace is trapezoidal or triangle-derived (a near-flat offset during each half-scan) rather than sinusoidal.
- **Line response test.** With the scanner frozen at each of the 19 taps, compare the magnitude response with a SPICE simulation of Werner's component values, which their paper uses as ground truth. Target under 1 dB error below 5 kHz and a correct cutoff near 7 kHz.
- **Chorus test.** The C3 output spectrum of a steady sine should show a stationary carrier plus sidebands at ±6.87 Hz multiples, and the dry-to-wet level ratio should match your declared mix within 0.5 dB.
- **Overdrive test.** Sweep a 200 Hz sine from −20 to +10 dB relative to your clip threshold and plot THD and H2/H3. Pass if H3 dominates (H3 > H2 by at least 6 dB) at onset, consistent with push-pull, and THD rises from under 1% to over 10% within about 6 dB of drive, matching the "clean until a threshold, then fairly hard" description. Run the FAQ test too: a registration at the edge of breakup must clean up when the 16′ and 5⅓′ drawbars are pushed from 8 to 6.

#### (e) What is uncertain

- **Scanner rate conflict.** The service manual gives 412 rpm, i.e. 6.87 Hz; Werner et al. write "≈ 6 Hz". Electric Druid rounds to 7 Hz, and Pekonen et al. describe a "five Hertz" tremolo, which applies to early tremulant models, not the scanner. Use 6.87 Hz for 60 Hz B-3s. Rates on 50 Hz export organs depend on their motor and gearing, and the research did not verify them.
- **Depth.** The 1.5% figure is "about", the V1/V2 fractions differ slightly between sources (half and a third, versus 60% and 30%), and different line generations (25 versus 18 sections, capacitor versus resistor dividers) behave differently. Scanner plate wear and dendrite growth cause "motorboating" in real units.
- **Chorus mix ratio and preamp gain staging** are not published numerically in the open sources found.
- **Overdrive harmonic balance.** The even/odd balance is inferred from push-pull theory and forum descriptions, not from a published THD measurement of a Leslie 122 or 147 amp. Sources also disagree on where the distortion arises (6550s, preamp, or the horn driver's phenolic diaphragm), so treat amp voicing as an open, listen-tested parameter.

---

### Recommendations

1. **Build the tonewheel bank first and hold it to the exact-frequency, foldback and coherence tests.** These are fully specified by public data and are where most clones are verifiably right or wrong.
2. **Treat crosstalk, wheel distortion, click level, chorus mix and amp voicing as declared, documented model parameters,** with defaults from setBfree and Werner & Abel. Expose them so users can match their own reference organ; there are no published measurements to defend a single "correct" value.
3. **For the Leslie, use geometric Doppler delay lines rather than spectral-delay filters.** The delay-line approach passes a physically defined Doppler test at about 0.5% of a core. SDFs are cheaper but cannot be checked against r·ω/c.
4. **Use virtual coincident mics by default and ship the mono test as a regression test.**
5. **If you want measured cabinet and drum directivity, the Herrera/Hanson/Abel AES paper (preprint 7925) and your own IR measurements of one cabinet** (at 15° steps, following Smith et al.) are the only routes; both are permitted, since measurements are not shipped samples. *(See the note at the top: under this repository's rule, measurements only, never a shipped or filtered-with response.)*

### Caveats

- Several key numbers come only from enthusiast sources: ramp times, the Doppler estimate, filter capacitor values, overdrive location and setBfree's parameters. They are labelled as such above.
- The derived values (Doppler range, LC delay and cutoff, percussion time constants, CPU op counts) are the research's calculations, given so they can be checked; they are not published measurements.
- CPU estimates assume 48 kHz and 1 scalar op per cycle on a 3 GHz core. Real cost depends on memory access, SIMD use and denormal handling.
