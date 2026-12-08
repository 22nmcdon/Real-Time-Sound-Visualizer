# The Grand Piano "Knock" by Key: What Is Measured, What Isn't, and How to Model It Cheaply

**Bottom line:** No one has published per-key or per-register knock spectra and levels for a grand piano. Askenfelt's "−40 dB" is one note (C4, staccato, about mezzo forte, a Steinway C), measured as bridge acceleration below 2 kHz. It is not a register average and not a radiated-sound level. The best multi-piano data (Keane 2007, eight pianos) found the knock's spectrum changes very little from note to note. Most of the audible variation across the keyboard therefore comes from four things: how hard and when the key bottoms, the hammer mass, the hammer-shank mode, and how much the string tone masks the knock. The resonances themselves change little. In your engine, keep one shared body. Drive it through per-key input weights, with per-voice excitation and timing. Do not build a per-key resonator bank.

## TL;DR
- **Level:** Askenfelt (1993) measured the structure-borne component at "about 40 dB below the string partials". That comes from one note (C4, staccato, about mezzo forte, Steinway C 7½-ft), measured at the bridge below 2 kHz with the strings replaced by a 4 kg dummy mass. In the same study, the touch precursor sat about 25 dB below the string precursor. No published per-register or pp-to-ff level law for the radiated knock exists. Any velocity law you use is an estimate.
- **Spectra and variation:** Measured structural resonances are the soundboard (~100 Hz), keybed (95 and 330 Hz), rim (250 Hz), key resonances (290/440 Hz, plus ~900 Hz), and the hammer-shank mode (~260 Hz, audible from about A4 up). Keane found "very little difference in broadband spectra between notes" on each of eight pianos. Per-register difference is mostly masking (the knock is exposed in the treble, buried in the bass), plus excitation and timing. It is not mainly a change of modes.
- **Model:** Inject one short per-voice key-bottom force pulse into a shared keybed/rim modal bank of 8–16 modes, and into your existing 256-mode soundboard, through per-key input weights. Time the pulse from the measured key-bottom vs hammer-string offset: it lags at p, coincides at about mf, and leads at f. Add a per-voice 260 Hz hammer-shank resonator and a band-limited "tick" for the treble. Per-voice cost is tens of operations per sample for about 50–100 ms. Shared cost is negligible.

## Key Findings

### 1. Level of the knock against the string sound

**Measured (primary):**

| Quantity | Value | Conditions | Source |
|---|---|---|---|
| Structure-borne vs string partials | "about 40 dB below the string partials" | Bridge acceleration spectra, C4, staccato, strings replaced by 4 kg dummy; "The dummy-spectrum… extends up to only 2 kHz" | Askenfelt 1993, STL-QPSR 34(4):15–22, Fig. 4 |
| Damped-string (string-precursor) case vs dummy | "generally about 25 dB higher than for the dummy case" | Same set-up, transverse string motion damped | Askenfelt 1993 |
| Touch precursor vs string precursor | "typically 25 dB below" | Staccato touch | Askenfelt 1993 |
| String precursor vs first transverse wave | "1/3 – 1/5 of the transversal wave (−9 to −14 dB)" | Bridge acceleration | Askenfelt 1993 |
| Dummy-blow level | "mezzo forte blow on the dummy is compatible with pianissimo level in normal playing" | Bridge | Askenfelt 1993 |
| Broadband vs tonal, key vibration | Broadband acceleration "5–10 dB louder than the [tonal] for the first 50–100 ms" | Keys of 4 grands and 4 uprights | Keane 2007, Applied Acoustics 68(10):1104–1117 |
| Grand vs upright broadband | Broadband-to-tonal acceleration ratios "twice as large in the measured uprights as in the grands" | Same | Keane & Dodd 2011, restating Keane 2007 |
| Finger-key ("touch precursor") peak SPL | 56.2–63.5 dB (struck) vs 47.3–47.7 dB (pressed) | C4, 173 cm Yamaha grand, mic ~10 cm from strings, 100 Hz low-pass peak | Goebl, Bresin & Fujinaga 2014, JASA 136(5):2839–2850 |
| Touch noise SPL | Rose "from 62 to 65 dB" with initial key force of 2–3 N | Upright, 10 pianists, struck touch | Kinoshita et al. 2007, JASA 121(5) |

