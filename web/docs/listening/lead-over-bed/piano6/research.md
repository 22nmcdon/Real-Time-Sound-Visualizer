<!-- The owner's third piano research, 7 Dec, kept as received. Asked for after round 4: the sustain pedal,
the dampers and re-striking a sounding string; touch and dynamics; stretch tuning against an equal-tempered bed.
It is research, not a measurement of this repository: its figures are the papers', its recipes suggestions. -->

# Pedals, Touch and Stretch Tuning for a Physically Modelled Grand: Measured Data and Cheap Real-Time Designs

The short answer: keep every key on its own persistent strings, so that re-strikes, sympathetic resonance and damping all follow from the physics. Map MIDI velocity to hammer velocity with a logarithmic curve fitted to the Bösendorfer SE map. Do not add any action delay to live play. Ship stretch tuning, generated from your own per-key inharmonicity, and pair it with an exportable tuning table for layering. The published measurements are good on action timing, velocity maps and the qualitative behaviour of pedal and damper. They are thin on per-register numbers for sympathetic resonance, damper fall time and dynamic range, so fit those parameters to your own analysis of real-piano recordings and treat the published figures as sanity bounds.

## TL;DR

- **Pedal, dampers, re-strikes.** The sustain pedal lengthens decay mainly in the middle register, by roughly 2–5 s; bass and treble decay times barely change. It also adds beating and a "reverberant" residual. A shared bank of string-register resonators, fed from the bridge sum, reproduces this for a few per cent of one core. Re-strikes must hit the same strings, with the hammer acting on the string's current velocity. Never spawn a fresh voice.
- **Touch and dynamics.** Real actions map hammer velocity to MIDI logarithmically. The Bösendorfer SE map used by Goebl & Bresin is MIDI = 52 + 25·log2(FHV). Human hammer velocities run from about 0.18 to about 7–8 m/s, a span of about 60 dB of peak SPL near the strings. The higher the pitch, the louder the note at the same MIDI velocity. Finger-to-sound travel time is 20–230 ms in a real action, but a playable plugin should not reproduce it. The target is ≤10 ms total latency with ≤1 ms jitter.
- **Stretch tuning.** Typical stretch reaches about −30 cents in the low bass and about +30 cents in the high treble, with roughly ±5 cents in the midrange. Most of it is driven by string inharmonicity, and a smaller, register-dependent part is the perceptual octave-enlargement preference. For layering, the industry practice is a selectable "flat" (equal-temperament) piano, or stretching the layered synth. Do both: ship a flat mode and export your per-key tuning so external synths can follow it.

---

## 1. Sustain pedal, dampers and re-striking

### 1a. Measured numbers

