<!-- The owner's second piano research, 7 Dec, kept as received. Asked for after round 3:
the bass too full and loud, the very top still like an electric piano's tine, and the pan by key wrong.
It is research, not a measurement of this repository: its figures are the papers', its recipes suggestions. -->

# Fixing the Bass, the Top Octave and the Stereo Image of a Physically Modelled Grand Piano: Published Measurements and Practical Recipes

Each of the three faults comes from the same root: the model sends the string's own spectrum straight to the output, but a real piano filters what reaches the listener. In the bass, the soundboard barely radiates fundamentals below about 100 Hz. In the treble, the "piano" sound is the fast-decaying string plus a broadband knock carried by the frame and board. In stereo, the image comes from board modes and microphone spacing, and the panning of keys plays only a small part. All three can be fixed cheaply, mostly with shared, linear processing.

## TL;DR

- **Bass:** measured spectra put the fundamental of A0 and G1 about 23–26 dB below the strongest of partials 2–10. By G2 it is back to about 0 dB. Board radiation efficiency is "very low below 80 Hz". Make the fundamentals radiate weakly: high-pass the dry path and weight the 256 board modes by radiation efficiency. Do not add more loss to the string. Then calibrate a per-key level trim to the published finding that higher notes are louder at the same velocity.
- **Top octave:** the fitted loss parameters of Bensa et al. (2003) give a C7 fundamental decay of about 80 dB/s from b1 alone, and about 98 dB/s with the frequency-dependent term. Partials 2, 3 and 4 decay at about 1.5×, 2.5× and 3.8× that rate. A tine-like top is mainly missing two things: the fast decay, and a broadband frame and keybed "knock" (structural resonances at about 95, 100 and 330 Hz) that competes with a nearly sinusoidal string tone.
- **Stereo:** at audience-like distances a grand has "no obviously clear directional source for any range of notes" (Decca engineers). Recordings get their width from spaced microphones, typically 30 cm apart, through decorrelated board and room sound. Build L = M + S and R = M − S, where M is the full mono model and S is a decorrelated board/room component that is zero below about 150 Hz. The mono fold is then exactly M, with no combing. With S at −6 dB relative to M you get an interchannel correlation of about 0.6 and lose only about 1 dB in mono.

## Key Findings

1. **The bass fundamental should be weak at the listener.** It is not weak on the string. Fletcher, Blackham and Stratton (1962) measured A0 partials 1–10 at −23, −29, −9, −19, 0, −3, −15, −28, −22, −12 dB, so the fundamental sits 23 dB below partial 5. Galembo et al. (2001) list "the radiation efficiency of the soundboard decreases rapidly in the lowest bass" as a design factor.
2. **A missing radiation stage is the most likely reason your bass sounds "too full".** Bank, Zambon and Fontana (2010) fold the board's impedance effects into the string's parameters and model only the radiation after the string. You should do the same. Making the bass strings lossier is the wrong fix.
3. **Your C7 target of about 80 dB/s is supported by published fits.** The fit gives b1 = 9.17 s⁻¹ at C7, which is 9.17 × 8.686 ≈ 80 dB/s. Adding the b2 term gives about 98 dB/s for the fundamental. At 25 dB/s your fundamental is 3–4× too slow.
4. **Askenfelt & Jansson (1990) measured hammer contact falling from about 4 ms in the bass to less than 1 ms in the highest treble; at the top that still spans several string periods, so the string barely excites anything above its first few partials.** Askenfelt & Jansson (1990, *Five Lectures*) put it as: "string resonances with period times essentially shorter than the contact duration will be only weakly excited by the blow". The string's contribution in the top octave is therefore nearly sinusoidal, much like a tine. What makes it sound like a piano is the knock, the decay and the halo of undamped strings.
5. **Stereo width in good piano recordings is deliberately limited and comes from spacing, not from key position.** Decca practice is a 30 cm spaced pair with the piano occupying "around 50%–75% of the whole width". Out-of-phase notes increase with spacing and "tend to be at the higher end of the frequency range".

---

## 1. The bass (A0–C3): too full and too loud

### 1.1 Numbers by register