**Answer to "per note, per register or average?":** It is per note: one note, one touch, one piano, at the bridge. Askenfelt also notes that the radiated sound gets more thump than the bridge does: "other surfaces than the bridge, e.g. the rim and keybed, also radiates… We could thus expect more low-frequency 'thump' in the radiated sound than in the bridge vibrations." So −40 dB is an *upper bound on how quiet* the knock is in the bridge signal. The knock-to-tone ratio in radiated sound is likely somewhat higher (less negative). That last point is an inference from his statement, not a measurement.

**Velocity scaling: not measured as a law.** The only quantitative anchors are these:
- Askenfelt's finding that the structure-borne part depends on touch, not just hammer velocity. Legato touch gives "no touch precursor… at all"; strained touch gives "very much reduced".
- The 8–16 dB struck-vs-pressed difference in finger-key noise SPL (Goebl et al. 2014).
- Goebl's stimuli spanned hammer velocities of 0.37–4.07 m/s, but no knock-vs-velocity curve was published.

*Estimate (mine):* treat key-bottom impact force as proportional to key velocity at bottom. That gives knock amplitude rising about 20 dB per decade of key velocity, steeper than the string tone. Askenfelt's dynamic span pp–ff was 33 dB. Expect the knock-to-tone ratio to be about 5–10 dB worse (louder knock) at ff than at pp in struck touch, and near zero for a pressed pp. Validate this by ear. It is not a published figure.

### 2. Spectra and their structural origin

**Measured resonances (grand unless noted):**

| Frequency | Structure | Register where it matters | Source / quote |
|---|---|---|---|
| ~60 Hz | Largest broadband peak in key acceleration (mean of 8 pianos) | All (felt more than heard) | Keane 2007: "The largest peak in the BAC was found at 60 Hz" |
| 62 Hz | Concert grand soundboard mode 1 (2.9 m) | Bass/mid thump | Wogram, *Five Lectures* (1990) |
| 70 Hz | Upright keybed, lowest bending mode | Upright only | Keane & Dodd 2011, Acta Acustica 97(4):708–713 |
| 95 Hz and 330 Hz | Keybed | Mid (and bass, masked) | Askenfelt 1993: "keybed (95 and 330 Hz)" |
| 100 Hz | Soundboard | All | Askenfelt 1993: "soundboard (100 Hz)" |
| 102 Hz | Soundboard fundamental, finger-knock on upright assembly | n/a | Wogram, *Five Lectures* |
| 250 Hz | Rim | Mid/treble | Askenfelt 1993: "rim (250 Hz)" |
| ~260 Hz | Hammer head on flexible shank | Treble, "beginning somewhere around A4 (key 49)" | Conklin, *Five Lectures* |
| 290 and 440 (445) Hz | Key resonances, dominating the staccato touch precursor | Mid/treble | Askenfelt 1993: "two components at 290 and 440 Hz dominated the bridge" and "Surprisingly enough, these components were traced to resonances in the key" |
| ~900–914 Hz | Further transient component (attribution partly unreadable in the scan) | Treble | Askenfelt 1993 (figure fragment) |
| 300 Hz – 1 kHz | Higher soundboard and frame modes, "radiated approximately spherically" | Treble | Bork, Marshall & Meyer 1995, Acustica 81:300–308 (abstract) |
| Broadband to ~5 kHz | Radiated knock: flat to ~800 Hz, then −12 dB/octave | All; exposed in treble | Keane 2007; Keane & Dodd 2011 |

**By register (synthesis of the above; the assignments are my interpretation):**
- **Bass (A0–B2):** The knock is the 60–100 Hz body thump (soundboard mode 1, keybed 95 Hz). It is largely masked by strong low partials. Heavy hammers (around 11 g) mean high impact energy, but the energy sits in a band the string already fills.
- **Middle (C3–G5):** Keybed 95/330 Hz, soundboard 100 Hz, rim 250 Hz, and key 290/440 Hz. This is the region Askenfelt measured. Bank et al. (2010) single out the "characteristic knock sound of the middle and high notes" as what needs long soundboard responses.
- **Treble (A5–C8):** The knock is exposed. Keane: it is "readily audible in the extreme treble… and grows less so with lower notes as it becomes more heavily masked by the tonal component". The hammer-shank mode at ~260 Hz, the key resonances, and frame/soundboard modes from 300 Hz to 1 kHz dominate. Galembo (SMAC 03) says the treble knock "is 'colored' by the metal frame, in particular by the choice of material." Bork et al. report that high-note spectra contain noise components "arising from the excitation of the normal modes of the frame and sound board".

