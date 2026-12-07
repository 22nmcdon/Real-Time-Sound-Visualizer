<!-- The owner's radiation research for round 11, as received from the parent session on 7 Dec. Kept as received, except
that the message's HTML entities for the ampersand and the angle brackets are written as the characters they stand for. -->

# Grand piano radiation paths for a real-time physical model: string vs soundboard, directivity, lid and rim reflections, listening position and perception

The direct sound from the strings is negligible: no one has published a measurement of it, the theory puts it at roughly −30 to −50 dB relative to the soundboard path for plain strings, and even the most favourable case (high partials of thick wound bass strings) has an upper bound of about −20 dB. What listeners actually hear is the soundboard filtered by the lid, rim and listening position, plus the attack transients (hammer, key and keybed). Your CPU and tuning effort should go there.

## TL;DR
- **String vs board:** published sources (Fletcher & Rossing; Weinreich and Askenfelt in *Five Lectures*; Gough) treat direct string radiation as negligible, but none of them measured it. A dipole-cylinder estimate puts it at −30 to −50 dB in the treble and mid range and at most about −20 dB for 0.5–2 kHz partials of wound bass strings. Keep the path only as a ≤−25 dB high-passed tap, or reuse it for key-position-dependent attack and knock noise, which listeners demonstrably use.
- **Directivity and lid:** the measured pattern (Meyer, via Sound On Sound; Brandner et al. 2020; DPA/Brixen) is roughly omnidirectional below about 250 Hz. In the mids it has a lid-steered lobe, and above about 2 kHz a narrow lobe 15–35° above horizontal toward the audience, with up to 10 dB loss outside it. Closing the lid mainly dulls the highs and moves radiation toward the player and floor; half-stick behaves much like full-stick. Implement this as a per-listening-point EQ, two modal output-weight vectors and 1–3 short delay taps. All of it is shared cost, not per voice.
- **Perception:** in every synthetic-vs-real test found, attack and ending cues gave the synthesis away (hammer impact noise, damper and pedal noise, background noise, room cues). Listeners also hear lid state and microphone position clearly. Lid comb filtering is subtle with a wide source, and string direct radiation is inaudible. Test with ABX/MUSHRA against measured targets: identification near the 50% chance level, plus band-level, directivity and interchannel-correlation targets.

## Key Findings

1. **No measured string-vs-board ratio exists.** All primary sources assert, without measuring it, that strings barely radiate. Fletcher & Rossing, *The Physics of Musical Instruments* (Springer, 2nd ed.), ch. 7 "Line sources": "the directly radiated acoustic power is almost negligibly small for the string diameters and frequencies commonly met in musical instruments … It is therefore reasonable to neglect the contribution of direct radiation from vibrating strings." Weinreich, in Askenfelt (ed.), *Five Lectures on the Acoustics of the Piano* (KTH, 1990), lists direct radiation among string losses but says "in practice this is irrelevant." Fletcher (Rep. Prog. Phys. 1999): "The role of direct radiation damping of the string is negligible." The only nearby measured number concerns other radiators: Martin Keane (Acoustics Research Centre, University of Auckland; "Improving the upright piano", Proc. ACOUSTICS 2006, Christchurch) excited individual case panels of an upright "to the levels measured during the modal analysis" and found their radiation "at least 20 dB lower than the radiation from the soundboard."
2. **The soundboard's own radiation is strongly frequency-dependent.** Suzuki (JASA 80, 1573–1582, 1986; 6-ft grand): "The radiation efficiency below 80 Hz is very low. Sound is radiated fairly efficiently in the frequency range of 100 Hz–1 kHz, and very efficiently above 1.4 kHz." Giordano (JASA 104, 1648–1653, 1998) found p/v_b "largest at frequencies of order ~1 kHz", falling "below a few hundred Hz and above ~5 kHz". On an upright piano, Ege & Boutillon ("Vibrational and acoustical characteristics of the piano soundboard", arXiv 1212.3068) give "The critical frequency of radiation of the plate is ≈1500 Hz", and find that above about 1.1 kHz "the soundboard behaves as a set of waveguides defined by the ribs."
3. **Directivity is dominated by the lid above about 500 Hz.** Below about 250 Hz the board and the open bottom of the case set the pattern, including a measurable front/back asymmetry.
4. **Listening position changes the sound more than most model parameters do.** Pianoteq's manual states that "for some positions, the sound is nicely balanced from low to high frequencies while other positions lead to a strongly coloured sound." DPA's measurements on a Kawai grand show 3–8 dB level changes and clear spectral changes between positions.
5. **Lid and rim reflections arrive within about 1–6 ms**, well before a room's first reflections (typically more than 10–15 ms in halls). They act as colouration rather than as spatial impression, and because the source is wide they produce only shallow combing.
6. **Localization of individual notes comes from transients, not the sustained tone.** Fontana, Järveläinen, Papetti & De Pra ("Acoustic cues of keyboard mechanics enable auditory localization of upright piano tones", JASA 156(1):164–175, 2024) found that 23 expert musicians localized seven notes across a Disklavier upright's keyboard from key-mechanics noise alone. They note that the piano cannot "provide robust interaural differences during the subsequent free evolution of the sound."