| Quantity | Value | Source (with link) | Short quote |
|---|---|---|---|
| Effect of full pedal on decay, by register | Longer decay of partials in the middle register only; no increase in bass or treble | Lehtonen, Penttinen, Rauhala & Välimäki, JASA 122(3):1787–1797 (2007), doi 10.1121/1.2756172 — https://research.aalto.fi/en/publications/analysis-and-modeling-of-piano-sustain-pedal-effects/ | "The sustain pedal is found to increase the decay time of partials in the middle range of the keyboard, but this effect is not observed in the case of the bass and treble tones." |
| Size of the mid-register decay extension | 2–5 s | Parncutt & Goebl, Oxford Handbook of Music Performance vol. 2 (2022), summarising Lehtonen 2007 | "The use of the sustaining pedal extends the prerelease decay only in the middle register by 2–5 seconds" |
| Residual (sympathetic) energy | Increased when the string register is free; no dB figure in the accessible text | Lehtonen et al. 2007 (abstract); Zambon, Lehtonen & Bank, DAFx-08 — http://legacy.spa.aalto.fi/dafx08/papers/dafx08_37.pdf | "as the string register is free to vibrate, the amount of sympathetic vibrations is increased"; "the energy of the residual signal is increased" |
| Lehtonen 2007 synthesis model | Reverberator built from 12 string models tuned to the lowest notes, with dispersion filters | Lehtonen et al. 2007; Zambon et al. 2008 | "based on 12 string models that correspond to the lowest tones of the piano" |
| Parallel-resonator alternative | K ≈ 1000 second-order resonators at 4 multiply-adds each; cost can be cut with multirate processing | Zambon, Lehtonen & Bank, DAFx-08 | "Since K is typically in the order of 1000, the cost is remarkably higher if compared to the efficient reverb-based models" |
| Number of strings free with the pedal down | "nearly 250" | Lehtonen et al. 2007 (introduction) | "the number of vibrating strings is nearly 250" |
| Pre-release decay (key held) | About 15 s in the deep bass to about 0.5 s at the top | Parncutt & Goebl 2022 (citing Hall 1991, Repp 1997, Martin 1947) | "varies from some 15 seconds in the deep bass to 0.5 second in the highest register" |
| Post-release decay (damper down) | About 0.5 s in both bass and treble, varying from note to note | Repp, JASA 102(3):1878–1890 (1997), via Parncutt & Goebl 2022 — https://pubmed.ncbi.nlm.nih.gov/9301065/ | "Postrelease decay times are roughly half a second in both treble and bass … but they vary unpredictably from tone to tone" |
| Damper lift and fall, staccato forte C4 | Lift about 15 ms before hammer contact; damper lands about 80 ms after hammer contact, then bounces | Askenfelt & Jansson, Five Lectures on the Acoustics of the Piano (1990) — https://www.speech.kth.se/music/5_lectures/askenflt/measure.html | "The note is terminated when the damper falls down on the string approximately 80 ms after hammer-string contact and brings the string to rest after some bouncing." |
| Part-pedalling: phases | Three phases: initial free vibration, damper–string interaction (fast decay, nonlinear amplitude limiting), final free vibration (slower decay) | Lehtonen, Askenfelt & Välimäki, JASA 126(2):EL49–EL54 (2009) — https://pubs.aip.org/asa/jasa/article/126/2/EL49/903951/Analysis-of-the-part-pedaling-effect-in-the-piano | "During the damper-string interaction, the piano tone decay is rapid and the timbre of the tone is affected by the nonlinear amplitude limitation of the string motion." |
| Part-pedalling: damper geometry | Steps of 0.08 ± 0.01 mm; "full pedal" reached after about 2 (treble) to 3 (bass) turns at 0.45 mm per turn, i.e. about 0.9–1.35 mm; example at about 0.5 mm | Lehtonen et al. 2009 | "the typical part-pedaling effect occurs within a very limited range of damper height" |
| Part-pedalling: tail level | Initial level of the final free vibration rises 5–10 dB from no pedal to full pedal (G2, G3) | Lehtonen et al. 2009 | "The initial levels for the final free vibration increase 5–10 dB for G2 and G3" |
| Part-pedalling: bass spectrum | Damper contact re-excites "missing" modes, e.g. C1's 8th partial (struck at about L/8) | Lehtonen et al. 2009; Lehtonen PhD (Aalto) — https://aaltodoc.aalto.fi/handle/123456789/4878 | "the nonlinear amplitude limitation during the damper-string interaction can excite missing modes in the lowest piano tones" |
| Una corda: strings struck | Modern grand: trichords struck on 2 of 3 strings, on less-grooved felt; some technicians regulate a partial shift that still grazes the third string | Wikipedia "Soft pedal"/"Piano pedals"; ICA 2019 "Sympathetic vibration in a piano" — https://pub.dega-akustik.de/ICA2019/data/articles/001474.pdf | "the edge of the hammer will graze the leftmost string slightly and lightly exciting it … strikes the other string(s) on its softer less used surface" |
| Una corda: envelope | Unstruck string is driven through the bridge; aftersound larger relative to the attack; less beating, more even decay | Weinreich, JASA 62:1474 (1977), as reproduced in Southampton ISVR "Modelling the una-corda effect in pianos" — https://generic.wordpress.soton.ac.uk/isvr-new/wp-content/uploads/sites/422/2024/12/una-corda-effect-in-pianos.pdf | "in comparison to the attack the aftersound is relatively larger"; "there is no beating, the decay is more even" |
| Re-striking a moving string | Finite-difference model handles it by resetting only the hammer; the string keeps its state | Chaigne & Askenfelt, JASA 95(2):1112 (1994) — https://people.cs.uchicago.edu/~ridg/stabil/pianostring.pdf | "repeated notes are obtained by re-initializing the hammer position to zero before striking the moving string" |
| Repetition mechanics | Double escapement re-arms when the key rises about halfway; repeat strokes travel 6–8 mm instead of about 10 mm | Goebl, Bresin & Galembo, JASA 118(2):1154 (2005) — https://iwk.mdw.ac.at/goebl/papers/Goebl-Bresin-Galembo_JASA2005_PianoAction.pdf | "This occurs usually some 2–4 mm below the key surface. For such keystrokes, the key can travel only 6–8 mm" |

### 1b. The three perceptually dominant features

1. **The pedal-down "halo" and its time course.** The residual starts at the attack. It is mostly the octave/fifth/twelfth partials of undamped strings coinciding with the struck note's partials, plus broadband soundboard-driven excitation of everything else. The audible results are a longer mid-register decay, more beating and a "reverberant" residual. Lehtonen et al. single out increased beating and reverberance as the key cues, and they also found that pedal use distorts the two-stage decay.
2. **The damper landing.** Real damping is not a gate. There is a fast drop as felt meets string, an amplitude-limited "buzz/thud" phase, and in the bass a soft tail lasting several seconds. Post-release T60 is about 0.5 s on average but irregular from note to note. That irregularity, along with the bass tail and the damper noise, is what separates a real piano from a sampled one.
3. **Re-strike continuity.** On a held or pedalled note, the new blow lands on a string that is already moving. Depending on phase, the blow damps some partials and boosts others, and it never resets the beating pattern of the unison. Spawning a fresh voice doubles the strings, which produces two unisons beating against each other. It is the classic tell of a sampled piano.