**Q and decay times:** No published values specific to the keybed or keyframe were found. Ege, Boutillon & Rébillat (2013, J. Sound Vib. 332(5):1288–1305) found that on a piano soundboard "the modal overlap appears to range from 30 percent at 150 Hz to 100 percent at 1 kHz, decreasing down to 60 percent at 3 kHz", so individual body modes are heavily damped above ~150 Hz. *Estimate:* keybed/rim modes with Q ≈ 10–30 (T60 roughly 50–200 ms at 100–300 Hz). Key resonances (290/440 Hz) decay faster, within about 20–40 ms, consistent with the 20–30 ms touch-precursor window. Tune these by ear; they are not measured.

### 3. Why the knock differs by key

**What is measured:**
- **Spectral shape barely changes between notes.** Keane 2007: "For each piano there was very little difference in broadband spectra between notes." So a per-key resonator bank with different frequencies per key is *not* supported by the data.
- **Hammer mass changes along the keyboard.** Conklin: "The largest bass hammers may weigh around 11 grams. The smallest treble hammers may weigh as little as 3.5 grams." Hammer and key inertia set the impact energy and the shank mode.
- **The hammer-shank mode (~260 Hz) becomes audible from about A4 up.** This is a real register-dependent knock feature (Conklin).
- **Key-bottom timing depends on regulation, and regulation varies key to key.** Askenfelt & Jansson (*Five Lectures*): "An increase in hammer-string distance from a normal 47 mm to 50 mm will result in a shift in the delay comparable to a change in level from mezzo forte to piano", and "if the regulation and hence the corresponding delays happens to vary between keys, the artist's performance is likely to be disturbed."
- **Position along the keybed is audible.** Fontana, Järveläinen, Papetti & De Pra 2024 (JASA 156(1):164–175) made "key impact noise without strings vibrations" by "decoupling the strings from the keyboard" on a Yamaha DU1A Disklavier upright at MIDI velocity 63. From that noise alone, 23 musicians localised the seven keys "A0, A1, Eb3, Eb4, Eb5, A6, and A7, positioned symmetrically around the center point Eb4" (azimuths −35.3°, −26.7°, −11.4°, 0°, 11.4°, 26.7° and 35.3°). Mean absolute azimuth error was 7.81° for the noise alone vs 7.16° for full tones. The knock is therefore a *spatial* cue tied to key position.
- **Masking by the string tone dominates audibility by register** (Keane 2007; Galembo).

**What is not measured:** the variation between neighbouring keys, local frame stiffness per key, and keybed mode shapes under a grand action. *Estimate:* across an octave of real keys, the knock level probably varies by a few dB (regulation, felt and key-weighting differences) and the timing by a few ms. Spectral colour varies only through the driving point on the keybed. Because the keybed is about 1.2–1.4 m long, its first 3–5 bending modes have nodes spread across the keyboard. That alone gives neighbouring keys smoothly varying, non-identical mode weights.

### 4. Timing and envelope

| Event | Timing vs hammer-string contact | Conditions | Source |
|---|---|---|---|
| Finger-key noise (touch precursor) | 20–30 ms before | Staccato C4, Steinway C | Askenfelt 1993: "the touch precursor lasts for about 20 - 30 ms" |
| Finger-key noise | 20 ms (very loud) to ≥200 ms (pianissimo) before | Struck touch, Yamaha grand | Goebl et al. 2014 (citing Goebl et al. 2005) |
| Touch noise | 40.1 ± 18.2 ms before (mean ± SD, n = 560) | Upright, struck touch | Kinoshita et al. 2007 |
| Key-bottom (keybed knock) | After at p; simultaneous at ~mf; before at f; offset "about 20 ms" | Grand, pp–ff spanning 33 dB | Askenfelt & Jansson, *Five Lectures* / JASA 88 (1990) |
| Key-bottom | Up to ~35 ms after at soft levels; moves "towards and beyond (that is before)" contact as velocity rises | Three grands (Steinway, Yamaha, Bösendorfer) | Goebl, Bresin & Galembo 2005, JASA 118(2):1154–1165 |
| Structure-borne "postcursor" | ~10–20 ms after (dummy) contact | Steinway C, C4 | Askenfelt 1993 |
| String precursor (longitudinal) | Begins "almost immediately" after contact; touch-independent | Same | Askenfelt 1993 |
| Action noise events | Three impulsive events: two at key/keybed impact, a third when the hammer returns to rest | Upright Disklavier, all seven keys | Fontana et al. 2024 |