## Details

### 1. Direct string radiation vs soundboard, by register and over the note

**Measured vs assumed.** No measured string-only airborne level was found in any source: Fletcher & Rossing, Askenfelt's *Five Lectures*, Weinreich, Conklin, Suzuki, Giordano, Ege, or Chabassier/Chaigne/Joly. Chabassier's full time-domain grand model couples radiation to the soundboard only. The numbers below combine Suzuki's measured board efficiency with a theoretical estimate of string radiation: the standard dipole result for a cylinder of radius a, P′ = ρc(π²/4)k³a⁴|U|², giving an energy decay rate Γ_rad = (π²/2)ρc·k³a⁴/μ. Read the theoretical column as an *upper bound*. Fletcher & Rossing point out that for higher modes "adjoining sections of string vibrate in antiphase", and piano string waves are subsonic (A0: about 110 m/s, well below 343 m/s). Both effects cancel much of the radiation the infinite-cylinder formula assumes.

| Register / band | Soundboard radiation (measured) | String direct radiation (theoretical upper bound; my estimate) | String-direct share of the energy leaving the string |
|---|---|---|---|
| A0–A1 fundamentals (27–55 Hz) | Radiation efficiency "very low below 80 Hz" (Suzuki 1986). The A0 fundamental can sit "as much as 25dB below its strongest harmonics" (Sound On Sound, Robjohns 1999) | Γ_rad ≈ 2×10⁻⁷ s⁻¹ (wound, a ≈ 3.5 mm, μ ≈ 0.2 kg/m, both assumed) | < −60 dB: effectively zero |
| Wound-bass partials 0.5–2 kHz | Fair to very efficient (Suzuki) | Γ_rad ≈ 10⁻² s⁻¹ at 1 kHz, against partial decay rates of about 1 s⁻¹ | ≈ −20 dB (upper bound) |
| Plain mid strings near 1 kHz (a ≈ 0.5 mm) | Fairly efficient; p/v_b peaks near 1 kHz (Giordano 1998) | Γ_rad ≈ 1.3×10⁻⁴ s⁻¹, against 1–10 s⁻¹ | −40 to −50 dB |
| Treble partials near 4 kHz | "Very efficiently above 1.4 kHz" (Suzuki); falling above about 5 kHz (Giordano) | Γ_rad ≈ 8×10⁻³ s⁻¹, against ≥10 s⁻¹ | ≈ −30 dB |

**Over the life of a note (inference, not measured).** The string's own radiation scales with string amplitude, while board radiation scales with bridge force. In the aftersound, the polarization that couples to the bridge has decayed and the weakly coupled polarization remains, so the string-direct share *rises* late in the note. Even so, it stays at or below the bounds above. In the first 20–50 ms, the direct string component is buried under the touch precursor and hammer noise. Fontana et al. cite Askenfelt (1993) for a touch precursor "typically lasting 20–25 ms" with a keybed "thud".

**Implementation (cheap).** Either (a) keep the direct tap as a gain of −25 to −30 dB re board, high-passed at about 500 Hz (one biquad per voice, under 0.01% of a core), or, preferably, (b) feed that path with the hammer and keybed knock signal and give it a per-key pan. The pan should be an ILD of a few dB plus an ITD of 0–0.4 ms at the player position, and narrower for distant microphones. This is the radiation path listeners actually localize.

**Objective test.** At every preset listening point, switching the string-direct path on and off should change 1/3-octave band levels by less than 0.2 dB. A source at −20 dB adds 0.04 dB; one at −10 dB adds 0.4 dB. If you can hear the switch, the path is too hot.