### 1c. Real-time implementation (target ≤0.3% of a core per voice; a few per cent shared)

**Voice model.** Make the key, not the note-on, the unit of allocation. Each of the 88 keys owns its 1–3 waveguide strings and keeps them while they ring. A note-on on a sounding key calls the hammer again on the same strings. The Hunt–Crossley/Stulov contact already takes a compression variable. Compute it from hammer position minus string displacement at the strike point, so contact velocity is relative velocity. Cancellation or reinforcement of each partial then falls out automatically. This is exactly what Chaigne & Askenfelt do, and Yamaha's physical-model patent US 5,286,915 (Model VI) likewise resets only the hammer's displacement and velocity integrators on a repeated key while the string loop keeps running. If the polyphony limit forces stealing, steal the quietest key, never a key's own strings.

**Dampers as a time-varying, amplitude-dependent loss.** Each string group has a damper state d ∈ [0,1]. That state is the maximum of key-lift, pedal-lift and sostenuto-hold, put through a mechanical lag. Askenfelt & Jansson's figures suggest the damper lifts about 15 ms before hammer contact on a quick stroke. Use a first-order lag with a time constant of about 10–20 ms plus a few-millisecond bounce. When d falls below the contact threshold, add two loss terms in the waveguide loop:

- A frequency-dependent linear loss, ramped over about 10–30 ms. Fit it so the free-vibration T60 after full damping is about 0.3–0.8 s and rises toward the bass.
- A soft amplitude limiter at the damper position, implementing the "nonlinear amplitude limitation". This can be a one-sided cubic or tanh stiffness on displacement beyond a gap set by pedal depth. Lehtonen et al. 2009 show it is what pushes bass energy into higher partials during part-pedalling. Map pedal CC64 (or high-resolution CC) to a damper gap of 0 to about 1.0–1.35 mm, with the musically useful region at about 0.3–0.7 mm.

Per string this costs one extra one-pole filter and one nonlinearity per sample: tens of cycles, within budget. The highest roughly 1.5–2 octaves have no dampers, and your treble halo already covers them. Send a short felt-contact noise burst into the knock path at each damper landing, scaled by string amplitude at contact.

**Sympathetic resonance (shared).** Two options are proven in the literature:

- **Lehtonen-style string-register reverberator.** Run 12–18 detuned waveguide or FDN "strings" with dispersion allpasses tuned to the lowest notes, fed by the summed bridge force and mixed back to the soundboard input. This costs well under 1% of a core. It reproduces the global halo, but not note-specific coincidences.
- **Modal string register.** Lehtonen et al. 2007 count nearly 250 strings. Run a SIMD bank of 2nd-order resonators at the first N partials of every undamped string, using the inharmonic frequencies from your own B values. Gate each resonator's input gain with that string group's damper state d. The input is the bridge signal; the output feeds the soundboard. Zambon et al. put K at about 1000 resonators × 4 multiply-adds. That is about 192 M MAC/s at 48 kHz, and with AVX2 FMA it should come to roughly 0.5–2% of one core (my estimate, not a published figure). Run the bass partials (<3 kHz) at 12 or 24 kHz to cut that by 2–4×.

My recommendation is a hybrid. Use the modal bank for the strongest coincident partials: for each string, partials 1–8 below about 4 kHz, decimated. Then add a small Lehtonen-style reverberator for the diffuse remainder. Keep the per-key waveguides of keys that are physically held as genuinely coupled, so that silently held chords resonate correctly. Their strings are already running; feed them the bridge signal.

**Una corda (per voice, essentially free).**

- Trichords: put a per-string hammer weight of about [0–0.2, 1, 1] on the strings. Bichords and monochords: [1, 1] and [1].
- Lower the felt stiffness exponent or coefficient by a few per cent to represent the ungrooved felt.
- Optionally add a small per-string timing skew, since the hammer's slope through the shifted grooves changes phase.

Your coupled-string unison then produces the larger aftersound relative to the attack, with less beating, that Weinreich described. Make the shift continuous (CC67 from 0 to 1) and give it a per-key irregularity parameter. Practising tuners report the effect is not uniform from note to note.

### 1d. Objective measures to hold the model to