**Envelope:** The finger-key click is a single sharp transient. The keybed knock is an impulse that rings through the body modes. *Estimate:* attack under 1 ms, then exponential decays set by each mode's Q, so the knock is perceptually over within about 50–100 ms in the middle register. This matches Keane's 50–100 ms broadband-dominant window in key vibration.

### 5. Perception

**Measured:**
- **Key-bottom sound is detectable.** Goebl et al. 2014, Experiment 2: 19 musicians told apart E7/F7 tone pairs with matched hammer velocity, with and without key-bottom impact, at 82.02% correct. The authors caution the cue "might be attributable to sounds associated with the mechanical components of the piano action" (possibly release sounds).
- **Finger-key sound is the cue for touch identity.** Identification was 63.59% with finger-key sounds present and 51.04% (chance) once they were removed. Only 11 of 22 listeners scored above chance.
- **Knock gives localisation.** Fontana et al. 2024: action noise alone localised nearly as well as full tones. The authors attribute this to a touch precursor that can trigger the precedence effect.
- **Treble quality depends on knock vs tone timing.** Galembo (SMAC 03): treble tone quality "is defined primarily by the temporal dynamics of the perceptually competing impact noise ('knock') and the string-born tonal element".
- **Both too little and too much knock are faults.** Keane 2007 summarises Blackham: "the knock is necessary to make piano tones sound natural". It also summarises Marshall & Nielsen: "under certain circumstances the knock noise can be too strong, leading to an unpleasant tone."
- **Askenfelt's precedence hypothesis:** at least the prominent touch precursor may be perceptible despite being much weaker, because it comes first.

**Not measured:** a threshold level at which the knock becomes "missing" or "distracting". There is no published psychometric curve.

### 6. How synthesizers represent the knock

| Approach | What it does | Source |
|---|---|---|
| Commuted synthesis | Soundboard/enclosure impulse response used as the string excitation. It can be "synthesized directly with enveloped noise" | Smith & Van Duyne 1995 (ICMC, pp. 335–342); Van Duyne & Smith 1995 |
| Nonlinear commuted, per-note wavetables | Inverse-filtered recordings; "The attack sound (the knock) of the high notes can be perfectly rendered only by using longer wavetables (≈ 5000 samples)"; "separate wavetables are needed for each note" | Bank & Sujbert, DAFx-02 |
| Long FIR / fast convolution | "1000-2000 tap FIR filters are needed at fs = 44.1 kHz" for tonality, but "for reproducing the characteristic knock sound of the middle and high notes, ten thousands of taps are needed" | Bank, Zambon & Fontana 2010, IEEE TASLP 18(4):809–821 |
| FDN soundboard | "good results for high piano notes, where simulating the attack noise (the knock) of the tone is the most important issue" | Bank 2000 MSc thesis, summarised in Bank et al. overview |
| Pianoteq (commercial) | Exposes "hammer noise" (Voicing) and "key release noise" (Action), both editable per note in the Pro version. A 2019 user noted "there is no parameter adjustment… to make [keybed knocks] more or less obvious" | Modartt user forum, not an official specification |

What this means for you: the published real-time models get key-dependent knock either from *measured per-note responses* or from a *long body response driven at the string*. You can't ship samples, so the equivalent is a shared modal body excited at a key-dependent point.

## Recommendations

**Architecture (cheapest physically justified variant):**

1. **Per voice (~0.1% of a core, active only about 50–100 ms):**
   - A key-bottom force pulse: half-sine, width 0.5–2 ms, narrower at higher velocity. Amplitude follows key velocity × effective key/hammer mass, using Conklin's 11 g → 3.5 g hammer taper as the mass curve.
   - Timing offset vs hammer-string contact: about +20 ms at p, 0 at mf, −3 to −5 ms at ff, after Askenfelt & Jansson and Goebl 2005. Add a fixed per-key offset of ±1–2 ms to mimic regulation scatter (estimate).
   - An optional finger-key click 20–200 ms *before* the note when "struck" touch is inferred from high velocity (Goebl 2014). Omit it for soft notes.
   - One biquad at ~260 Hz (hammer shank), faded in from about A4 upward (Conklin).
   - One band-pass "tick" (900 Hz – 5 kHz, short decay) scaled up in the treble, standing in for key resonances and frame modes.