**Uncertain or disputed.** No measurement exists. The wound-string radius and mass are assumptions, and the formula ignores finite length and winding roughness. The −20 dB bass bound is the one place where a careful measurement (soundboard blocked, strings on a rigid frame) could change the conclusion.

### 2. Directivity by frequency, lid state, player vs audience, and under the instrument

**Measured data (sources in each row).** Most frequency-specific angles come from Jürgen Meyer's measurements (*Acoustics and the Performance of Music*, Springer, 5th ed. 2009) as summarised by Robjohns ("Recording Real Pianos", Sound On Sound, May 1999). That summary is secondary. The book is the primary source and should be checked before you hard-code angles.

| Band | Lid fully open (long stick, ~38°) | Half stick (~10°) | Closed | Lid removed |
|---|---|---|---|---|
| Low (~250 Hz) | "Largely symmetrical", but "about 5dB higher behind the piano (to the player's left) compared to the front" through lid-induced cancellation. Main horizontal lobe "forwards over a 60 degree angle to the player's right" (Meyer/SOS). Brandner et al. (DAGA 2020, 22 mics at 2 m, room T60 0.7 s): radiation "into all directions in the horizontal plane and slightly upwards" toward the lid side at 500 Hz | Pattern "remarkably similar" to full stick (SOS) | At 500 Hz and 1 kHz the patterns "resemble" open-lid (Brandner) | "Pronounced reduction in the low‑frequency components" (SOS) |
| Mid (~0.5–2 kHz) | Best projection forward and upward, "between horizontal and 55 degrees up". Fundamentals in the rear bottom quarter "up to 10dB down". Directly above the piano sounds dull from lid screening (SOS). Brandner: at 1 kHz "slightly more focused towards the 0°-azimuth direction", i.e. toward the tail | Principal lobes 10–60°, lower maximum amplitude (SOS) | Lower overall level; "a stronger lobe appears towards the player (principally through the opening behind the music stand)" (SOS) | Upper mids (~1 kHz) "mainly directed behind the piano" (SOS) |
| High (>2 kHz) | "Strong directivity between 15 and 35 degrees from the horizontal towards the front"; outside this, "upper harmonics can be as much as 10dB below the maximum". Second horizontal lobe about 30° toward the tail, lobes "only about 10 degrees wide for the highest frequencies" (SOS). Brandner at 3 kHz: "mainly radiating upwards and towards the side" | Less HF brilliance, same lobing (SOS) | "Duller", HF cannot radiate as effectively (SOS). Brandner at 3 kHz: "mainly radiates towards the floor and the 0°-azimuth direction" | Main HF lobe "out across the player's right shoulder, about 60 degrees back" (SOS) |

**Under the instrument.** No dedicated measurement of under-piano radiation was found. The indirect evidence is: at low frequencies, listeners behind the piano hear sound that "usually seem[s] to localise below the instrument" (SOS); with the lid closed, 3 kHz radiation turns toward the floor (Brandner); and the board's two faces radiate in antiphase, which is consistent with Suzuki's very low efficiency below 80 Hz (acoustic short-circuit around the rim). The board-underside, floor-reflection path is therefore physically real, but its level is unmeasured.

**Player vs audience.** The player sits behind the lid's main lobe. They receive the low end almost equally, mids via the board's near field over the music desk, and highs mostly via the desk opening and the room. Mechanical noise "tend[s] to be much stronger, relative to the wanted string sounds, behind the piano than in front" (SOS). This argues for a louder knock path at the player and close-mic positions than at the audience position.

**Measured lid effect at fixed points (DPA, Brixen, "Deep dive: Piano sound fields and miking implications", Kawai grand, ten-mic array, 1/3-octave).** Mic heights are above the string plane; "60 cm from arch" means outside the rim.

| Position | No lid | Small stick (12 cm) | Medium (28 cm) | Long (80 cm) |
|---|---|---|---|---|
| Over strings, 1 m up (Mic 90) | 89 dB | – | – | – |
| 60 cm from arch, 1 m up (Mic 90) | 86 dB | 80 dB | 79 dB | 78 dB |
| 60 cm from arch, 50 cm up (Mic 40) | 87 dB | 82 dB | 82 dB | 81 dB |
| 60 cm from arch, 10 cm up (Mic 00) | 87 dB | 81 dB | 81 dB | 81 dB |