| Quantity | Register | Value | Source (full citation) | Short quote |
|---|---|---|---|---|
| Partial levels 1–10, dB re. strongest (fundamental first) | A0 (27.5 Hz) | −23, −29, −9, −19, **0**, −3, −15, −28, −22, −12 | Fletcher, H., Blackham, E. D., Stratton, R. (1962). "Quality of piano tones." *J. Acoust. Soc. Am.* 34(6), 749–761. doi:10.1121/1.1918192 (Table I). Full text: https://physics.byu.edu/docs/publication/1504 | "These tones were produced on a good upright piano which was placed in the anechoic chamber." |
| Partial levels 1–10 | G1 (48.6 Hz) | −26, −17, **0**, −15, −18, −20, −14, −29, −20, −9 | Same paper, Table II | (upright piano, dynamic level not stated) |
| Partial levels 1–10 | G2 (98 Hz) | −1, **0**, **0**, −10, −6, −2, −1, −25, −18, −12 | Same paper, Table III | fundamental within ~1 dB of maximum |
| Fundamental vs strongest partial | A0, general | "as much as 25 dB lower" | Russell, D. A., Rossing, T. D. (1998). "Testing the nonlinearity of piano hammers using residual shock spectra." *Acustica/Acta Acustica* 84, 967–975. https://www.acs.psu.edu/drussell/Publications/pianohammer.pdf | "Sound spectra for the A0 string extend up to about 3000 Hz and contain up to 50 partials; the fundamental is as much as 25 dB lower than the strongest partial." (secondary; their reference is unresolved) |
| Spectral envelope | A0, Steinway C 224 cm | >100 partials to 4–5 kHz; formant-like groups of ~8 partials | Galembo, A., Askenfelt, A., Cuddy, L. L., Russo, F. A. (2001). "Effects of relative phases on pitch and timbre in the piano bass range." *J. Acoust. Soc. Am.* 110, 1649–1666 | "…a weakly radiated fundamental"; "groups of about eight partials between spectral minima, determined by the striking position of the hammer" |
| Board radiation efficiency | 6-ft grand | very low < 80 Hz; fair 100 Hz–1 kHz; high > 1.4 kHz | Suzuki, H. (1986). "Vibration and sound radiation of a piano soundboard." *J. Acoust. Soc. Am.* 80(6), 1573–1582. doi:10.1121/1.394321 (abstract; also restated in the review "Effect of Vibration Properties of a Resonance Board on Piano Timbre") | "The radiation efficiency below 80 Hz is very low. Sound is radiated fairly efficiently in the frequency range of 100 Hz–1 kHz, and very efficiently above 1.4 kHz." |
| Pressure/velocity ratio p/v_b | spinet board | peak ~1 kHz, falls below a few hundred Hz | Giordano, N. (1998). "Sound production by a vibrating piano soundboard: Experiment." *J. Acoust. Soc. Am.* 104(3), 1648–1653 | "largest at frequencies of order ∼1 kHz, and falls off below a few hundred Hz and above ∼5 kHz" |
| Favoured radiation band | grand | ~100–2000 Hz | Wogram, K. (1990). "The strings and the soundboard." In A. Askenfelt (ed.), *Five Lectures on the Acoustics of the Piano*, Royal Swedish Academy of Music No. 64. https://www.speech.kth.se/music/5_lectures/wogram/index.html | "In the lowest frequency region, the lack of separation between the upper and lower surface of the soundboard reduces the sound radiation (acoustic short-circuiting)." |
| Lowest board modes | upright, small grand | mean spacing ≈ 22 Hz (21 lowest modes) | Ege, K., Boutillon, X. "Vibrational and acoustical characteristics of the piano soundboard," arXiv:1212.3068 | "The average modal spacing… is about 22 Hz for these 21 lowest modes" |
| Bridge displacement, ff | C2–B5 | max ≈ 6 µm at 80–300 Hz | Askenfelt & Jansson (1992), cited in Ege, K., Boutillon, X., Rébillat, M. (2013). *J. Sound Vib.* 332(5), 1288–1305. arXiv:1212.2323 | "maximum values of the displacement at the bridge of ≈6 · 10−6 m in the frequency range [80-300] Hz" |
| Peak SPL vs hammer velocity (10 cm above strings) | C1, G2, C4, C5, G6 on three grands | 50.0 dB at 0.18 m/s → 110.4 dB at 6.8 m/s; ≈ 99 dB at 3 m/s (C4, forte) | Goebl, W., Bresin, R., Galembo, A. (2005). "Touch and temporal behavior of grand piano actions." *J. Acoust. Soc. Am.* 118(2), 1154–1165. doi:10.1121/1.1944648 | "minimum 0.18 m/s or 50.0 dB-pSPL… maximum 6.8 m/s or 110.4 dB-pSPL" |
| Level vs pitch at equal velocity | grands (Disklavier, Bösendorfer SE) | higher notes louder | Goebl, W., Bresin, R. (2003). "Measurement and reproduction accuracy of computer-controlled grand pianos." *J. Acoust. Soc. Am.* 114(4), 2273–2283. doi:10.1121/1.1605387 | "The higher the pitch, the louder the radiated sound at the same MIDI velocity." |
| Amplitude vs hammer velocity | 33–2096 Hz | peak amplitude linear in velocity (0.25–4 m/s) | Palmer, C., Brown, J. C. (1991). "Investigations in the amplitude of sounded piano tones." *J. Acoust. Soc. Am.* 90, 60–66 | "Peak amplitude of radiated piano sound was again linearly proportional to hammer velocity for a given frequency." |
| Typical hammer velocities | all | p ≈ 1 m/s, f ≈ 5 m/s; typical playing 0.7–1.25 m/s; Bösendorfer map MIDI = 52 + 25·log₂(v) | Goebl et al. (2005), citing Askenfelt & Jansson (1991); Goebl & Bresin (2003) | "between 40 and 60 MIDI velocity units (0.7–1.25 m/s)" |
| Hammer excitation bandwidth vs velocity | A0 hammer (Steinway D) | f_max = 763·v^0.41 Hz: 775 Hz at 1 m/s, 1370 Hz at 4 m/s | Russell & Rossing (1998), Table I | "fmax is 775 Hz at 1 m/s and 1370 Hz at 4 m/s" |
| Equivalent fundamental decay (bridge, mf, 2.2 m/s) | C2 | b1 = 0.25 s⁻¹ → ≈ 2.2 dB/s (T60 ≈ 27 s) | Bensa, J., Bilbao, S., Kronland-Martinet, R., Smith, J. O. (2003). "The simulation of piano string vibration: From physical models to finite difference schemes and digital waveguides." *J. Acoust. Soc. Am.* 114(2), 1095–1107. doi:10.1121/1.1587146 (Table I) | "b1 … 0.25 s⁻¹" (C2) |
| Overall decay times | low notes | up to ~20 s | Fletcher et al. (1962), abstract | "The decay can be as long as 20 sec for the lower notes and be less than 1 sec for the very high ones." |
| Double decay | trichords above ~160 Hz | bridge loss exceeds air loss by ~20 dB | Woodhouse, J. (2021). "A necessary condition for double-decay envelopes in stringed instruments." *J. Acoust. Soc. Am.* 150(6), 4375–4384. doi:10.1121/10.0009012 | "With the triple string, ηb rises above ηair by some 20 dB over the entire frequency range above about 160 Hz" |
| Prompt sound / aftersound | all multi-string notes | two-stage decay | Martin, D. W. (1947). "Decay rates of piano tones." *J. Acoust. Soc. Am.* 19(4), 535–541. doi:10.1121/1.1916516; Weinreich, G. (1977). "Coupled piano strings." *J. Acoust. Soc. Am.* 62, 1474–1484 | "An initial prompt sound with a large decay rate is followed by a slowly decaying after sound" (Nakamura, I. (1989), "Fundamental theory and computer simulation of the decay characteristics of piano sound," *J. Acoust. Soc. Jpn. (E)* 10(5), 289, summarising Martin) |