- **Pedal-on vs pedal-off energy decay curves.** Analyse real-piano recordings per register, e.g. C2, C3, C4, A4, C6 as in the Lehtonen test set. Compare partial-by-partial T60 in the first and second decay stages with and without pedal. Targets: mid-register T60 lengthened by about 2–5 s; bass and treble changed by less than about 10%.
- **Residual-energy ratio.** Remove the struck note's partials with an inverse comb (Lehtonen's method). Measure the residual-to-direct energy ratio over 0–2 s, pedal on vs off. Require the same direction and similar magnitude as recordings, since the paper gives no accessible figure.
- **Damper release.** Measure time from key-up to −40 dB, and post-release T60 per key. Targets: mean about 0.5 s, with a realistic spread rather than a constant, and a longer, softer bass tail.
- **Part-pedal.** Sweep the damper gap and verify the three-phase envelope. Tail levels should rise by about 5–10 dB from no pedal to full pedal in the mid-bass. Also check that partials suppressed by strike position reappear in C1–A1 during damper contact.
- **Re-strike.** Strike the same key twice, 30–500 ms apart, at equal velocity. Over a range of delays, the second-strike spectrum should show partial-specific enhancement or cancellation relative to a single strike from rest, never simply the sum of two notes. The unison beat phase should continue rather than restart.

### 1e. Uncertain or disputed

- **Lehtonen 2007 numbers.** The register-by-register T60 increases and the residual energy level are only available to me as an abstract and a secondary summary ("2–5 s"). The exact figures, the listening-test design and the full algorithm structure should be checked against the paper itself.
- **Damper fall time.** No primary study gives damper fall time as a function of key-release speed and register. The 80 ms figure is one staccato forte C4. Technicians' forum reports say bass dampers are often regulated to lift first and land last. That is regulation practice, not measurement.
- **Hammer model on moving strings.** Bank (2001) cites Giordano & Mills, who found that the Stulov hysteretic model did not fit a hammer striking an already-vibrating string. Re-strike timbre may need a contact-history term beyond plain Hunt–Crossley.
- **Una corda geometry.** It depends on the instrument and on regulation (full miss vs graze). The commonly quoted "about 2 mm shift" comes only from non-peer-reviewed sources.

---

## 2. Touch and dynamics

### 2a. Measured numbers