DPA comment: "The variance of the SPL with respect to stick length appears smaller than one would expect." With the lid closed, external sound reaching the strings was attenuated only above 200 Hz, with "a gain of approximately 5 dB" at low frequencies. By reciprocity this suggests a low-frequency cavity boost inside a closed-lid piano. That is my inference, not DPA's.

**Implementation.** Do not render directivity per voice. The 256-mode board is shared, so give each output channel its own per-mode gain vector, computed offline per listening point from mode shapes and a radiation and diffraction model. Cost is 256×2 MACs per sample, about 25 M MAC/s, well under 1% of a core with SIMD. Then add a shared per-channel "position EQ" of 3–6 biquads for lid state: closed means a high shelf of about −3 to −7 dB above 1–2 kHz in front plus a low-shelf boost of about 0 to +5 dB, and half stick means about −1 to −3 dB HF. Brandner et al. show that minimum-phase 512-tap filters with 3rd-order spherical harmonics reproduce measured magnitudes with mean absolute error "no larger … than 4.8 dB". For a fixed listener this collapses to one minimum-phase filter per output, which 6–8 biquads approximate well.

**Objective test.** Per octave band, the model's open-minus-closed difference at the audience point should be within ±1.5 dB below 250 Hz, and at least 3 dB down (more is plausible) at 2–4 kHz. The audience-point high-frequency lobe should peak at 15–35° elevation and fall about 10 dB outside it. At 250 Hz the back position should be about +5 dB relative to the front.

**Uncertain or disputed.** Meyer/SOS put the main mid and high lobe "forward" (lid side, audience). Brandner's 1 kHz focus is toward the tail. Brandner's measurement was non-anechoic and at 2 m from a source more than 2 m long, so it is near-field. The two are compatible only if the lid-side and tail lobes both exist, which Meyer's "second lobe 30° toward the tail" suggests. No anechoic high-resolution grand directivity data appear to be public. Roginska et al. (ICA 2013, 32-mic grid around a Disklavier grand) report velocity-dependent patterns, with differences "up to 16dB" at the 3rd overtone between ff and pp in some locations. That implies directivity is not fully separable from dynamics.

### 3. How recordings and models choose the listening point, and how the stereo image forms

| Perspective | Typical placement (source) | How the stereo image forms | Effect on low-to-high balance |
|---|---|---|---|
| Close pair (studio/pop) | Spaced pair about 25 cm above strings: treble mic about 25 cm from the hammers (around an octave above middle C), bass mic toward the tail. Alternatively a coincident cardioid pair at about 110° mid-piano (SOS). Miniature omnis hung 30–40 cm over the strings (DPA) | Level and time differences between mics over different string regions. A wide "bass left, treble right" image, usually panned in (practitioners on Gearspace report 30–40% spread) | Close to hammers: "more percussive … lacking in sonority". Toward the tail: "richer, smoother" (SOS). Too close "over‑emphasise[s] a small part of the instrument's compass" |
| Player | Binaural or near-coincident pair at head height above the keyboard. Pianoteq offers a "Virtual head" whose "Binaural mode involves physical modelling of a dummy head" | ILD (plus ITD) mostly from the attack and precursor (Fontana et al. 2018, 2024). The sustained tone gives weak lateral cues | Mids dominate, highs reduced (outside the lid lobe), more mechanical noise |
| Audience / hall | Coincident or near-coincident pair "about four metres back … two to three metres up … just below an imaginary line extending along the axis of the fully open lid" (SOS). Spaced omnis "1 – 2.5 m (3 – 8 ft) from the raised lid" (DPA) | Mostly room and image size. Piano image "from half left to half right" for solo classical (SOS). Classical convention is audience perspective (treble left), but practitioners disagree | Toward the tail: "decrease brilliance and increase warmth". Toward the keyboard: the opposite. "A move of only a few centimetres can make a large difference" (SOS) |

**Measured coherence data for the close pair (DPA, A1 string, mic 00 above the hammer vs a second mic along the string).**

| Mic spacing along string | 10 cm | 20 cm | 30 cm | 40 cm | 50 cm | 60 cm | 70 cm | 80–90 cm |
|---|---|---|---|---|---|---|---|---|
| Correlation | 0.95 | 0.86 | 0.72 | 0.60 | 0.40 | 0.25 | 0.20 | 0.10 |

DPA also measured level falling with height above the strings "as if it were the average of a line and a plane source". Level varied about 2–3 dB along a single string, and about 6 dB per dynamic step (p→mf→ff). Position 50 cm above the strings gave "the most balanced spectrum"; 1 m up, 60 cm from the arch, gave "a little more presence".

