# Piano model, study round 17: the damper squeak and the voicing span

Research brief, 9 December 2026. No repository was touched; no audio was fetched.

**Tags.** [E] seen in the source's own text this session. [A] seen only in an abstract, catalogue record or a search engine's summary of the page (the page itself could not be opened). [M] from memory, not checked this session. [D] derived here, with the working shown or the script named.

**What could and could not be read.** Only `aaltodoc.aalto.fi` gave full texts (through its repository API, `server/api/core/...`; the web pages are behind a bot wall). That covered the Aalto dissertations of Lehtonen (2010), Rauhala (2007), Pakarinen (2008), Erkut (2002) and Järveläinen (2003) with their reprinted papers, Gabrielli et al. (2013), and the 2026 JAES review *Four Decades of Digital Waveguides*. `speech.kth.se` does not resolve through the proxy (the KTH pages live at `www.speech.kth.se`, which is not allowed); `ofai.at` redirects to `www.ofai.at`, which is not allowed. Also blocked: ccrma.stanford.edu, JASA/AIP, AES, HAL, arXiv, PubMed, core.ac.uk, the authors' own pages (Bank, Stulov, Russell), and Zenodo's API (403). So everything from Smith, Jaffe and Smith, Hall, Stulov, Russell, Conklin and Chaigne and Askenfelt below is [A] or [M], never [E].

---

## Short answers

1. **The hypothesis survives, and the numbers make it likely.** No paper found measures a pitch glide caused by moving a one-pole loop filter, but every ingredient is in print: the one-pole loop filter's delay is normally ignored because its coefficient is small (Laurson et al. 2001 [E]); changing the coefficient mid-note gives audible artefacts and the published remedy is to move only the gain (Erkut et al. 2000 [E]); a linear-phase (symmetric FIR) damping filter keeps tuning fixed while its brightness changes (Smith, CCRMA [A]). Worked through [D]: moving a one-pole pole from 0.05 to 0.5 drops C7 by about 65 cents and C8 by about 110, against an audibility threshold of about 20 cents (0.1 ERB, Järveläinen 2003 [E]). A4 moves 15 cents, under its threshold. The effect grows with pitch, as the listener reports. Separately, **real grand pianos have no dampers on roughly their top 18 to 22 notes** [A], so a model that damps those keys at note-off is doing something the instrument never does.
2. **A real damper does not glide.** Nothing found measures a frequency shift from damping. Lehtonen, Askenfelt and Välimäki (2009) measure decay rates, levels and timbre through the damper's landing and report no pitch change [E]. A resistive load changes damping, not effective length (Erkut 2002 [E]); the frequency change implied by the damping alone is under 0.1 cent in the treble [D].
3. **Voicing span.** No text I could read gives a measured dB of energy above 2 kHz between soft and hard hammers, or between one piano before and after voicing. The fragments: the largest change one voicing made to any mode was 3 dB, at the 11th partial (Stulov 2005 [A]); a technician holds effective stiffness to within 5 to 10 per cent (Hall [A]); hammers that are "too hard" or "too soft" differ in their high harmonics by amounts that are "easily measurable" (Hall [A]). A toy hammer model [D] says the effect of a given felt change on the high band is **about three times larger at pianissimo than at fortissimo**, so the control should not have one span at every velocity. A defensible derived span is given in section 2.4. It is wider than 7 dB at soft and moderate blows, narrower at ff.

---

## 1. The squeak after high keys are let go

### 1.1 Does a moving loop low pass glide the pitch? (derived)

For the loop low pass H(z) = (1-p)/(1 - p z^-1), the phase delay at DC is p/(1-p) samples [D]. At the fundamental it is a little less, because the one-pole's delay falls with frequency. If the string is tuned with the open filter, and the pole then moves to the damped value, the loop's total delay grows and the fundamental falls. At 48 kHz, solving ω(D + τ_H(ω)) = 2π exactly (script `/tmp/claude-0/s/276333315972/scratchpad/glide.py`) [D]:

| Note | f0 (Hz) | Loop (samples) | Pole 0.05 to 0.2 | 0.05 to 0.5 | 0.05 to 0.8 | 0.1 ERB threshold |
|---|---|---|---|---|---|---|
| A4 | 440 | 109 | -3 cents | -15 | -60 | 28 cents |
| C6 | 1047 | 46 | -7 | -35 | -129 | 23 |
| C7 | 2093 | 23 | -15 | -66 | -204 | 21 |
| A7 | 3520 | 14 | -23 | -98 | -251 | 20 |
| C8 | 4186 | 11.5 | -27 | -110 | -261 | 20 |

For scale [D]: a pole of 0.5 is a -3 dB point near 5.5 kHz, and 0.8 near 1.7 kHz (at 48 kHz). The thresholds use ERB = 24.7(4.37 f/1000 + 1) [M, Glasberg and Moore's formula] and the 0.1 ERB found for initial pitch glides in string tones by Järveläinen and Välimäki (ICMC 2001), as summarised in Järveläinen (2003), *Perception of attributes in real and synthetic string instrument sounds*, summary of publication [P3] [E]. The same thesis, §4.4.3, quotes 0.15 to 0.2 ERB for detecting glides below 2 kHz (Madden and Fire 1997) [E].

So, with any damped setting that darkens the loop audibly, the treble glides by several times the threshold, falling as the damper lands and rising again on the bounce. A down-up-down glide of tens to hundreds of cents in 8 to 15 ms, centred at 2 to 4 kHz, is a fair description of a squeak, and a listening position with lifted treble would make it worse. The same move is under threshold or near it at A4, which is consistent with it being heard only on high keys. It is also more than a glide: the one-pole's delay is frequency dependent, so the partials also move relative to one another (next table).

**Re-tuning the delay line only fixes the fundamental.** If the fractional delay is adjusted every sample to keep partial 1 in tune, the upper partials still move, because the one-pole's phase delay differs between them [D, same script]:

| Note, pole move | partial 2 | partial 3 | partial 4 |
|---|---|---|---|
| C6, 0.05 to 0.5 | +2 cents | +5 | +8 |
| C7, 0.05 to 0.5 | +12 | +24 | +35 |
| C8, 0.05 to 0.5 | +47 | +79 | +99 |
| C7, 0.05 to 0.8 | +89 | +137 | +164 |

Compensating the delay therefore helps the midrange and only partly helps the top octave. Moving an allpass (Thiran) fractional delay every sample also brings recursive-filter transients of its own: Välimäki and Laakso (1998) is the standard reference on suppressing them (cited in Erkut et al. 2000, reference [20] [E]; content not seen). Laurson et al. (2001, p. 39) chose a Lagrange FIR over an allpass for this reason: "we find it easier to generate clean vibrato and glissando tones with it" [E].

### 1.2 What the literature says about time-varying loop filters (question 1a)

- **Erkut, Välimäki, Karjalainen and Laurson (2000)**, *Extraction of physical and expressive parameters for model-based sound synthesis of the classical guitar*, AES 108th Convention, preprint 5114, §3.1 "Damping", p. 7 [E]: "An obvious choice is to change the loop-filter parameters ... Without any transient-elimination scheme [Välimäki and Laakso 1998], the altering of the loop-filter coefficient may result in audible clicks in the sound, hence a better approach is to alter just the loop-filter gain, keeping the loop-filter coefficient unaltered." When they fit the damped regime, "the optimization routine is required to vary only the loop gain g ... and the loop-filter coefficient a is kept unchanged." This is the closest published statement to our case. They name clicks, not a glide, but they reach the same remedy.
- **Laurson, Erkut, Välimäki and Kuuskankare (2001)**, *Methods for modeling realistic playing in acoustic guitar synthesis*, Computer Music Journal 25(3):38-49 [E]. On p. 39, the loop filter is y(n) = b(n)x(n) - a(n)y(n-1) with b = g(1+a), and its coefficients "are allowed to be time-varying ... since they must be changed, for example, during attenuation or re-plucking". The pitch is set by the delay line and FIR "(assuming that a is small and the loop filter does not contribute much to the delay)". That assumption is the crux: it holds for an open string and fails when a damper drives the coefficient up. On p. 46, before a re-pluck "the gain of the loop filter ... is lowered to zero in a very short time (typically around 10 msec)", gain only. On p. 47, pizzicato lowers "the gain and the cut-off frequency of the loop filter", but at the pluck, not mid-note.
- **Jaffe and Smith (1983)**, *Extensions of the Karplus-Strong plucked-string algorithm*, Computer Music Journal 7(2):56-69 [A]. A catalogue record lists the sections "Tuning in the Karplus-Strong Algorithm" and "Handling Rests and Note Endings". A tutorial summarising it says the decay-stretching weight S changes the loop's phase delay, so that brightness and decay control move the tuning, and that a note ending is simulated by bringing in a loss factor. I could not open the paper itself; what it says about the pitch at a note ending is unchecked.
- **Smith, CCRMA pages** ("Two-zero string damping filter", "Frequency-dependent damping", "Damping filter design") [A, search summary only]. A linear-phase loop filter has constant delay at every frequency, which restricts it to a symmetric FIR. A second-order symmetric FIR keeps the loop delay at exactly one sample over its useful range, so tuning stays fixed while brightness changes, whereas a one-zero filter's decay stretching shifts the pitch. Where the loop filter's phase does affect tuning, the tuning allpass can be adjusted to compensate.
- **Kim, Kim and Yeo (2013)**, *Digital waveguide synthesis of the geomungo with a time-varying loss filter*, JAES 61(1/2):50-61 [A]. A one-pole loss filter with a sinusoidally varying loop gain models the geomungo's wide vibrato and its fluctuating partial decays. It is cited for the same purpose in Tablas de Paula, Smith, Välimäki and Reiss (2026), *Four Decades of Digital Waveguides*, JAES 74(7/8), p. 470, ref. [116] [E]. Whether the authors analyse the filter's effect on pitch is unseen.
- **Lehtonen, Rauhala and Välimäki (2005)**, *Sparse multi-stage loss filter design for waveguide piano synthesis*, WASPAA, pp. 331-334, §2.1 [E]. Their first-order equaliser's phase is not linear, "but since the changes in phase delay response are not significant, about 0.05% of the delay line length L ... this does not cause any problems." This is a static design, but it shows the loss filter's phase delay is something the field checks.
- **Rauhala, Lehtonen and Välimäki (2007)**, *Toward next-generation digital keyboard instruments*, IEEE Signal Processing Magazine 24(2):12-20, Table 2 [E]. The tuning filter must account for the "extra phase delay at f0" of the dispersion filter. For the loss filter only its magnitude is specified, which again treats the loss filter's delay as negligible for a fixed filter.
- **Pakarinen (2008)**, *Modeling of nonlinear and time-varying phenomena in the guitar*, dissertation, chapter 5 summary, p. 68 [E]. "Energy-related problems were found to arise with time-varying DWG models": a varying delay changes the string's energy. Two remedies are given, a compensating gain and power-normalised wave digital filters as delay elements. This concerns varying delays, not loss filters, but it is the nearest general treatment of a time-varying waveguide.
- **Bank** (loss filter design; Bank and Välimäki 2003, robust loss filter design, cited in the 2026 review, ref. [210] [E]). No time-varying treatment was found.

**Nothing found** names a pitch glide or chirp caused by a moving loss filter, or a "tuning-independent" loop filter under that name. The chirp is a derived prediction (section 1.1). It is consistent with Laurson et al.'s stated assumption and Smith's linear-phase argument, but not measured by anyone in what I could read.

### 1.3 How published models handle the damper at note-off (question 1b)

| Approach | Source | Pitch-safe? |
|---|---|---|
| Move only the loop gain, keep the low-pass coefficient fixed | Erkut et al. 2000, §3.1 [E]; Laurson et al. 2001, p. 46 [E] | Yes, a frequency-independent gain has no phase, but it damps every partial equally |
| Calibrate a separate set of loop parameters and an excitation ("damping signal") for the damped regime, and switch to it at the damping instant | Erkut et al. 2000, §3.1 [E]; Laurson et al. 2001, p. 46: a database of damping signals for various touching points [E] | Depends on what is switched; the authors keep the coefficient fixed |
| A point damper inside the string: a wave digital resistor on a 3-port junction at the damper's place, its resistance varied in time | Pakarinen 2005, *Physical modeling of flageolet tones in string instruments*, EUSIPCO, §2 and §4 [E]; Pakarinen 2008, p. 67 ("correct simulation of time-varying damping") [E] | Yes in principle: a resistive junction has real, memoryless coefficients. It also gives the real damper's mode selectivity (by position) |
| Trigger a recorded key-release sample at note-off | Rauhala et al. 2007 (clavichord and harpsichord models, Figs 4 and 5 and text) [E] | Not applicable. A sample-based release is outside this project's rules anyway |
| Modal synthesis, where decay and frequency are separate parameters per mode | Bank, Zambon and Fontana 2010, *A modal-based real-time piano synthesizer*, IEEE TASLP 18(4) [A, abstract]; that damping leaves frequency alone there is [D] | Yes by construction |
| A symmetric FIR loop filter whose coefficients move | Smith, CCRMA [A] | Yes for every partial, since the delay is one sample at all frequencies |
| Damper as masses, springs and dashpots coupled to the string at contact points | Jiolat et al., *Toward a physical model of the clavichord* [A, search summary] | A reactive part would shift frequency slightly, which is physical |
| Clavinet: a real pitch drop at release, made by joining the non-speaking length's delay line to the loop | Gabrielli, Välimäki, Penttinen, Squartini and Bilbao 2013, EURASIP J. Adv. Signal Process. 2013:103, §2.3.1, p. 3 ("the pitch decrease after release is three semitones for the whole keyboard") and the model section [E] | A genuine glide, because the instrument's geometry changes. Pianos have no such mechanism |

**Commercial instruments:** nothing found on how Pianoteq, Roland or Kawai handle the damper at note-off. The De Poli, Campetella and Borin patent (US 5,744,743, 1998, cited in Lehtonen et al. 2009 [E]) concerns pedal resonance, not note-off. **Crossfading to a separately damped string** was not found in those words. Erkut et al.'s switch to a separately calibrated damped regime is the nearest [E].

### 1.4 What a real damper does (question 1c)

- **Lehtonen, Askenfelt and Välimäki (2009)**, *Analysis of the part-pedaling effect in the piano*, JASA Express Letters 126(2):EL49-EL54 (full text read, reprinted in Lehtonen 2010 as Publication II) [E]:
  - A Steinway model C (224 cm). Tones C1, A1, G2, G3, D4 and A4 at mezzo forte, with an accelerometer on the damper (§2).
  - One turn of the pedal-rod nut is 0.45 mm of damper height, and a 60-degree step is 0.08 ± 0.01 mm (EL51).
  - The decay has three stages: initial free vibration, damper-string interaction, and final free vibration (§3).
  - The damper "suppresses mainly the vertical polarization". The initial level of the final free vibration rises 5 to 10 dB for G2 and G3 between no pedal and full pedal, and "the typical part-pedaling effect occurs within a very limited range of damper height" (EL52).
  - In the bass, the damper's amplitude limitation feeds missing modes. For C1, partial 8 (struck near L/8, at 192 mm of 1573 mm) gains energy (§4).
  - For D4 and A4, "most of the partials above the partial 4 have an antinode at the damper position" and "the fundamental remains prominent after the damper-string interaction". For mid and high tones "the level of the tones decreased notably during the damper-string interaction" (EL53-54).
  - **No frequency or pitch change is reported anywhere in the letter.**
- **Stulov, Välimäki and Lehtonen (2012)**, *Modeling of the part-pedaling effect in the piano* [A, catalogue abstract]: a theoretical model of the same effect; in the bass, amplitude limitation moves energy from lower to higher partials. No frequency shift is mentioned in the abstract; the full text was not reachable.
- **Askenfelt and Jansson (1993)**, *From touch to string vibrations III: String motion and spectra*, JASA 93(4):2181-2196 [A]. It closes with "a brief account of the interaction between damper and string". As summarised by Lehtonen (2010), p. 23, the efficiency of dampers is lower in the low range than in the high [E].
- **Chabassier**: nothing found on dampers (not searched in full text; the site was not reachable).
- **Physics** [E, D]. Erkut (2002), dissertation §2 (Eq. 2.10): at a support, "the real part of the admittance function adds to the damping, whereas the imaginary part changes the effective length of the string" [E]. A felt damper that is mainly resistive therefore damps without retuning. For damping alone, a mode's frequency falls by the factor √(1-ζ²) [M, the standard damped-oscillator result]. For C7 dying in 50 ms (T60) that is 0.1 cent, and for A4 dying in 0.1 s it is 0.5 cent [D, `glide.py`]. **No measured frequency shift from a piano damper was found.**

**Undamped treble** [A]. Search summaries of Living Pianos, the Timbre and Orchestration resource and DPA Microphones agree that grand pianos have no dampers on roughly the top octave and a half, about 18 to 22 notes. The last damped note is about D#6 to G6, varying by maker: Steinway and Baldwin typically D#6, Yamaha up to G, and concert grands up to G6. On a real piano, then, the highest keys ring on after release, and the sustain pedal does not change them directly.

### 1.5 What this suggests for the model

Each suggestion follows from the sources above; none is tested.

1. **Do not damp above the last damped note.** Make it a per-note table with D#6 to G6 as the boundary [A]. This removes the squeak from exactly the keys where it is worst, for a reason that has nothing to do with filters.
2. **Below that, keep the loop's phase still while the damper moves.** Either move only the gain (Erkut et al. 2000 [E]), or replace the moving one-pole with a symmetric three-tap FIR whose coefficients move, which holds the delay at one sample at every frequency (Smith [A]). The second keeps the real damper's darker timbre (Lehtonen et al. 2009: high partials die first in D4 and A4 [E]). Re-tuning the delay line to compensate is a weaker third choice: it leaves the upper partials moving in the top two octaves (section 1.1).
3. **A null test for the hypothesis, before any fix.**
   - Render a high key's release three ways: as it is now, with the low pass frozen, and with the gain frozen.
   - Track the fundamental's instantaneous frequency through the landing. The prediction: tens of cents of dip with the current damper, and under 1 cent with the low pass frozen.
   - To prove the check can fail, run it once on a deliberately moved delay line of a known size, and see it read that size.
   - Also watch for clicks from the coefficient change itself, which Erkut et al. warn of [E]. These are a second candidate for the squeak and the same fix removes them.

---

## 2. How wide should hammer voicing reach?

### 2.1 Measured or reported numbers found

- **Askenfelt and Jansson (1993)**, as summarised in Lehtonen (2010), p. 23 [E]: "the hammer mass and compliance have an effect on the spectra, while the effect of voicing is smaller". No dB figure is given in the summary.
- **Stulov (2005)**, *Experimental and computational studies of piano hammers*, Acta Acustica united with Acustica 91:1086-1097 (citation [E] from Rauhala 2007, ref. [31]). Its content is [A], from a search summary of the author's PDF:
  - Voicing (needling) lowers hammer stiffness and lengthens the felt's relaxation time, and the change is permanent.
  - "The largest difference in mode energy level was found for the 11th partial, reaching 3 dB."
  - The context (one hammer before and after voicing, which note, which velocity) is unverified. It is the only voicing dB figure found.
- **Hall**, *The hammer and the string*, in Askenfelt (ed.), *Five Lectures on the Acoustics of the Piano* (1990), KTH web edition, page "compare" [A]:
  - String spectra are shown for hammers pricked to "too hard", "normal" and "too soft".
  - The two extremes, unacceptable to the technician, "produce easily measurable differences in strengths of the high harmonics". The figure's values were not readable.
  - "Treatment of hammers by a skilled piano technician will control their effective stiffness within about 5 or 10%, or even less."
  - A triangular initial shape falls 6 dB per octave and a hammer-contact model 12 dB per octave. Measured spectra are much steeper, especially at pianissimo.
- **Hall and Askenfelt (1988)**, *Piano string excitation V: Spectra for real hammers and strings*, JASA 83:1627-1638 (citation [E], Rauhala ref. [36]). As quoted by Russell and Rossing [A]: p from 2.2 to 3.5 for hammers taken from pianos, and 1.5 to 2.8 for unused hammers.
- **Russell and Rossing (1998)**, *Testing the nonlinearity of piano hammers using residual shock spectra*, Acustica 84(5):967-975 [A]. They compare voiced, unvoiced and used hammers. On Russell's web page, "most of the hard hammers have lower exponent values than the voiced hammers", and performers' preferred range is 2 < p < 3.
- **Conklin (1996)**, *Design and tone in the mechanoacoustic piano, Part I: Piano hammers and tonal effects*, JASA 99(6):3286-3296 (citation [E], Rauhala ref. [30]). In the KTH lecture, "the optimum hardness for a hammer varies widely with its keyboard position" [A]. No numbers were seen.
- **US patents 5,423,241 and 5,537,862**, *Quantitative method for evaluation of the state of piano hammer felt tonal regulation* [A]: voicing can raise the cut-off frequency "by 250 hertz or more" in bass hammers.
- **Rauhala and Välimäki (2006)**, *Parametric excitation model for waveguide piano synthesis*, ICASSP, pp. 157-160, §2.2 and Fig. 2 [E]. For C2 (University of Iowa samples), pp and mf are attenuated against ff most strongly in critical bands 10 to 16, about 1 to 3 kHz. The figure's dB values cannot be read from the text. This is velocity, not voicing.
- **Chaigne and Askenfelt (1994)**, *Numerical simulations of piano strings II*, JASA 95(3):1631-1640 [M]. The hammer parameters, as I remember them and uncertain: C2 about 4.9 g, K ≈ 4.0e8, p ≈ 2.3; C4 about 2.97 g, K ≈ 4.5e9, p ≈ 2.5; C7 about 2.2 g, K ≈ 1e12, p ≈ 3.0. How their changes move the spectrum was not seen.
- **Askenfelt and Jansson (Five Lectures)** [M]: hammer-string contact at C4 shortens from roughly 4 ms at piano to roughly 2 ms at forte, and hammer speeds run from about 1 to 5 m/s between pp and ff. Unchecked.

**Nothing found** gives the spectral centroid or the share of energy above 2 kHz for mellow against bright pianos, or for one piano before and after a full voicing.

### 2.2 How hardness and velocity trade (derived)

For a felt with F = K x^p hitting at speed v, energy balance gives the peak compression, and the contact time scales as τ ∝ (M/K)^{1/(p+1)} · v^{(1-p)/(p+1)} [D]. Two consequences follow.

- **Hardness and velocity are interchangeable in contact time.** Multiplying K by r shortens contact as much as multiplying the velocity by r^{1/(p-1)}. At p = 2.5, doubling K is like playing about 1.6 times faster [D].
- **The exponent sets how fast brightness climbs with velocity.** At p = 2.5, a five-fold rise in velocity halves the contact time, which shifts the spectral corner up about an octave [D]. That agrees with the remembered 4 ms to 2 ms [M]. With a slope above the corner of 12 dB per octave [A, Hall] or steeper, the high band gains 12 dB or more relative to the low band from velocity alone [D].

### 2.3 A toy model of the high band (derived, direction only)

The script `/tmp/claude-0/s/276333315972/scratchpad/hammer.py` strikes C4 at 1/8 of the string length, using Hall's reflection-free string (impedance Z = 2.26 kg/s for a typical C4 wire [M]), a hammer of M = 2.97 g and p = 2.5 [M], and sums the partials [D]. It shows the share of energy above 2 kHz, relative to the nominal K:

| Hammer speed | K × 0.5 to × 2 | K × 0.25 to × 4 | Nominal K, 1 to 5 m/s |
|---|---|---|---|
| 1 m/s (pp) | 11.2 dB | 22.8 dB | 11.6 dB |
| 2.5 m/s (mf) | 6.1 dB | 12.6 dB | |
| 5 m/s (ff) | 3.7 dB | 7.7 dB | |

The model ignores reflections from the agraffe, which Hall shows matter, so only the ratios mean anything. In this model the same felt change moves the high band about three times as much at pp as at ff [D]. A needled hammer has a lower K and, on the evidence above, a higher p [A]. Its stiffness therefore catches up as the blow gets harder, which narrows the gap at ff further [D].

### 2.4 A defensible span, and how it should vary with velocity

- **No measured anchor was found** for "dB of energy above 2 kHz" across voicings. What the measured fragments support is narrower than a lay listener might expect. One voicing session moved one mode by at most 3 dB (Stulov [A]). Technicians work within 5 to 10 per cent of stiffness (Hall [A]). Askenfelt and Jansson found voicing a smaller effect than hammer mass or compliance [E, via Lehtonen].
- **The current 7 dB, if it is measured at mf, is roughly what the toy gives for K from half to double.** That is "too soft" to "too hard" territory, not fine regulation. So a 7 dB span at mf is not obviously too narrow as physics.
- **Why it may still sound like too little** [D]:
  - If the span is applied flat across velocity, at pp it is perhaps half what a real felt change would give.
  - The difference between a mellow and a bright piano is not hammers alone. The soundboard and the string scale also change it (Conklin's Part II and III exist, but were not seen).
  - Velocity alone moves the high band by 12 dB or more (section 2.2), so a 7 dB voicing step is heard as less than one dynamic level.
- **Proposal [D].** Make the control a felt change (K, with p moved the opposite way), not a fixed tilt, and let velocity decide the dB. If it must stay a tilt, scale its span with velocity:
  - about ±6 to 11 dB of high-band share at pp,
  - about ±3 to 6 dB at mf,
  - about ±2 to 4 dB at ff.

  This is the toy's K × 0.5 to × 2 at each end and K × 0.25 to × 4 at the outside. The total span is then about 1.7 to 3 times today's 7 dB at pp, roughly today's at mf, and narrower at ff. These are model numbers to be judged by ear, not measurements.
- **Should it be the same at every velocity? No.** The literature implies it should not. Contact time depends on K and v together through p (section 2.2). Voiced hammers have higher p than hard ones (Russell [A]; Hall and Askenfelt's ranges [A]). Both point to voicing mattering most at soft and moderate blows and converging at ff.

---

## References read in full this session [E]

- Lehtonen, H.-M. (2010). *Analysis, perception, and synthesis of the piano sound*. Doctoral dissertation, Aalto University. Pp. 23, 40-42, 57-58, with reprints I-VI.
- Lehtonen, Askenfelt and Välimäki (2009). JASA Express Letters 126(2):EL49-EL54.
- Lehtonen, Rauhala and Välimäki (2005). WASPAA, pp. 331-334.
- Rauhala, J. (2007). *Physics-based parametric synthesis of inharmonic piano tones*. Doctoral dissertation, TKK. With: Rauhala and Välimäki (2006), ICASSP, pp. 157-160; Rauhala, Lehtonen and Välimäki (2007), IEEE Signal Processing Magazine 24(2):12-20.
- Pakarinen, J. (2008). *Modeling of nonlinear and time-varying phenomena in the guitar*. Doctoral dissertation, TKK, pp. 66-69. With: Pakarinen (2005), EUSIPCO, flageolet tones.
- Erkut, C. (2002). *Aspects in analysis and model-based sound synthesis of plucked string instruments*. Doctoral dissertation, HUT, §2. With: Erkut, Välimäki, Karjalainen and Laurson (2000), AES preprint 5114, §3.1; Laurson, Erkut, Välimäki and Kuuskankare (2001), Computer Music Journal 25(3):38-49.
- Järveläinen, H. (2003). *Perception of attributes in real and synthetic string instrument sounds*. Doctoral dissertation, HUT, §4.4.3 and the summaries of [P2] and [P3].
- Gabrielli, Välimäki, Penttinen, Squartini and Bilbao (2013). EURASIP Journal on Advances in Signal Processing 2013:103.
- Tablas de Paula, Smith, Välimäki and Reiss (2026). *Four Decades of Digital Waveguides*. JAES 74(7/8).

---

## Round 17's findings against this brief (9 Dec)

- **§1.1, the glide, measured** on round 16's best (`squeak17.py`): through the damped decay, no pedal, the fundamental fell 30 cents at G5, 38 at C6
  (this brief's 35 for a pole of 0.05 to 0.5) and 52 at E6, and held within a few cents with the low pass frozen. That is [D] confirmed by measurement on the model.
- **§1.5's suggestion 2 is round 17's fix**: a symmetric FIR, here five taps, its delay two samples at every setting.
- **§1.4, the undamped treble**: the model damps to E6, inside the [A] range D#6 to G6. Haigh, Dunkerley and Rogers (2021, ch. 5) put a Steinway D's undamped notes at G#6 up,
  as quoted in round 4's research; the PDF could not be reached this round to re-check it.
- **§2.3, the toy hammer**: on the model, C4's share over 2 kHz moves 31 dB at pp, 24 at mf and 15 at ff from a quarter to four times K. That is the toy's direction, with about the toy's ratio.