| Quantity | Value | Source (with link) | Short quote |
|---|---|---|---|
| Bösendorfer SE velocity map (as used in research) | MIDI = 52 + 25·log2(FHV), with FHV in m/s; FHV = 128/IHV (25.6 kHz counter, 5 mm trip distance) | Goebl & Bresin, JASA 114(4):2273–2283 (2003) — https://iwk.mdw.ac.at/goebl/papers/Goebl-Bresin_JASA2003_reproAccuracy.pdf | "a logarithmic map was always used: MIDI velocity = 52 + 25 log2(FHV)" |
| Yamaha Disklavier (Mark II) recorded map | MIDI = 57.96 + 71.3·log10(HV); saturates around MIDI 85 (low keys) to 90 (middle), only G6 rising to 100 | Goebl & Bresin, MOSART 2001 — https://ofai.at/papers/oefai-tr-2001-27.pdf | "MIDI velocity = 57.96 + 71.3*log10(hammer velocity)" |
| Human hammer-velocity range | 0.18 m/s (pressed, about 50.0 dB pSPL) to 6.8 m/s (struck, 110.4 dB pSPL); pressed touch rarely above about 4–5 m/s; struck nearly 8 m/s | Goebl, Bresin & Galembo 2005 | "minimum 0.18 m/s or 50.0 dB-pSPL … maximum 6.8 m/s or 110.4 dB-pSPL" |
| Register dependence of maximum velocity | Steinway: C1 6.8 vs G6 7.5 m/s; Yamaha: C1 6.4 vs G6 7.8 m/s | Goebl et al. 2005 | "There was a small trend towards higher hammer velocities at higher pitches (due to smaller hammer mass)" |
| Loudness vs MIDI velocity, by pitch | Higher pitch, louder at the same MIDI velocity; SE reproduced linearly over 60–110 dB SPL | Goebl & Bresin 2003 | "The higher the pitch, the louder the radiated sound at the same MIDI velocity." |
| Hammer velocity vs level, fixed partial | Peak amplitude linear in hammer velocity; 0.25–4 m/s (pp–f) gave about 25 dB over 45–70 dB SPL | Palmer & Brown, "Investigations in the amplitude of sounded piano tones", JASA (1991) — https://escholarship.mcgill.ca/downloads/c821gq19r?locale=en | "pianissimo to forte (an approximate difference of 25 dB across the range of 45-70 dB sound-pressure level)" |
| Spectrum vs dynamic | String-velocity spectra fall much faster than 12 dB/oct, especially at pp; upper harmonics grow with hammer velocity | Hall & Askenfelt, JASA 83:1627 (1988); Hall, Five Lectures — https://www.speech.kth.se/music/5_lectures/hall/compare.html | "the measured spectra are much steeper, especially for pianissimo playing" |
| Typical performance range | MIDI 40–60 = 0.7–1.25 m/s; travel times 80–108 ms | Goebl et al. 2005 | "fall between 40 and 60 MIDI velocity units (0.7–1.25 m/s) and thus typical travel times are between 80 and 108 ms" |
| Finger-key to hammer-string travel time | 20 ms to about 200 ms (up to 230 ms); struck touch 30–40 ms faster than pressed at equal velocity | Goebl et al. 2005 | "A soft tone may take over 200 ms longer from the first actuation by the pianist's finger to sound production compared to a very sudden fortissimo attack." |
| Travel-time fit | tt ≈ 89.16·HV^(−0.570) ms (Goebl 2001; close to the Bösendorfer pressed-touch fit) | Goebl et al. 2005 | "very similar to the curve fit of the Bösendorfer's pressed data" |
| Key-bottom vs hammer-string | Key bottom from 35 ms after (soft; 39 ms on the Bösendorfer) to 4 ms before (loud) hammer contact | Goebl et al. 2005 | "up to 35 ms after hammer-string contact in very soft tones … as early as 4 ms before in very strong keystrokes" |
| Free flight after escapement | Almost 0 ms (loud) to about 20 ms (very soft) | Goebl et al. 2005 | "ranges from almost zero at louder tones up to 20 ms at very soft keystrokes" |
| Askenfelt–Jansson timing | Key travel about 25 ms (forte, about 5 m/s) to 160 ms (piano, about 1 m/s); hammer contact 12 ms before key bottom at p, 3 ms after at f | Askenfelt & Jansson 1990/1991, as summarised in Goebl et al. 2005 | "Hammer contact occurs 12 ms before key bottom contact at a piano tone (1 m/s FHV), but 3 ms after the key bottom contact at a forte attack" |
| Reproducing-piano accuracy | Disklavier capture ±10 ms, reproduction −20 to +30 ms; SE about ±3 ms reproduction | Goebl & Bresin 2003 | "The Disklavier's onset capturing was slightly more precise (±10 ms) than its reproduction" |
| Latency guidance for digital instruments | ≤10 ms with ≤1 ms jitter; 20 ms, or 10 ± 3 ms, rated significantly worse | Wessel & Wright, Computer Music Journal (2002); Jack, Stockman & McPherson (2016) — https://andrewmcpherson.org/instrumentslab-data/data/andrew/jack_am2016.pdf | "condition D, the jitter condition, was rated in a similarly negative manner as condition C, 20ms latency" |
| Dissenting latency view | 20–30 ms "probably perfectly acceptable" for typical musical applications | Lago & Kon, ICMC 2004 — https://www.ime.usp.br/~kon/papers/icmc04-latency.pdf | "somewhat high latencies (around 20–30ms) are probably perfectly acceptable" |
| Haptics and perceived quality | Key vibrations raise the perceived quality of a digital piano; detection best in the low register, falling toward about D5; no significant change in timing or dynamic accuracy | Fontana, Papetti, Järveläinen & Avanzini, JASA 142(5):2953 (2017) — https://pubs.aip.org/asa/jasa/article/142/5/2953/685097/Detection-of-keyboard-vibrations-and-effects-on; Fontana et al., SMC 2015 | "key vibrations increase the perceived quality of a digital piano" |
| Haptics vs sound in quality judgement | A dozen Leningrad Conservatory professors could not tell three grands apart by listening alone, but could when playing them blind or deaf-blind | Galembo (1982, 2001), as reported by Goebl et al. 2005 | "the haptosensorial feedback of the piano action to the playing pianist is crucial for the estimation of the instrumental quality" |

### 2b. The three perceptually dominant features

1. **Timbre brightening with velocity, ahead of loudness.** Per partial, level is roughly linear in hammer velocity (Palmer & Brown). The upper partials grow much faster than the fundamental because the felt stiffens and the contact time shortens (Hall & Askenfelt). Players hear this "colour" curve as the instrument's dynamic response. Your Stulov hammer produces it if the felt parameters are fitted per register. Do not add a post-filter.
2. **A smooth, monotonic, register-correct velocity curve.** The two documented maps are both logarithmic. The SE map gives +25 MIDI units per doubling of hammer velocity, i.e. 6 dB of string amplitude. A synth that maps MIDI linearly to amplitude feels "switchy" at the top and dead at the bottom. Higher notes must come out louder at equal MIDI velocity.
3. **Low, stable latency plus touch-correlated non-string cues.** Jitter matters as much as mean latency. Tactile feedback and the touch-dependent knock components shape perceived "responsiveness" more than sound fidelity does. That is the finding of Galembo's blind playing tests and Fontana et al.'s vibrotactile studies. In Goebl, Bresin & Galembo's 2004 ISMA study ("Once again: The perception of piano touch and tone"), only half of the musicians identified touch type significantly better than chance with finger-key noise present, and none did once it was removed; that noise arrives 20–30 ms before the tone.

### 2c. Real-time implementation