**Implementation.** For M/S output, form mid and side from *two physically distinct modal weight vectors* (two virtual mic positions), not from a decorrelator. Inter-channel coherence then arises naturally from mode-shape phase differences and falls with frequency, as measured. Per voice, apply the key-dependent pan only to the transient/knock path and optionally to a >1–2 kHz band. A fixed per-key pan on the whole tone would contradict the measured weak lateral cues during free evolution.

**Objective test.** Inter-channel coherence (1/3-octave, sustained tones) for a virtual close pair spaced about 50 cm along the strings should be around 0.4 at mid frequencies, following DPA's table. Long-term average spectra at each preset should differ from one another the way SOS describes (tail = warmer, keyboard side = brighter), by a few dB of tilt.

**Uncertain.** Published binaural measurements at the player's ears for a grand are few. Fontana's BiVib library (DAFx 2018) recorded grand and upright pianos at the pianist's listening point, and "listeners used interaural level difference cues". The ILD magnitudes per key were not extracted here.

### 4. Lid and rim early reflections vs the room

No published measurement of lid or rim reflection delays and levels by frequency was found. The table below is a **geometric model** (1 m of extra path ≈ 2.9 ms) using concert-grand dimensions: lid about 150 cm wide and up to about 275 cm long (US patent 7999163), long stick about 38° (SOS).

| Path (model assumption) | Extra path vs direct | Delay | First comb notch 1/(2τ) | Level re direct (assumed) |
|---|---|---|---|---|
| Lid reflection at close pair (mic 25–50 cm above strings) | 1.2–2 m | 3.5–6 ms | 85–140 Hz | −6 to −12 dB (direct dominates by proximity). DPA hears the comb as "almost imperceptible" because of the "wide" source |
| Lid as main HF path to audience (below the board plane, 4–10 m) | Lid image vs rim-diffracted direct: 0.5–1.5 m | 1.5–4 ms | 125–330 Hz | Above about 150–300 Hz the lid image *is* the dominant HF path (rim shadow). Below that, finite-reflector diffraction reduces it about 6 dB/oct (Rindel-type estimate: f ≈ c·a*/(2(a·cosθ)²) ≈ 150–200 Hz for a 1.5 m lid) |
| Rim interior and frame reflections at player or close mic | 0.5–1.5 m | 1.5–4 ms | 125–330 Hz | Low; mostly diffuse inside the case |
| Board underside → floor → listener | 0.5–1.5 m | 1.5–4 ms | – | Antiphase with top face at low frequencies (dipole). Level unmeasured |
| Room: first side or ceiling reflection | Studio: 2–5 m; hall: 5–15 m | 5–15 ms; 15–45 ms | – | Set by the room |

**Interpretation.** Everything the instrument adds arrives inside roughly 6 ms and fuses with the direct sound: it changes timbre and level, not spaciousness. The room supplies the spatial impression. That is why DPA found stick length changed level by only 1–2 dB at 60 cm from the rim, while removing the lid changed it by 5–8 dB.

**Implementation.** Use one shared fractional-delay tap per output for the lid, with a first-order high-pass at 150–300 Hz and a gentle HF shelf for the lid's absorption. Spread it over 2–3 sub-taps ±0.3–0.5 ms apart to mimic the wide source, which keeps notch depth to about 1–3 dB. Add one antiphase, low-passed, delayed tap of the board output for the underside and floor path. This naturally produces low-frequency cancellation in the plane of the rim and the measured back/front asymmetry at 250 Hz. Closed lid: remove the lid tap, add the cavity low-shelf (about +3 to +5 dB) and the HF cut. Total cost is negligible (a few dozen operations per sample, shared).

**Objective test.** Energy-time curve at each preset: the 0–6 ms window should contain the piano-intrinsic reflections, and the room's first reflection should be no earlier than its geometry allows. Comb ripple in 1/3-octave sustained spectra should stay under ±2 dB at close and audience points.

**Uncertain.** Every number in the table is geometric or assumed. The diffraction cutoff depends on incidence angle and lid shape, and the floor-path level is unknown. This is the weakest-sourced section; consider measuring it yourself with a sine sweep through a shaker on the bridge.

### 5. What listeners notice, and synthetic-vs-recorded tests