**How to read this.** In the measured A0 and G1 spectra, the energy that carries pitch and body sits in partials 3–10. A missing-fundamental pitch from those partials is what the listener hears. The fundamental becomes important again only around G2–C3 (98–131 Hz), which is where board radiation efficiency rises from "very low" to "fair". Galembo et al. (2004) add that "the inharmonicity is less important than the spectrum bandwidth in determining the timbre of piano bass tones" (Galembo, A., Askenfelt, A., Cuddy, L. L., Russo, F. A., *Acta Acustica united with Acustica* 90, 528–536). So in the bass, the bandwidth and formant grouping of partials 3–30 matter more than the fundamental.

**Gap you should know about.** I found no published table of fundamental against partials 2–10 for grand-piano bass notes at pp, mf and ff separately. The Fletcher tables come from an upright, and their dynamic level is not stated. The velocity dependence has to be inferred from the hammer: the excitation bandwidth grows roughly as v^0.41 (Russell & Rossing). At pp the upper partials drop away while the radiated fundamental stays weak. A pp bass note should therefore get duller and quieter, not "rounder with more fundamental".

### 1.2 The three features that matter most

1. **The ratio of fundamental to strongest low partial, by register.** Aim for about −20 to −26 dB at A0–G1, rising to about 0 dB by G2–C3. This is what separates "boomy" from "piano bass".
2. **Spectral bandwidth and formant grouping across partials 3–30.** This is set by the hammer and the strike point. Galembo's work shows bandwidth outweighs inharmonicity in the bass.
3. **Level against velocity and register, together with the two-stage decay.** At equal velocity the bass should be quieter than the middle (Goebl & Bresin 2003). Its early decay should be faster than its aftersound (Martin; Weinreich).

### 1.3 Real-time implementation

The budget assumed throughout: a 3 GHz core gives about 62,500 cycles per sample at 48 kHz. So 0.3% is about 190 cycles per sample per voice, and "a few per cent" shared is about 2,000–3,000 cycles per sample.

- **Radiation weighting on the board modes (no runtime cost).** Scale each of the 256 modal output gains by √σ(f_k), with σ(f) = 1/(1 + (f_c/f)^n). Start with f_c ≈ 100–150 Hz and n = 2–4, which follows Suzuki's "very low below 80 Hz, fair 100 Hz–1 kHz". This is the physical mechanism (acoustic short-circuit), applied where it belongs: between the board's velocity and the sound pressure.
- **High-pass any dry string-to-output path (one shared biquad).** If any string signal reaches the output without passing through the board, give that bus a 2nd-order high-pass at about 90 Hz (Q 0.707). It attenuates 27.5 Hz by about 20 dB, 55 Hz by about 9 dB and 110 Hz by about 1.6 dB. That matches the Fletcher A0 → G2 trend almost exactly. Because it is linear, put it on the summed bus, not per voice.
- **Drive the board with bridge force; output volume velocity.** The bridge-force spectrum contains a strong fundamental. Radiated pressure follows board velocity times radiation efficiency. Bank et al. (2010): "since the impedance of the soundboard is around a thousand times larger than that of the string, the only significant effect of the string–soundboard coupling is a change in the modal frequencies and decay times of the string." So set the string losses from decay data and the radiated colour from the radiation filter. If you also try to tame the bass through loss, it gets shorter as well as thinner.
- **Per-key level trim (free).** Use a 88-entry table of dB offsets applied after the hammer model, fitted so that level at equal hammer velocity rises with pitch. A starting point is to measure your own model's peak level per key at 1 m/s and match a target that is flat-to-rising from C2 to C5 (Goebl & Bresin 2003, qualitative). Keep the hammer's velocity law physical. The Bösendorfer SE map (25 MIDI units per doubling of velocity) is a reasonable velocity curve.
- **Two-stage decay on bichords and monochords.** In the lowest wrapped single- and bichord strings, the double decay can come from the two polarisations (Weinreich 1977; Woodhouse 2021). If you lack a second polarisation, follow Bank et al. (2010). Drive 5–10 "secondary resonators" from the hammer force on the lowest 6–10 partials, with a slower decay and weaker coupling to the board. That costs about 10 biquads per voice, roughly 50–100 cycles.