- **Velocity → hammer velocity.** Use the inverse SE map as the default: FHV = 2^((v − 52)/25) m/s. That gives v = 1 → 0.24 m/s, v = 52 → 1 m/s, v = 77 → 2 m/s, v = 102 → 4 m/s and v = 127 → 8 m/s. Clamp to a register-dependent maximum: about 6–6.5 m/s at A0–C2, rising to about 7.5–8 m/s above C6, following Goebl's maxima. Provide a single "touch" exponent and an offset for keyboard compensation. Accept high-resolution velocity (MIDI 2.0 16-bit, or the CC88 prefix) and interpolate, never quantise, hammer velocity. Cost: one exp2 per note-on.
- **Action delay.** Do not model it for live input: the pianist's finger-to-key timing is already in the MIDI stream, and adding 80–230 ms would be unplayable. Offer an optional render-only "action latency" for MIDI files from non-piano sources, as tt = 89.16·FHV^(−0.57) ms minus a constant. With an offset per chord, this recreates the "melody lead" asynchronies. Keep the always-on path within ≤10 ms total system latency (buffer plus processing) and ≤1 ms jitter. Process note-ons at their sample-accurate offset inside the block. Do not quantise them to block boundaries.
- **Touch-dependent noise.** Feed the knock path with a key-bottom impulse whose timing relative to hammer contact follows Goebl's key-bottom curve. That is up to about +35 ms after contact for very soft notes and about −4 ms (before) for very loud ones. Feeding it adds no latency, because the keybed thump comes after the string onset at soft dynamics. Add an optional "finger noise" precursor for struck touch, only when velocity rises steeply between successive notes. Without an additional sensor its presence is a heuristic.
- **Haptics hook.** If you target hybrid or haptic keyboards, output a low-passed (<500 Hz) copy of the bridge/keybed signal for each key as a tactile channel. Fontana et al. found sensitivity is highest in the bass and fades toward about D5.

### 2d. Objective measures

- **Velocity → level per register.** Analyse real-piano recordings at C1, G2, C4, C5 and G6, the Goebl & Bresin key set. Peak RMS SPL vs log hammer velocity should be close to linear. The range should be about 50–110 dB pSPL near-field across 0.2–7 m/s, and the curves should step upward with pitch at equal MIDI velocity.
- **Spectral slope vs velocity.** Measure spectral centroid, or the level of partials 1–10 relative to partial 1, at three dynamics per register (Askenfelt & Jansson III used p–mf–f in bass, mid and treble). Upper-partial gain per 6 dB of fundamental should fall within the recordings' spread.
- **Latency.** Measure MIDI-in to audio-out with a loopback, at your shipping buffer size: mean ≤10 ms, jitter ≤1 ms.
- **Monotonicity.** Peak level must be strictly increasing in velocity for every key, so that no velocity step is perceptibly non-monotonic.

### 2e. Uncertain or disputed

- **SE velocity map.** The map is a research convention, chosen because "the final hammer velocity needs to be mapped to MIDI velocity values by choosing a velocity map". Bösendorfer's own factory maps are not published.
- **Timing data generalisation.** Action timing depends strongly on regulation: Goebl, Bresin & Galembo (2005), citing Askenfelt & Jansson, report that changes in hammer–string distance and let-off distance shifted key-bottom timing and free-flight time by up to 5 ms at medium intensity. All three pianos were single instruments, so do not over-fit.
- **Dynamic range by register.** There is no clean dataset. The 60 dB near-field span (50 to 110.4 dB pSPL) mixes keys and touch types. Palmer & Brown's 25 dB covers pp to f only, measured farther away. A linear amplitude-velocity law over 0.18–6.8 m/s would give only about 31.5 dB (20·log10(6.8/0.18)). The larger measured peak-SPL span therefore implies that brightening, microphone distance or both contribute. This is my inference.
- **Touch type.** Whether touch type changes timbre at equal hammer velocity is still argued. Goebl et al. found touch identifiable only through finger-key noise. Their reproducing-piano study found tones indistinguishable once final hammer velocities matched (informal listening only).
- **Latency thresholds.** These are disputed: 10 ms (Wessel & Wright; Jack et al.) against 20–30 ms (Lago & Kon). Pianists also tolerate the long intrinsic travel time, but that is a predictable finger-to-hammer delay, not audio latency.

---

## 3. Stretch tuning

### 3a. Measured numbers