| Study | Design | Result | What gave synthesis away |
|---|---|---|---|
| Fletcher, Blackham & Stratton, "Quality of Piano Tones", JASA 34, 749–761 (1962) | 100-oscillator additive synth vs recorded Baldwin grand; juries of musicians and laymen; anechoic listening | Preliminary: musicians 90% correct, laymen 86%. With onsets and endings removed: 74% / 75%; mixed-order test 63% (50% = guessing). Later improved tones: the jury missed the real tone 74% of the time | "(1) the noise of the piano hammer striking the string, (2) the noise of the pedal dampening the tone, (3) higher background noise for the piano tones, (4) reverberation effects of the room". Also harmonic partials and equal decay rates. The jury "preferred the real piano tones with the high-impact noise for G2 and G3" |
| Beauchamp (Univ. of Illinois) et al., "A versatile wavetable-based model for synthesis of piano tones", JASA 110, 2691–2692 (2001), abstract | Synthetic vs original Yamaha Disklavier notes | "Subjects correctly identify full‑critical‑band‑model synthetic tones only about 60% of the time when compared to original sounds" | Not specified |
| Shi et al., arXiv 2104.12292 (2021) | 20 systems; crowdsourced MOS (1–5), 5 ratings per sample | Pianoteq "significantly preferred over every other synthesis method, and was even rated higher than natural piano audio (although not significantly so)" | Recording quality of the natural audio may confound the result |
| Renault, Mignot & Roebel (IRCAM), "Differentiable Piano Model for MIDI-to-Audio Performance Synthesis", DAFx20in22 (Vienna, 2022) | MOS vs Pianoteq 7 and recordings | "Physical-modeling-based models still achieve better quality". The thesis reports listeners hearing "a continuous back-ground noise in the lower frequencies" in the neural model | Low-frequency noise artifacts |
| Brandner et al., DAGA 2020 | Directivity-filtered playback, lid open vs closed | "Users accept the simulation and can hear clear differences between the closed lid and the open lid condition" | – |
| Fontana et al., JASA 2024; Fontana et al., SMC 2018 | Note localization at the player position | Key noise alone sufficed to localize seven notes. With binaural channels reversed, pianists "tended to indicate an approximate central position" | Missing key-position-dependent transient cues |

**Ranking for your model (my synthesis of the above):**
1. Attack transients, including the hammer impact and the keybed knock with key-position cues.
2. Partial decay behaviour and spectral slope (Fletcher: best quality at "2 db per 100-cps" partial slope; inharmonicity below middle C).
3. Listening position and lid state (clearly audible). Pianoteq users report microphone changes as more audible than changing the instrument model; this is anecdotal.
4. Lid and rim comb colouration (subtle).
5. Direct string radiation (inaudible).

Bank, Zambon & Fontana (IEEE TASLP 2010) state that their soundboard variants "should be evaluated from a perceptual point of view": no published test isolates radiation or directivity in a synth-vs-real comparison.

**Objective protocol.** Run ABX (target d′ ≈ 0, or identification no better than about 60% as in Fletcher's criterion) and MUSHRA with a hidden real reference, using published or licensed recordings for evaluation only (nothing ships). Present matched listening positions and include release and pedal events, because those were the original giveaways.

## Recommendations
1. Demote the string-direct path to −25 to −30 dB (high-passed), or repurpose it as a per-key-panned knock/precursor path.
2. Make the listening point a set of shared per-mode output-weight vectors (one per virtual mic) plus a lid-state EQ. Never render directivity per voice.
3. Add one spread lid tap and one antiphase underside/floor tap per output. Leave spaciousness to the room stage, which should start after 5 ms.
4. Provide three presets that match the measured placements: close pair (25 cm over strings, coherence about 0.4 at 50 cm spacing), player (binaural, transient-driven ILD), and audience (4 m out, 2–3 m up, just under the lid axis, image half-left to half-right).
5. Validate against the objective tests above, then run ABX/MUSHRA focused on onsets, releases and pedal noise before refining radiation further.

## Caveats
- The angle data come from Meyer via a 1999 magazine summary; check them against the book.
- The DPA data are a manufacturer's measurements on one Kawai grand.
- Brandner's measurements are near-field and non-anechoic.
- String-radiation figures are theoretical upper bounds, not measurements.
- The lid and rim delay table is geometric.
- Commercial "blind tests" (Pianoteq MOS) involve uncontrolled recording quality and say nothing specific about radiation.
- Source links were not included in this text; the full titles, journals and years above identify each source.