### 1.4 Objective measure to hold the model to

For each of A0, E1, A1, E2, A2 and C3, at hammer velocities of 0.5, 1.0, 2.2 and 4 m/s (roughly pp, mp, mf and ff), measure the following from the radiated output in the first 300 ms:
(a) **L1 − max(L2…L10)** in dB. Target: about −23 dB at A0, about −26 dB at G1, about 0 dB at G2 (Fletcher Tables I–III; upright, so allow ±5 dB).
(b) **Spectral centroid**, which should rise with velocity roughly as v^0.4 (Russell & Rossing's hammer law).
(c) **Peak level in a 10 ms RMS window against log₂(v)**, per key. Bass curves should lie below the C4 curve at equal v (Goebl & Bresin 2003).
(d) **Two-slope fit** of the first 10 dB against the next 20 dB of each low partial's envelope. Early decay should be faster than late decay.

### 1.5 What is uncertain or disputed

- **The upright data may not transfer to a grand.** The only partial-by-partial bass table (Fletcher 1962) is from an upright at an unstated dynamic. A concert grand's longer bass strings and larger board will probably radiate the A1–C2 fundamentals more strongly.
- **The Suzuki efficiency figures come from one instrument.** They are stated in Suzuki's own 1986 abstract ("The radiation efficiency below 80 Hz is very low… and very efficiently above 1.4 kHz"), but they were measured on a single 6-ft grand.
- **The level-velocity slope is unresolved.** Palmer & Brown (1991) found peak amplitude linear in hammer velocity, which is 6 dB per doubling. Goebl et al. (2005) report 50 → 110 dB over 0.18 → 6.8 m/s, which is about 11 dB per doubling. The two used different microphones, distances and metrics. I could not retrieve per-register dB gaps (Goebl's thesis, Table 2.3 / Fig. 2.11).
- **Nobody has formally tested whether double decay is audible.** Woodhouse (2021) notes that "there do not appear to be any published studies using formal psychoacoustical testing to verify this".

---

## 2. The top octave (C6–C8): why it sounds like a tine

### 2.1 Numbers by register

| Quantity | Register | Value | Source (full citation) | Short quote |
|---|---|---|---|---|
| Fitted loss parameters | C7 (L = 0.10 m) | b1 = 9.17 s⁻¹, b2 = 2.1×10⁻³ m²/s | Bensa et al. (2003), *J. Acoust. Soc. Am.* 114(2), 1095–1107, Table I, doi:10.1121/1.1587146 | "b1 … 9.17 s⁻¹ … b2 … 2.1×10⁻³" |
| Keyboard-wide fit (Yamaha C6, bridge accelerometer, 2.2 m/s ≈ MIDI 80) | all | b1 = 4.4×10⁻³·f0 − 4×10⁻²; b2 = 1.0×10⁻⁶·f0 + 1.1×10⁻⁵ | Bensa et al. (2003), Eq. 37 | "These simple empirical descriptions of b1 and b2 allow the reproduction of piano tones whose damping will be close to that of the perceived acoustic note." |
| Per-partial decay, σ_n ≈ b1 + b2(nπ/L)² (computed here) | C7 | n=1: 11.2 s⁻¹ ≈ **98 dB/s**; n=2: 17.5 s⁻¹ ≈ 152 dB/s; n=3: 27.8 s⁻¹ ≈ 242 dB/s; n=4: 42.3 s⁻¹ ≈ 368 dB/s | derived from Bensa Table I (inharmonicity correction neglected; it slightly increases the rates for n ≥ 2) | — |
| Same, b1 only | C7 / C8 | ≈ 80 dB/s / ≈ 160 dB/s (C8 extrapolated) | Bensa Eq. 37 | — |
| Comparison | C4 / C2 | ≈ 9.7 dB/s / ≈ 2.2 dB/s | Bensa Table I (b1 = 1.1 / 0.25 s⁻¹) | — |
| Total decay | very high notes | < 1 s | Fletcher et al. (1962) | "less than 1 sec for the very high ones" |
| No dampers | Steinway D | notes 72–88 (G♯6–C8); older Fazioli F278 from note 70 (F♯6) | Haigh, C., Dunkerley, J., Rogers, M. (2021). *Classical Recording: A Practical Guide in the Decca Tradition*, Routledge/AES, ch. 5 (Fig. 5.3). https://www.routledge.com/rsc/downloads/Classical_Recordings_9780429316852_-_Chapter_5_The_Piano.pdf | "the small, very thin strings in zone D do not have dampers because they do not naturally ring on long enough to need them" |
| Hammer contact time | bass to treble | contact falls from about 4 ms (bass; only about 10% of the fundamental period) to less than 1 ms (highest treble), which is still several treble periods; about ½ period in the middle | Askenfelt, A., Jansson, E. (1990). "From touch to string vibrations." In *Five Lectures on the Acoustics of the Piano*; Russell & Rossing (1998); Hall, D. E., Askenfelt, A. (1988). "Piano string excitation V: Spectra for real hammers and strings." *J. Acoust. Soc. Am.* 83, 1627–1638 | "the contact durations decrease from about 4 ms in the bass to less than 1 ms in the highest treble"; "For the treble hammers in a piano, however, the contact time is much longer than the fundamental period" |
| Consequence for string spectrum | treble | partials with period < contact time weakly excited; measured treble spectra fall faster than theory | Hall, D. E. (1990). "The hammer and the string." In *Five Lectures on the Acoustics of the Piano* (ed. A. Askenfelt, Royal Swedish Academy of Music), pp. 59–72; Hall & Askenfelt (1988), abstract | "at the treble end, the measured spectra fall off significantly faster than the predictions" |
| Spectral centroid vs contact | all | centroid ≈ 1/contact time | Woodhouse, J., *Euphonics*, §12.2 "Hitting strings: the piano and its relatives," https://euphonics.org/11-2-hitting-strings-the-piano-and-its-relatives/ | "In the treble, the hammers are heavy compared to the strings, and they remain in contact for several period-lengths… The spectral centroid more or less follows the inverse of the contact time." |
| Hammer force-pulse bandwidth | C8 hammer | up to ~10 kHz | Wogram (1990), *Five Lectures* | "Such a pulse corresponds to a spectrum, which spans a broad frequency range (up to 10 kHz for a treble hammer)." |
| Structure-borne "knock" at bridge | all notes | ~40 dB below string partials, extends to ~2 kHz; resonances: soundboard 100 Hz, keybed 95 and 330 Hz | Askenfelt, A. (1993). "Observations on the transient components of the piano tone." *STL-QPSR* 34(4), 15–22 (KTH) | "the string transmission gives the 'bite' in the attack of the piano tone, while the structure adds low frequency 'thump.'" |
| Treble tone quality = knock vs tone | treble | knock coloured by the metal frame | Galembo, A. (2003). "Quality of treble piano tones." *Proc. Stockholm Music Acoustics Conf. (SMAC 03)*. https://www.speech.kth.se/smac03/abs03_link.html | "the quality of a treble tone of the piano is defined primarily by the temporal dynamics of the perceptually competing impact noise ('knock') and the string-born tonal element" |
| Knock length in a filter model | middle and high notes | 10,000s of FIR taps (vs 1000–2000 for tonal colour) at 44.1 kHz | Bank, B., Zambon, S., Fontana, F. (2010). "A modal-based real-time piano synthesizer." *IEEE Trans. Audio, Speech, Lang. Process.* 18(4), 809–821. doi:10.1109/TASL.2010.2040524 | "for reproducing the characteristic knock sound of the middle and high notes, ten thousands of taps are needed" |
| Board above coincidence | treble | critical frequency ≈ 1.4–1.5 kHz; fundamental may radiate (and damp) more than partials 2–3 | Ege & Boutillon, arXiv:1212.3068 | "for the key D♯6 … the damping factor due to the acoustical radiation of the fundamental may be higher (supersonic waves) than the damping factors of the next two partials (subsonic waves)" |
| Attack-noise directivity | grand, all registers | stronger towards the pianist and the ceiling | Bork, I., Marshall, H., Meyer, J. (1995). "Zur Abstrahlung des Anschlaggeräusches beim Flügel." *Acustica* 81 (as summarised by Goebl, OFAI TR-2003-28) | "The hammer impact noises of the grand piano did not radiate equally strongly in all directions" |
| Sustain pedal effect | treble | no measurable change in partial decay | Lehtonen, H.-M., Penttinen, H., Rauhala, J., Välimäki, V. (2007). "Analysis and modeling of piano sustain-pedal effects." *J. Acoust. Soc. Am.* 122(3), 1787–1797. doi:10.1121/1.2756172 | "The sustain pedal is found to increase the decay time of partials in the middle range of the keyboard, but this effect is not observed in the case of the bass and treble tones." |

**What a real C7 or C8 is made of.** Four things combine:
(i) A string tone that is almost a sinusoid plus a weak second partial. The contact lasts several periods, so the higher partials are barely excited. The 3–3.8× faster decay of partials 3–4 then removes them within about 100 ms.
(ii) A fundamental that dies at roughly 80–100 dB/s at C7 and at well over 150 dB/s near C8. Even the fundamental of C8 is gone within about 0.4–0.6 s.
(iii) A broadband knock. Part of it comes through the string ("bite"), and part through the action, keybed and rim into the board ("thump", with resonances at 95, 100 and 330 Hz). It is coloured by the iron frame, and it is far below f0 in pitch.
(iv) A halo from undamped neighbours (G♯6 up), duplex and aliquot lengths and the three-string unison. Lehtonen et al. found that lifting the dampers does not change the treble's own decay. The halo therefore adds density, not sustain.

Askenfelt's −40 dB figure is measured at the bridge. In the radiated sound the knock is far more prominent, because the string's tonal energy is small and dies fast while the board and frame radiate efficiently above 1.4 kHz. That is why Galembo frames treble quality as knock *competing* with tone.

**What happens when contact time exceeds the period.** The hammer behaves as a soft, slowly released force acting on a string that completes several round trips while the felt is still compressed. The string acts as a low-pass filter on the force pulse. Its output is essentially f0, plus a little 2f0 at ff. The broadband part of the pulse, which reaches about 10 kHz for a treble hammer, still goes straight into the bridge and plate as a structural transient. Hall & Askenfelt's "measured spectra fall off significantly faster than the predictions" means a linear-hammer model will *overestimate* treble partials 2–4. Your implicit Stulov hammer probably gets this roughly right. But if your output has no separate broadband path, all you hear is the filtered sinusoid, which is the tine.

### 2.2 The three features that matter most

1. **Knock-to-tone balance and time course** (Galembo 2003). This is a broadband, partly sub-f0 transient lasting tens of milliseconds, against a weak tonal component.
2. **Fast, frequency-dependent decay**: about 80–100 dB/s for the C7 fundamental, with partials 2–4 at about 1.5×, 2.5× and 3.8× that rate.
3. **Undamped sympathetic halo with unison beating.** The string stops quickly, but the note does not stop dead: neighbours, duplex lengths and the board keep a faint, beating tail.

### 2.3 Real-time implementation

- **Fix the C7 decay first (free).** Per-period loop gain at f0 is g = 10^(−D/(20·f0)). For C7 at D = 90 dB/s that gives g ≈ 0.99506. Your current 25 dB/s corresponds to g ≈ 0.99863. Set the one-pole loss filter so that partials 2, 3 and 4 decay at about 1.5×, 2.5× and 3.8× the fundamental's rate. That reproduces σ_n = b1 + b2(nπ/L)² from Bensa's C7 parameters. Use the keyboard-wide fits as a baseline from C6 to C8, extrapolating carefully above C7.
- **A shared knock path into the board (per voice: about 10 cycles during contact only).** You already compute the hammer force. Send a copy, scaled by a register-dependent "frame share" (zero below about C5, rising towards C8) and high-passed or band-limited to the hammer's pulse spectrum, into the *shared* 256-mode board as a second input. This is Askenfelt's structural path, and it makes the board's own modes ring as the "tock".
- **A small shared "frame/keybed" resonator bank (shared: about 0.2% of a core).** Use 8–16 biquad resonators at about 95, 100 and 330 Hz plus a few plate modes, with Q giving a few tens of milliseconds of ring. Drive them with a short velocity-scaled pulse at each key-bottom and hammer impact. This adds the sub-f0 thump that a tine never has. Bank et al. needed "ten thousands of taps" to get this from FIR filtering, which shows how long and how low it is. Resonators are the cheap way to do it.
- **Undamped treble halo (shared: about 0.5–1% of a core).** Model G♯6–C8 (17 notes) as a bank of shared modal resonators, 2–3 partials per note. Use Bensa decay rates and slight unison detuning. Drive the bank from the board output, as Bank et al. (2010) drive "secondary resonators" from the summed string outputs through a gain matrix. That is 17 × 3 resonators × about 8 cycles ≈ 400 cycles per sample. Add a handful of resonators tuned to duplex-segment frequencies if you have scale data for the target piano.
- **Keep the unison.** Three detuned strings with weak coupling give double decay above about 160 Hz (Woodhouse 2021). In the top octave this mainly adds beating to the brief tail.

### 2.4 Objective measures: what separates a piano top from a tine

Measure the radiated output at C6, C7 and C8, at 1 and 4 m/s:
(a) **Decay rate of the fundamental in dB/s**, from a line fit over 20–300 ms. Target at C7: about 80–100 (Bensa). A tine-like model sits far below this, as yours does at 25.
(b) **Decay ratios of partials 2, 3 and 4 to partial 1.** Target about 1.5, 2.5 and 3.8 at C7.
(c) **Energy below f0 in the first 100 ms**, relative to energy at f0 (in dB). A piano's knock puts real energy at 95–330 Hz and across the band even for C8. A tine has almost none.
(d) **Inharmonic residual ratio.** Subtract the fitted partials and integrate the residual over 0–50 ms and 50–300 ms. The piano's residual is large early and decays within tens of milliseconds.
(e) **Spectral-centroid trajectory.** The centroid should start high (broadband knock) and collapse towards f0 within about 50–100 ms.

### 2.5 What is uncertain or disputed

- **The Bensa parameters are limited data.** They come from one Yamaha C6 at one velocity (2.2 m/s), measured at the bridge rather than in the radiated sound. They are "equivalent" parameters that absorb board coupling and unison effects. Above C7 they are extrapolations.
- **There are no published radiated knock-to-tone level ratios by note.** Askenfelt gives bridge-level figures (−40 dB), Galembo gives the perceptual framing, and Bork et al. give directivity. You will have to calibrate the knock gain by ear or against your own recordings, which are allowed as analysis references even though no samples will ship.
- **Duplex and aliquot effects are poorly quantified.** I found no peer-reviewed per-note measurements of duplex-scale contributions. Treat them as subtle.
- **The coincidence frequency is uncertain.** Ege & Boutillon show that in the treble the board's coincidence region (about 1.4–1.5 kHz) can make radiation damping of a fundamental higher than that of the next partials. The size of this effect on a specific grand is not established.

---

## 3. Stereo

### 3.1 Numbers by register and frequency

| Quantity | Value | Source (full citation) | Short quote |
|---|---|---|---|
| Directional image at audience distance | none for any range of notes beyond about 1 m; clear only from the player's position | Haigh, Dunkerley, Rogers (2021), *Classical Recording*, §5.4.2 | "although the instrument sounds wide, there is no obviously clear directional source for any range of notes once you stand more than about a metre away" |
| Target image width | piano 50–75% of the stereo stage; reverb 100% | same, §5.4.2 | "the width of the instrument on a classical piano recording should occupy around 50%–75% of the whole width" |
| Spaced-pair spacing (Decca technique) | ~30 cm optimum; ≤ 25 cm too mono; 45 cm too wide; 60 cm definitely too wide | same, §5.5.2 | "the optimum separation distance is about 30 cm (12″), measured from capsule to capsule, with full panning L-R" |
| Out-of-phase notes vs spacing | measured on all 88 notes of a Steinway D at 20, 40 and 60 cm: grows with spacing, concentrated in the treble | same, §5.5.3 (M. Rogers' test) | "The out-of-phase notes tend to be at the higher end of the frequency range" |
| Close vs distant pickup | closer = more hammer noise and clearer note layout | same, §5.5.1 | "Closer microphone positions… make the image of the notes' layout more distinct" |
| Diffuse-field coherence, spaced omnis | γ(f) = sin(kd)/kd. For d = 0.30 m: γ = 0.9 at about 144 Hz, 0.5 at about 346 Hz, first zero at 572 Hz. For d = 1 m: 43 Hz, 104 Hz, 172 Hz. For d = 0.17 m: 254 Hz, 610 Hz, 1009 Hz (omni-equivalent) | Kuttruff, H., *Room Acoustics*; as given in Martin, G., *Introduction to Sound Recording*, §10.4.4, https://www.tonmeister.ca/main/textbook/intro_to_sound_recordingch11.html | "the correlation coefficient of two spaced locations in a theoretical diffuse field can be calculated using … sin(kd)/kd" |
| Spaced vs coincident correlation | spaced: frequency-dependent; coincident: frequency-independent | Riekehof-Pharoah, H., Wittek, H. (2011). AES 130th Convention paper. https://www.hauptmikrofon.de/doc/AES_130_Riekehof_Wittek.pdf | "For coincident setups the signal correlation is the same for every frequency." |
| Single-recording datum (non-peer-reviewed) | sampled grand, spaced pair: correlation ≈ +0.95 below 125 Hz, ≈ 0 above | GitHub project "piano-emulator" (kasper0406), analysis of a commercial library | "The recording is +0.95 correlated below 125 Hz and near zero above, which is a spaced pair of microphones" |
| Low-frequency directivity | omnidirectional at low frequencies | Brandner, M., Meyer-Kahlen, N., Frank, M. (2020). "Directivity pattern measurement of a grand piano for augmented acoustic reality." *Fortschritte der Akustik – DAGA 2020*, 138–141. https://pub.dega-akustik.de/DAGA_2020/data/articles/000301.pdf | "At low frequencies the directivity plots for the grand piano show that sound is radiated into all directions" |
| Mid/high-frequency board behaviour | board breaks into opposing-phase zones; directional peaking | Wogram (1990); Chaigne, A., Cotté, B., Viggiano, R. (2013). "Dynamical properties of piano soundboards." *J. Acoust. Soc. Am.* 133(4), 2456 | "localization tends to broaden the cone of directivity and to reduce the number of lobes" |
| Commercial physical-model practice | sound field simulated; virtual omni pressure microphones; per-mic, per-channel delay mixer; head model | Modartt Pianoteq manual (v3.6/v4) and product page, https://www.modartt.com/pianoteq_standard | "The sound pressure is measured at the place where you place the microphone, thus simulates a perfect omnidirectional microphone." |

### 3.2 Where the image comes from, by frequency

This decomposition is my synthesis of the sources above, not a single published measurement.

- **Below about 150 Hz: board modes plus room; essentially mono.** The lowest board modes (spacing about 22 Hz) move the whole board. Directivity is omnidirectional (Brandner et al.). Any practical microphone spacing of 0.3 m or less gives γ ≥ 0.9 here. Key position contributes nothing, because wavelengths (over 2 m) are longer than the bridge offsets. The one recording datum (+0.95 below 125 Hz) agrees.
- **About 150 Hz to 1.5 kHz: dominated by board modes.** Each note excites many overlapping board modes with spatially distributed velocity. Two microphones see different modal mixtures, which is what produces partial decorrelation. With 30 cm spacing, coherence falls through 0.5 at about 350 Hz. Key position matters only for close microphones ("closer… makes the image of the notes' layout more distinct").
- **Above about 1.5 kHz (above coincidence): board, local string and hammer radiation, lid reflections.** Radiation becomes directional and lobed (Wogram; Chaigne et al.). Hammer noise is directional towards the pianist and the ceiling (Bork et al.). Key position is most audible here, but only in close or player-view pickups. This is also the band where spaced pairs produce out-of-phase treble notes (Rogers' test).
- **Room.** It sets the outer 100% of width (Decca) and the late-time decorrelation in every band above the room's Schroeder frequency.

So a pan law running A0 left to C8 right reproduces only the close, player-view convention ("pop and jazz"). It does so in every band at once, including the bass, where no real recording has positional information.

### 3.3 The three features that matter most

1. **Frequency-dependent interchannel coherence.** It should be near 1 below about 150 Hz and fall to about 0.2–0.6 above about 400 Hz. The sinc curve for a 30 cm spacing is a good template.
2. **A limited, stable width** (50–75% of the stage for the piano itself) with no "hole in the middle".
3. **Mono compatibility.** No note should collapse or comb when L and R are summed. Decca measures this per note on a phase scope, and the healthy picture is the "fat cigar".

### 3.4 Real-time two-output design that folds to mono cleanly

Use a **mid/side construction from the physics**:

- **M = your complete current model** (strings → board → radiation filter), summed to one channel. This carries all the body.
- **S = a decorrelated component** made from a *second* set of output weights on the same 256 board modes. Use weights w_S,k that are zero-mean across modes and set to zero for modes below about 150 Hz. Above that, ramp |w_S,k| up so that the S/M ratio follows the target coherence. Optionally add a decorrelated room-reverb side signal.
- **Output L = M + S, R = M − S.** The mono fold (L + R)/2 = M *exactly*. There is no comb filtering and no loss of body, whatever S contains.
- **Choose the width from one number.** Let r = S²/M² in a band, with M and S uncorrelated. Then the interchannel correlation is ρ = (1 − r)/(1 + r), and the level drop on folding to mono is 10·log₁₀(1 + r) dB. For example, S at −6 dB (r = 0.25) gives ρ = 0.60 and a 0.97 dB mono drop. S at −3 dB (r = 0.5) gives ρ = 0.33 and a 1.8 dB drop. So you can hit a sinc-like coherence target above 400 Hz while keeping the mono fold within about 1–2 dB.
- **Key position: level only, small, and on the direct component only.** If you want the player-view option, apply a constant-power ILD of at most about ±3–6 dB to a high-passed (above about 1 kHz) copy of the string and hammer output in S, never as an inter-channel delay. A delay τ between channels creates a mono notch at 1/(2τ); with 30 cm spacing, τ up to 0.87 ms gives a first notch near 572 Hz. A level-only S component cancels exactly in L + R.
- **Cost.** The second set of board output weights is 256 extra multiply-adds per sample (shared), about 0.4% of a core scalar and less with SIMD. The ILD path is about 2 multiplies per voice. You have no per-voice delays to manage.
- **If you want "real microphones" instead.** Pianoteq-style virtual omnis at positions 30 cm apart amount to two physically derived modal weight sets plus propagation delays. They reproduce real spaced-pair behaviour *including* its treble mono problems, which the Decca engineers manage by choosing the spacing. The M/S design gives you the image without inheriting that defect.

**What a mono piano loses.** A good mono piano loses width and envelopment: the decorrelated board and room components that give "size" and blend. A naive mono fold of a spaced pair also loses *timbre*. Out-of-phase treble notes partly cancel, and inter-channel delays comb the spectrum, so high notes thin out. The M/S design means only the first loss (width) ever happens.

### 3.5 Objective measures

(a) **Coherence in 1/3-octave bands**, from long-window cross-spectra of single notes and of a chord-and-pedal test. Compare against sin(kd)/kd for d = 0.3 m: about 0.9 at 144 Hz, about 0.5 at 350 Hz, near 0 (± sidelobes) above 600 Hz.
(b) **Mono-fold loss per note**: (L + R)/2 loudness against the mean of the L and R loudness. Target: within 1–2 dB on all 88 keys, and no 1/3-octave band losing more than 3 dB.
(c) **A Decca-style count of out-of-phase notes**: the number of notes whose broadband correlation is below 0. With the M/S design it should be zero.
(d) **Image width**: correlation-meter "fat cigar", that is, broadband correlation of about +0.3 to +0.7 for single notes.

### 3.6 What is uncertain or disputed

- **There is almost no published interchannel coherence measured on real piano recordings.** The only per-band figures I found come from a non-peer-reviewed hobby analysis of one sample library. The sinc model assumes a diffuse field, which the near-field of a board is not. Treat sinc as a template, not ground truth.
- **The ideal width is a matter of taste.** The Decca 30 cm / 50–75% guidance is practitioner judgement from classical recording. Pop and jazz deliberately use player-view, key-position imaging.
- **The frequency bands in 3.2 are an engineering synthesis.** I found no published partition of the image into key position, board and room by frequency.