| Quantity | Value | Source (with link) | Short quote |
|---|---|---|---|
| Original measurement | Railsback measured aurally tuned pianos against equal temperament (JASA 1938, two papers) and averaged them into the "Railsback curve" | Railsback, JASA 1938; summary at https://wiki.ubc.ca/Course:Phys341_2020/Railsback_curve | "Railsback measured the tuning profiles of a sample of aurally tuned pianos and found that their deviations from the equal-tempered scale can be reduced to one average curve" |
| Typical magnitude | About ±5 cents mid-range, down to −30 cents low bass and up to +30 cents high treble | Rigaud, David & Daudet, JASA (2013), "A parametric model and estimation techniques for the inharmonicity and tuning of the piano" — https://www.institut-langevin.espci.fr/biblio/2020/3/5/916/files/2013_a_parametric_model_and_estimation_techniques_for_the_inharmonicity_and_tuning_of_the_piano.pdf | "deviation about ± 5 cents … producing deviations down to −30 cents in the low bass and up to +30 cents in the high treble" |
| Global offset | A global-deviation term mainly affects the bass and can produce up to −20 cents | Rigaud et al. 2013 | "it is mainly important in the bass range, where it can produce a deviation up to -20 cents" |
| Inharmonicity vs perception | Inharmonic synthetic tones gave a Railsback-like curve; harmonic tones gave less stretch, but still not equal temperament; octave enlargement contributes, especially in the treble | Jaatinen, Pätynen et al., JASA (2022), "Effect of inharmonicity on pitch perception and subjective tuning of piano tones" — https://pubmed.ncbi.nlm.nih.gov/36050167/ | "the inharmonic piano tones produced a keyboard tuning curve similar to the Railsback curve and differed significantly from the harmonic counterpart" |
| Physical driver | Partial n sits sharp by about 1200·log2(√(1+Bn²)) ≈ 865.6·B·n² cents for small B; octaves are stretched to match these partials | Fletcher (1964) inharmonicity law; arithmetic mine | e.g. B = 0.001 gives about +3.5 cents on partial 2 |
| Entropy tuning | Minimising spectral entropy reproduces both the stretch curve and the note-to-note fluctuations of good aural tuning | Hinrichsen, "Entropy-based tuning of musical instruments" (2012) — https://arxiv.org/abs/1203.5101v1; Entropy Piano Tuner manual — http://download.piano-tuner.org/Resources/Public/Documentation/manual_en.pdf | "This method reproduces not only the correct stretch curve but also similar pitch fluctuations as in the case of high-quality aural tuning." |
| Layering, Yamaha CP4 | Ships stretched and "Fl" (flat) versions of each acoustic voice for layering | Yamaha Synth community — https://yamahasynth.com/community/cp4-40/tuning-issue-between-a-piano-e-piano-in-layer-mode/ | "for your purpose, layering with a second 88 note instrument, the non-stretched tune (Fl) versions were provided" |
| Layering, Kawai | "Equal P.Only" mode stretches the layered non-piano sound together with the piano (user report) | Piano World forum — https://forum.pianoworld.com/ubbthreads.php/topics/1982541/Cheapest_digital_with_stretch_.html | "If a piano sound is layered with a non-piano sound then both sounds are stretched" |
| Layering, Pianoteq | Added a flat temperament for use with synths; the flat temperament can itself be stretched | Modartt forum (Philippe Guillaume) — https://forum.modartt.com/viewtopic.php?id=122 | "We will add a 'flat' tuning option in the temperament menu for use with synths" |
| Layering, Kurzweil | Offered non-stretched pianos for layering (1990s Usenet report) | rec.music.makers.piano — https://groups.google.com/g/rec.music.makers.piano/c/VzQqBuwqrzo | "good for layering on top of other non-stretched synth sounds" |

### 3b. The three perceptually dominant features

1. **Beatless octaves and double-octaves across registers.** The ear judges the tuning by coincidence of partials, e.g. 4:2 and 6:3 octaves. A model with real inharmonicity but tuned to equal temperament sounds "flat" in the treble and sour in bass octaves.
2. **The treble's extra sharpness.** Part of it is not explained by inharmonicity: listeners prefer enlarged octaves even with harmonic tones, especially in the upper register (Jaatinen et al.). This is the tuner's or listener's choice on top of the physics.
3. **Micro-irregularity.** Good aural tunings are jagged, not smooth curves. Hinrichsen's entropy method reproduces these fluctuations, and he argues they are characteristic of high-quality tuning.

### 3c. How much is physics, and how much is the tuner's choice?

The evidence points to inharmonicity as the main driver, with a perceptual component on top. Jaatinen et al. found tunings made with inharmonic tones differed significantly from tunings of the same notes made harmonic, and resembled Railsback. Their harmonic-tone tunings were less stretched but still departed from equal temperament, particularly in the treble. Treat the result as: physics sets the bass and most of the curve, and preference adds a treble increment of a few cents. The study does not provide a clean percentage split, and I would not quote one. The tuner also chooses the octave type (2:1 vs 4:2 vs 6:3 matching, or blends). Rigaud et al. model that choice as an explicit parameter. Wider octave types push the treble higher.

### 3d. A stretched piano against an equal-tempered synth

The beat rate on a fundamental is f·(2^(c/1200) − 1). By my arithmetic, for typical stretch:

- **C6 (1046.5 Hz) at +10 cents:** about 6 Hz, a clearly audible beat.
- **C7 (2093 Hz) at +20 cents:** about 24 Hz, perceived as roughness or sourness rather than beating.
- **A0 at −20 cents:** the fundamental beats very slowly, about 0.3 Hz. The audible clash is in the piano's sharpened upper partials against the synth's harmonic ones.

