# Piano study, round 16: research brief

Three questions: what the sustain pedal does audibly beyond longer decays; how loud the dampers' and pedal's mechanical noises are; and how the attack thump varies with velocity and register, and in which band to measure it.

## How to read this brief

The research tools had limits. The session's network refused the hosts that hold most of the full texts: aaltodoc.aalto.fi (Lehtonen's papers and thesis), speech.kth.se (Askenfelt's lectures and the SMAC 93 proceedings) and ofai.at (Goebl). I stopped trying other hosts after those three failed. Web search still worked and showed passages from the full texts, so each number below carries a tag:

- **[E]** I saw this number in a passage quoted from the source during this session.
- **[A]** I saw only an abstract or a summary of the source, so the wording is second-hand.
- **[M]** This is from my own knowledge of the source. I could not check it against the text this session, so check it before relying on it.
- **[D]** I derived this from the cited numbers. It is not a measurement.

**Checked in round 16 (9 Dec).** The network then allowed aaltodoc.aalto.fi. Lehtonen's thesis and its six papers (among them Lehtonen et al. 2007 and 2009, and
Bank and Lehtonen 2010) were read there as text, for research only. Each tag below that was checked says so with "checked:" and its new tag. speech.kth.se and ofai.at
were not needed for anything fitted, so the Askenfelt and Goebl rows keep their tags.

**Excluded.** The searches kept returning GitHub pull requests from other piano-synthesis projects. They quote figures such as "octave sympathetic string −38 to −51 dB under the note", "pedal bloom on C4 about 17 dB under the note", "damper thump 23 dB below the note" and "release thud 30–600 Hz, 40–120 ms after release". These figures come from those projects' own software and test suites. They are not measurements of pianos, so none of them is cited below. Forum posts are used only where they describe a mechanism, and they are labelled as forum posts.

No audio was downloaded. Nothing below is an impulse response, a wavetable or a filter taken from a recording.

---

## 1. What the sustain pedal does beyond longer decays

### 1.1 Numbers found