2. **Shared (well under 1%):**
   - A keybed/rim modal bank of 8–16 modes: 60–62, 95, 100, 150, 250, 290, 330, 440 Hz and some at 600–1000 Hz, with Q 10–30 (estimated).
   - Each voice's pulse enters through a per-key input-weight vector, w_k(m) = φ_m(x_key), where φ_m is a simple beam/plate mode shape along the keybed (sin(mπx/L) is enough). This is what breaks up your "same 91 Hz thud": neighbouring keys get smoothly different mixes of modes. Per-active-pulse cost is 16 multiply-adds per sample.
   - Also feed the same pulse into your **existing 256-mode soundboard** through a second, smaller per-key weight vector. This represents the keybed → rim → soundboard path Askenfelt describes ("the structure adds low frequency 'thump'"). Keane & Dodd likewise found that the keybed is struck "by the falling key" and that "broadband key vibrations are almost completely determined by the keybed."
3. **Spatial:** pan the knock by key position in your mid/side stage. It is a measured localisation cue (Fontana et al. 2024), and should come out *more* lateral than the soundboard tone.
4. **Masking-aware level:** do not hand-shape the knock per register. Keep its level physically constant and let the string tone mask it. Then check that it is clearly audible from about C6 upward and nearly inaudible in the bass, as Keane and Galembo describe.

**Objective tests to hold the model to:**
- **Bridge-domain check (Askenfelt):** at C4, mf, staccato, the structure-only spectrum at the string-termination force should sit about 40 dB below the partial peaks below 2 kHz. The touch-precursor energy should be about 25 dB below the string-precursor energy.
- **Radiated broadband shape (Keane):** remove the harmonic peaks from the first 100 ms of the rendered output. The residual (broadband) spectrum should be roughly flat to ~800 Hz and then fall about 12 dB/octave, with only small note-to-note differences.
- **Variation metric (your own):** for adjacent keys, the knock-only renders should differ in the per-mode energy vector (e.g. 1–3 dB RMS spectral difference across 50–1000 Hz bands) while keeping the same overall spectral envelope. This catches the "identical thud" failure. The target values are an estimate.
- **Treble emergence time (Galembo):** for C7–C8, measure the time from onset until the tonal component exceeds the broadband component. It should be short (tens of ms) for a "good grand" preset.

## Caveats
- **The −40 dB figure is narrow.** It comes from one note on one Steinway C, at the bridge, below 2 kHz, with a dummy mass. My quotations come from scanned-text extracts of the STL-QPSR paper, verified only at the sentence level. Page-level context for the 290/440/914 Hz attribution and a 38 Hz resonance mention could not be read. Fontana et al. 2024 describe the touch precursor as "typically lasting 20–25 ms" with "a distinctive 'thud' noise radiating from the keybed"; the original says "20 - 30 ms".
- **Keane's "little difference between notes" is about key vibration** (with radiated pressure also reported) on eight pianos. It may hide small timbral differences that are audible.
- **Goebl 2014's key-bottom result** may partly reflect key-release sounds, as the authors acknowledge.
- **The Bork et al. 1995 numbers** (directivity, 300 Hz – 1 kHz modes) come from the abstract and secondary summaries of "Zur Abstrahlung des Anschlaggeräusches beim Flügel" [On the radiation of 'impact noises' from a grand piano], Acustica 81:300–308, not the full paper. Bork's related AES Paper 4158 (1996, PTB Braunschweig) states that grand-piano sound "contains noise components arising from the excitations of the normal modes of the sound board" and that "for the low components up to 200 Hz, the figure-eight-shaped radiation of the sound board is determined by its vibrational dipole character."
- **Pianoteq's internals** are not public. The forum statements are from users.
- **Open-source hobby repositories** (GitHub) report "knock 24–27 dB under the note". Those numbers are measured on their own renders or fitted to sample libraries, and are not evidence about real pianos.
- **Gaps in the published record:** Q, T60, velocity laws, neighbour-key variation, and keyframe modal data for grands are all absent. Every value given for them above is labelled as an estimate.