So layering is fine in the middle two octaves and degrades toward the ends, as the Yamaha forum puts it: "The beating will be profound at the extreme edges." The industry solutions are: (a) switchable flat-tuned piano voices (Yamaha, Pianoteq, Kurzweil); (b) stretching the layered synth to the piano's curve (Kawai's "Equal P.Only", as reported); (c) accepting it for non-sustained layers.

### 3e. Real-time implementation (zero runtime cost)

- **Offline tuning generation.** From your per-key B and string lengths, run a tuning generator at preset-design time. It sets fundamentals for the unison strings in the waveguide fractional delays. Use an entropy minimiser in the style of Hinrichsen (the Entropy Piano Tuner is open source and its algorithm is documented), or a weighted blend of 2:1/4:2/6:3 octave matching. Add a user "stretch" control that scales the deviation from equal temperament, from 0 to about 150%, and a small seeded "aural irregularity" amount of about ±1–2 cents.
- **Modes.** Ship three: (1) "Concert", the full stretch; (2) "Flat", equal-temperament fundamentals with physics unchanged, so inharmonicity remains but octaves will beat; (3) "Match", stretch scaled down to about 50%, a compromise for layering.
- **Export the tuning.** Emit the per-key offsets as MIDI Tuning Standard (MTS) real-time messages and as a Scala/.tun file. This lets an external synth follow the piano, the Kawai approach generalised. This feature costs nothing at runtime and directly solves the hybrid problem.

### 3f. Objective measures

- **Tuning curve vs reference.** Estimate f0 and B per key from the model output, using the same estimator as for recordings (Rigaud et al.'s method). Compare against curves measured from real-piano recordings and the published envelope: about ±5 cents mid-range, about −30/+30 cents at the extremes.
- **Octave beat rates.** For each octave and double-octave, measure the beat rate of the coincident partial pair (4:2, 2:1) in the model. Concert mode should keep these below about 1 Hz through the middle five octaves.
- **Entropy check.** Compute Hinrichsen's spectral entropy of the summed tones for your tuning against equal temperament. Your tuning should be at or near the local minimum.

### 3g. Uncertain or disputed

- **Railsback data.** The original 1938 per-note data are rarely reproduced. Modern curves vary greatly with scale design: smaller pianos have higher B and more stretch.
- **Physics vs perception split.** The split between inharmonicity and preference is not settled quantitatively. Hinrichsen even argues, in "Revising the Musical Equal Temperament" (arXiv 1508.02292), for an entropy-optimal semitone stretch of about 0.05 cents (range 0.035–0.065 cents, roughly +2 cents at C8 relative to A4) as an additional effect on top of inharmonicity stretch. That claim is speculative and not established practice.
- **Layering evidence.** Most of it is manufacturer practice and user reports (forums), not controlled studies. The beat-rate figures in 3d are my calculation, not measurements.

---

## Recommendations (priority order)

1. **Re-architect allocation around keys.** Same strings for re-strikes, with relative-velocity hammer contact. This is the single largest realism gain and costs nothing extra.
2. **Implement dampers as an amplitude-dependent, frequency-dependent loss with a mechanical lag.** Map continuous pedal input to damper gap. Fit post-release T60 to about 0.5 s with per-note scatter and a long bass tail. Hold yourself to the three-phase part-pedal envelope.
3. **Build a shared string register for sympathetic resonance.** Use a decimated SIMD modal bank for coincident partials, gated per string group, plus a 12-string Lehtonen-style reverberator for the diffuse halo. Budget about 1–3% of one core. Validate with pedal-on/off decay curves and residual energy against recordings.
4. **Default to the logarithmic SE-style velocity map with register-dependent ceilings.** Accept high-resolution velocity. Never add action delay to live play. Hold ≤10 ms latency and ≤1 ms jitter.
5. **Generate stretch from your own B values offline (entropy or octave-blend).** Ship Concert, Flat and Match modes, and export MTS/Scala so external synths can follow.

## Caveats

- Several per-register numbers that matter most for parameter fitting are not in any open primary source I could access. These are: Lehtonen 2007's exact T60 increases and residual levels, the decay times plotted in Lehtonen 2009's Fig. 3, and damper fall times by register. Figures given here as "via Parncutt & Goebl" are secondary summaries.
- Timing and velocity data come from three specific, freshly regulated grands (Steinway C, Yamaha C2 Disklavier, Bösendorfer SE290). Other instruments will differ by several milliseconds and several dB.
- The CPU estimates for the resonator bank are my arithmetic from published operation counts, not benchmarks. Profile on your target hardware.
- Several practitioner sources (forum posts, open-source pull requests) were used only for manufacturer-practice context. They were not used for acoustic numbers, except where flagged as uncertain.