| Effect | Number | Source | Tag |
|---|---|---|---|
| Energy in the residual (the signal with the struck note's partials removed), pedal down against up | **+5 to +30 dB on Bark bands 1–14 (0–2.5 kHz)**, from a 1 s excerpt 110 ms after the strike. The differences "start to decrease around 1.5 kHz, and finally roll off towards 0 dB around 2.5 kHz". | Lehtonen, Penttinen, Rauhala & Välimäki 2007, Sec. III B and Figs. 5–6 | checked: **[E]** for the range, the bands, the excerpt and the roll-off. The text does not say the rise is largest at low frequencies; that was [M] and is withdrawn (Fig. 6 itself was not seen). |
| The same measure for one note (C4) | Pedal-down level **about 10 dB higher** than the pedal-up reference | Lehtonen et al. 2007 | [E], quoted: "approximately 10 dB higher than in the reference case" |
| Spectrum between the partials | With the pedal down, "the spectrum contains additional components between the partials" | Lehtonen et al. 2007 | [E] |
| Noise floor | With the pedal down, "a floor noise appears for all the notes of the piano". The authors put it down to soundboard and string-set reverberation. | Schutz, Bertin, Slock, David & Badeau 2008, AES 124th Convention, paper 7427, abstract | [A] |
| Decay of the struck note's partials | Longer in the middle register; no change in bass or treble | Lehtonen et al. 2007, abstract | [E]. You already have this. |
| Noise before the onset in pedal-down recordings | Put down to contact between the dampers and the pedal mechanism when the pedal is pressed before the key | Lehtonen et al. 2007 | [E]; the passage was garbled in the excerpt |
| What gave a synthetic pedal away in a listening test | "In the middle range ... the synthetic sustain pedal is detected from **unnaturally regular and metallic decay** characteristics"; in low and high tones it was "perceptually indistinguishable". In the highest region tones were judged synthetic "if the decay process was too long and noisy". | Lehtonen et al. 2007, Sec. IV and V | checked: **[E]** for all of it |
| Pedal pressed just after the note (legato pedalling) | Lifting the dampers right after an onset strengthens sympathetic resonance from the weak co-excitation of other strings. The authors used this to detect the pedal from audio. | Liang, Fazekas & Sandler 2018, EUSIPCO, "Piano legato-pedal onset detection based on a sympathetic resonance measure" | [A]. No dB figure was found. |
| Coupling differs from string to string | The pedal model is a bank of about 1500 parallel second-order sections fitted to impulse responses of the soundboard and the string register. The paper describes how coupling varies across strings, not as a dB table. | Zambon, Lehtonen & Bank 2008, DAFx-08 (best paper) | [A] |

### 1.2 What was not found

- **Sympathetic level relative to the struck note, by register, at onset and over time.** No peer-reviewed table gives this as "dB below the struck note". Lehtonen et al. 2007 report a difference in residual energy between pedal down and pedal up, not a ratio to the note. Zambon et al. 2008 and Bank, Zambon & Fontana 2010 model the coupling but, as far as the abstracts show, do not publish the ratio. Weinreich's work on coupled strings is about the unison strings of one note (prompt sound and aftersound). It is not about other strings.
- **Level of a whole passage with the pedal against without ("bloom", "halo").** No measurement of a whole passage in a room was found. A 2025 paper on estimating pedal depth across room acoustics (arXiv 2507.04230) exists, but the search did not show any level figures from it.

### 1.3 A released note under the pedal against a damped one

| | Number | Source | Tag |
|---|---|---|---|
| Fall in energy from before damping to after | **About −30 dB for the lowest notes and −45 dB for the highest** | Lehtonen et al. 2007 | [E], quoted: "approximately −30 dB for the lowest tones and −45 dB for the highest tones" |
| Shape of the damped decay | Three intervals: free vibration, then damper–string interaction with rapid decay, then free vibration again. A soft tail can last **several seconds**, especially in the bass, because the damper does not fully stop the string. | Lehtonen, Askenfelt & Välimäki 2009, JASA Express Letters 126(2) EL49 | [E] |
| Range of damper height for part-pedalling | Very narrow: "roughly corresponding to 0.5 mm above full damping position"; the adjustment's steps were 0.08 mm. | Lehtonen et al. 2009 | checked: **[E]** |
| Timbre while the damper is in contact | A nonlinear limit on the string's amplitude moves energy from lower to higher partials in the bass and can excite modes the note did not have | Stulov, Välimäki & Lehtonen 2012, "Modeling of the part-pedaling effect in the piano" | [A] for Stulov et al.; checked in Lehtonen's thesis abstract, **[E]**: "the nonlinear amplitude limitation during the damper-string interaction can excite missing modes in the lowest piano tones" |
| When the damper falls | In one staccato example, the damper fell back on the string about 80 ms after the hammer hit it | Askenfelt & Jansson, KTH "Five lectures" (1990), timing chapter | [A] |
| Undamped decay rate of a note held under the pedal | In one example tone, the prompt sound fell at **about 8 dB/s** and the aftersound at less than a quarter of that (under 2 dB/s) | Weinreich, "The coupled motions of piano strings", KTH "Five lectures" (1990) | [E]. This is one tone, not a table by register. |

No source gives levels at exactly 0.5 s and 1 s after release. **[D]** Putting the figures above together for a middle-register note:

- **Under the pedal**, releasing the key changes nothing. The note is about 4 dB down after 0.5 s and about 8 dB down after 1 s, while it is still in its prompt sound.
- **Damped**, the note has already lost 30 to 45 dB within the damper-contact interval, which is about 0.1 to 0.3 s on the figure as I remember it [M]. In the bass, a tail is left that decays slowly.
- So the gap is **roughly 25 to 40 dB at both 0.5 s and 1 s**. It is smaller in the bass, where the tail is louder, and larger in the treble.

**[D] What this means for the listener's complaint.** The literature puts the pedal's audible effect in two places. Neither of them is the held decay time, which is the one thing your model already matches.

1. **Released notes overlap in a phrase.** This is a difference of 25 to 40 dB in what keeps sounding after each release.
2. **There is a bed of residual energy between the partials.** It is 5 to 30 dB louder below about 2.5 kHz and starts on every note.

If a pedalled phrase sounds like an unpedalled one, I would check both directly:

- Measure the energy at 0.5 s and 1 s after each release in a legato phrase, pedal up against pedal down. Expect a gap of tens of dB.
- Measure the residual energy by Bark band after removing the partials, pedal up against down. Expect +5 to +30 dB below 2.5 kHz.

Lehtonen's "unnaturally regular" finding is a warning about the second check. A resonance bed that is too clean or too periodic is noticed, but for the opposite reason.

---

## 2. Mechanical noises of the dampers and the pedal

### 2.1 Plain answer

I found **no published measurement** of any of these:

- the level of a damper landing on a string at key release, in dB relative to the note, or its spectrum or duration;
- the noise of the dampers lifting;
- the pedal's own thump;
- felt rub during part-damping.

I also found **no measurement comparing the player's position with one a few metres away**. Searches covered JASA, Acta Acustica, Acoustical Science and Technology (J-STAGE), DAFx, AES, patents and Lehtonen's thesis. Lehtonen et al. 2009 name the properties of the damper–string interaction as future work. I have not estimated a level to fill the gap.

### 2.2 What does exist

| Item | Finding | Source | Tag |
|---|---|---|---|
| The pedal's noise is a cue for listeners | Fletcher et al. list "the noise of the damping pedal", with the hammer's impact noise, among the features beyond the waveform that shape piano quality. Juries used such noises to tell real tones from synthetic ones, and a similar noise had to be added to the synthetic tones. | Fletcher, Blackham & Stratton 1962, "Quality of piano tones", JASA 34, 749–761, introduction and method | [E]. The second sentence comes from a scan I could not identify for certain. |
| When the damper lifts | The damper is lifted by the inner end of the key, about **15 ms before** the hammer strikes the string | Askenfelt & Jansson 1990, JASA 88, 52–63; KTH lecture "Measuring the timing" | [E] |
| What the damper does to a moving string | Rapid decay while in contact, the nonlinear amplitude limit, and energy moving up the spectrum (see §1.3). On this account, part-damping changes **the string's own spectrum**: partials are limited and missing modes appear. It does not add a separate noise. | Lehtonen et al. 2009; Stulov et al. 2012 | [A] |
| Damper contact before the onset | Pedal-down recordings showed a noise floor before the onset, put down to damper and pedal contact. The level was not given in the excerpt. | Lehtonen et al. 2007 | [E] |
| Order of magnitude of touch-dependent noises in general | Touch-dependent components measured at the bridge were **about 25 dB weaker than the string precursor** | Askenfelt 1993, SMAC 93 / STL-QPSR 34(4) | [E] |
| Damper meeting a vibrating string, described in a patent | "a delicate string vibration sound different from the normal music sound … duration … is short". The patent gives no level. | US patent 7642445 | [E] |
| How the noise arises (forum posts only) | A grand's dampers fall by gravity together when the pedal is let go. A fast release makes a louder thump. Some of the thump is the damper tray or rail returning to rest. | Piano World and PTG forum posts | Anecdote, not measurement |

**[D] Player against audience, by reasoning only.** The action, keys and pedal sit within about half a metre of the player's ears. The strings and soundboard are about 1 to 2 m away, and the lid sends their sound towards the audience. That geometry favours the mechanical noises at the player by a few dB compared with a distant listener, who hears mostly the lid's beam and the room's reverberant field. This is inference, not measurement; none was found.

A model that adds its damper noise to the string signal before one common radiation and room path keeps the noise-to-note ratio the same at every listening position. If the noise is too loud at the audience position, the likely cause is the noise's level or its separate path. Its timbre alone is a less likely cause.

The literature also suggests the landing should be mostly the string being choked and its spectrum reshaped, rather than a separate burst of noise. No source supports an 8 ms burst low-passed at 800 Hz.

---

## 3. The attack thump

### 3.1 The components and when they happen

| Component | Timing and behaviour | Source | Tag |
|---|---|---|---|
| Finger striking the key (the "touch precursor") | Present only with a struck (staccato) touch. It comes **20–30 ms** before the tone (Askenfelt), or about **35 ms** before it (Parncutt & Goebl), and is much weaker than the string precursor. The softer the touch, the longer it lasts. | Askenfelt 1993; Naganuma & Nakamura 1996, ASA 132nd meeting, 4pMU13; Parncutt & Goebl 2022, Oxford handbook chapter "Piano" | [E] for Askenfelt; [A] for the other two |
| Key reaching the keybed | **Up to 35 ms after** hammer–string contact in very soft notes. About simultaneous at **mezzo forte**. A few ms **before** hammer–string contact at forte. | Goebl, Bresin & Galembo 2005, JASA 118, 1154; Askenfelt & Jansson 1990 | [E] for 35 ms and mf; [M] for "a few ms before" (a Haptics 2009 talk gives "up to 5 ms") |
| Where the low-frequency thump comes from | "The string transmission gives the 'bite' in the attack, while the structure adds low frequency 'thump'." Askenfelt & Jansson's lecture attributes the thump to the key striking the key frame and names the soundboard, keybed and rim as the resonators. | Askenfelt 1993; Askenfelt & Jansson, KTH "Five lectures" | [E] |
| Noise of the hammer hitting the string | The most prominent impact sound, **most audible in the treble**, and it "cannot be changed with type of touch independently of hammer velocity" | Goebl, Bresin & Galembo 2004, ISMA (OFAI TR-2004-02) | [E] |
| Longitudinal (phantom-partial) components | At fortissimo, these were **audible up to C5 (523 Hz)**; "the effect of longitudinal components for the range A3–C5 is subtle", so modelling them up to about A3 is acceptable. | Bank & Lehtonen 2010, JASA 128(3) EL117; Lehtonen 2010 thesis abstract | checked: **[E]** |

### 3.2 Levels

| Quantity | Number | Source | Tag |
|---|---|---|---|
| String precursor against the first transverse wave, from bridge acceleration | **−9 to −14 dB** | Askenfelt 1993 | [E]; the passage was garbled in the excerpt |
| Touch-dependent components (finger, keybed) against the string precursor | **About −25 dB** | Askenfelt 1993 | [E] |
| Hard against soft touch at matched loudness (G3, G4, G5) | Spectral differences only at G5. They were at most **about 1.5 dB** and only in limited bands. Some listeners could tell the touches apart, others could not. | Suzuki 2007, Acoust. Sci. & Tech. 28(1), 1–6 | [A] |
| Whether listeners notice a key-bottom or finger-key sound | Musicians told tones with and without a key-bottom sound apart (about 82 % correct for pairs). With finger-key sounds the figure was about 64 %. | Goebl, Bresin & Fujinaga 2014, JASA 136(5), 2839–2850, experiments 1 and 2 | [A] |
| How the tone's level grows with velocity | Peak radiated amplitude is roughly proportional to hammer velocity | Askenfelt & Jansson (as summarised in a McGill thesis); Palmer & Brown 1989, JASA 85 S1, S142 | [A] |
| Brightness against velocity | The hammer's force pulse gets shorter and brighter as velocity rises, because the felt compresses nonlinearly. The impact spectrum reaches **about 10 kHz** for a treble hammer. | Hall & Askenfelt 1988 [M]; Smith & Van Duyne 1995, ICMC, "Commuted piano synthesis"; Askenfelt & Jansson "Five lectures" | [A] |

**No measured table of thump level against both velocity and register was found.** A 2026 Forum Acusticum paper (Miranda Valiente et al., "Physics-based modelling of mechanical impact noise in piano acoustics: hammer–string acceleration noise") models the sound radiated directly by the hammer. It reports that in some cases this sound is masked entirely. Its levels against the string sound were not visible [A].

### 3.3 Which band is heard as knock

No perceptual study was found that identifies the band listeners hear as "knock". The evidence on frequency:

- **The keybed's own mode.** The lowest bending mode of an upright's keybed is about **70 Hz**. A replacement keybed lowered that peak by about 10 dB (Keane & Dodd, "Subjective assessment of upright piano key vibrations", Acta Acustica united with Acustica) [E]. This is an upright, so it may not carry over to a grand.
- **A keybed thump in a synthesis patent** has its main component at **150–200 Hz**. This is a design parameter, not a measurement [E].
- **A soundboard "knock" at low frequency**, kept in the residual with the attack transient (Bank & Lehtonen 2010) [E].
- **The hammer's bite and click** are broadband, up to about 10 kHz in the treble. Askenfelt calls this part the "bite".

### 3.4 How to measure across pp, mf and ff [D]

These suggestions follow from the sources above. None of them is a published method.

1. **Tie the window to the key-bottom time, not the onset.** The keybed's impact moves by about 40 ms across the dynamic range: up to 35 ms after the hammer at pp, and before it at ff. A fixed 0–30 ms window from the onset therefore misses the keybed at pp and includes it at ff. Measure the thump in a window around the model's own key-bottom event. Measure the touch precursor separately, in the 20–35 ms before the onset.
2. **Measure in three bands, not one:**
   - below about 150 Hz, for the keybed and the structure's thump (the 70 Hz mode);
   - from 150 Hz to 0.8 f0, for the knock. For C5 the top of this band is 418 Hz.
   - the gaps between partials up to about 5 kHz, for the hammer's click. Askenfelt places this in the treble, and C5 is at the top of the register where longitudinal components are audible.
3. **Weight by loudness, not energy.** By ISO 226:2003, at 40 phon (pp) the ear needs **24.4 dB** more sound pressure at 100 Hz than at 1 kHz to hear the same loudness, and **5.0 dB** more at 400 Hz. At 80 phon (ff) the gap shrinks to **12.5 dB** at 100 Hz. (Round 16: [M] corrected to [D]. These are computed by the standard's formula from its Table 1 parameters, as `piano16/measures16.py` holds them; the brief's 20, 4 and 8 were low. The 40-phon contour comes out at 64.4 dB at 100 Hz. The parameters were not checked against the standard's text, which is not free to read.) So a thump that is 1.6 dB higher in energy below 0.8 f0 can be much louder if C5's thump sits nearer 300–400 Hz than its neighbours' thumps do. The same applies if C5's thump lies partly outside the measured band, in the inharmonic click.
4. **Allow for masking.** Masking spreads upwards, so energy below f0 is barely masked by the tone. Energy between the partials is masked. A partial-loudness measure that counts the tone's masking would rank keys by what is actually heard (Moore, Glasberg & Baer 1997 [M]). (Round 16 used a simpler one, not Moore's: Terhardt's spreading slopes over the Bark scale and Johnston's 14.5 + z dB offset for a tone masking a noise, both [M], with Zwicker's sones. `knock16.py`, and the page, report that the measure did not agree with the owner's ear on C5.)
5. **Expect the gap to change with velocity.** The tone grows roughly in proportion to velocity. The keybed thump changes its timing with velocity, and the low band's loudness grows steeply. Longitudinal components grow faster than the transverse vibration (Bank & Sujbert 2005 [A]; the square law is [M]). If C5 stands out by the same amount at every velocity, that points to a fixed feature such as a resonance or a band edge more than to velocity scaling. That last point is an inference.

---

## Where sources disagree

- **Key-bottom timing at pp.** Goebl et al. 2005 give "up to 35 ms after hammer–string contact". A Haptics 2009 summary gives "up to 40 ms". A later perception paper gives about 20 ms. That last figure is a different measure, so the three should not be combined.
- **Lehtonen et al. 2007, which register the synthetic pedal failed in.** The abstract says the pedal's effect on decay is in the middle register. A secondary summary says the algorithm failed in the middle range. These agree in direction, but the exact wording needs checking.
- **The date of Askenfelt's SMAC paper.** It is cited as both 1993 and 1994. The proceedings are 1993.
- **Localising keys by their mechanical noise.** Fontana and colleagues found in 2024 that listeners can place a note on the keyboard from its key noise alone. An earlier Fontana & Avanzini paper argued that the keybed's transient cannot give a precise position. This matters for how localised your mechanical noises should sound.

## References

- Askenfelt, A. (1993). Observations on the transient components of the piano tone. *Proc. SMAC 93*, 297–301; also KTH STL-QPSR 34(4), 15–22.
- Askenfelt, A. & Jansson, E. V. (1990). From touch to string vibrations. I: Timing in the grand piano action. *JASA* 88(1), 52–63. Also the lecture chapter in Askenfelt (ed.), *Five Lectures on the Acoustics of the Piano*, KTH 1990.
- Askenfelt, A. & Jansson, E. V. (1993). From touch to string vibrations. III: String motion and spectra. *JASA* 93(4), 2181–2196.
- Bank, B. & Lehtonen, H.-M. (2010). Perception of longitudinal components in piano string vibrations. *JASA Express Letters* 128(3), EL117–EL123.
- Bank, B. & Sujbert, L. (2005). Generation of longitudinal vibrations in piano strings: from physics to sound synthesis. *JASA* 117(4), 2268–2278.
- Bank, B., Zambon, S. & Fontana, F. (2010). A modal-based real-time piano synthesizer. *IEEE TASLP* 18(4), 809–821.
- Fletcher, H., Blackham, E. D. & Stratton, R. (1962). Quality of piano tones. *JASA* 34, 749–761.
- Fontana, F. et al. (2024). Acoustic cues of keyboard mechanics enable auditory localization of piano keys (title as listed). University of Udine repository.
- Goebl, W., Bresin, R. & Galembo, A. (2004). Once again: the perception of piano touch and tone. *Proc. ISMA 2004* (OFAI TR-2004-02).
- Goebl, W., Bresin, R. & Galembo, A. (2005). Touch and temporal behavior of grand piano actions. *JASA* 118(2), 1154–1165.
- Goebl, W., Bresin, R. & Fujinaga, I. (2014). Perception of touch quality in piano tones. *JASA* 136(5), 2839–2850.
- Keane, M. & Dodd, G. Subjective assessment of upright piano key vibrations. *Acta Acustica united with Acustica*.
- Lehtonen, H.-M., Penttinen, H., Rauhala, J. & Välimäki, V. (2007). Analysis and modeling of piano sustain-pedal effects. *JASA* 122(3), 1787–1797.
- Lehtonen, H.-M., Askenfelt, A. & Välimäki, V. (2009). Analysis of the part-pedaling effect in the piano. *JASA Express Letters* 126(2), EL49–EL54.
- Lehtonen, H.-M. (2010). *Analysis, perception, and synthesis of the piano sound*. Doctoral thesis, Aalto University.
- Liang, B., Fazekas, G. & Sandler, M. (2018). Piano legato-pedal onset detection based on a sympathetic resonance measure. *EUSIPCO 2018*.
- Miranda Valiente, P. et al. (2026). Physics-based modelling of mechanical impact noise in piano acoustics: hammer–string acceleration noise. *Forum Acusticum 2026*, Graz.
- Naganuma, D. & Nakamura, I. (1996). The touch precursor of the piano tone. ASA 132nd meeting, Honolulu, 4pMU13 (*JASA* 100(4, Pt 2), 2779).
- Palmer, C. & Brown, J. C. (1989). Influence of hammer velocity in piano sound (abstract). *JASA* 85(S1), S142.
- Parncutt, R. & Goebl, W. (2022). Piano. In an Oxford handbook chapter, as cited.
- Schutz, A., Bertin, N., Slock, D., David, B. & Badeau, R. (2008). Piano "forte pedal" analysis and detection. *AES 124th Convention*, paper 7427.
- Smith, J. O. & Van Duyne, S. A. (1995). Commuted piano synthesis; and Developments for the commuted piano. *Proc. ICMC 1995*.
- Stulov, A., Välimäki, V. & Lehtonen, H.-M. (2012). Modeling of the part-pedaling effect in the piano.
- Suzuki, H. (2007). Spectrum analysis and tone quality evaluation of piano sounds with hard and soft touches. *Acoust. Sci. & Tech.* 28(1), 1–6.
- Weinreich, G. (1977). Coupled piano strings. *JASA* 62, 1474–1484; and "The coupled motions of piano strings", in *Five Lectures on the Acoustics of the Piano*, KTH 1990.
- Zambon, S., Lehtonen, H.-M. & Bank, B. (2008). Simulation of piano sustain-pedal effect by parallel second-order filters. *Proc. DAFx-08*, Espoo.
- ISO 226:2003, Normal equal-loudness-level contours. Moore, B. C. J., Glasberg, B. R. & Baer, T. (1997). A model for the prediction of thresholds, loudness and partial loudness. *J. Audio Eng. Soc.* 45, 224–240.
