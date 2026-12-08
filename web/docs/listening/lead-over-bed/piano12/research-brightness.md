# Fitting a physical piano model: velocity brightening (Part A) and key-to-key bridge-drive smoothness (Part B)

**Bottom line:** Both problems most likely come from your model, not from missing physics. In Part A, the shape of your hammer force pulse is velocity-invariant and has too shallow a high-frequency tail. In Part B, your 256-mode board treats the high-frequency bridge drive as deterministic, when it should be statistical. For Part A, fix the shape of the hammer–string force pulse: use a Stulov hysteretic felt, model the finite contact width, and make the coupling smooth. Do not add touch-dependent string damping or a velocity-dependent strike position. For Part B, keep the modal board up to about 1.1–1.5 kHz. Above that, drive the board with a smoothed, mean-value (Skudrzyk) mobility using about 2% loss factor.

## TL;DR

- **Part A:** For a power-law felt, the force pulse is self-similar in velocity. Its high-frequency share therefore grows by roughly n × 10·log10(contact-time ratio), where |F|² ∝ f^−n is the tail slope. Your +8 dB matches a −12 dB/oct tail (n≈4). A +19 dB rise needs a tail of about −28 dB/oct. Hall & Askenfelt's measured string spectra are "much steeper" than −12 dB/oct, "especially for pianissimo". Smoothing the force pulse is the main lever. String nonlinearity and phantom partials add a few dB, mostly in the bass.
- **Part A diagnostic:** Everything after the hammer that is linear and time-invariant (string, loss filters, strike-position comb, soundboard) cannot change the pp/ff ratio partial by partial. Your 11 dB → 7 dB drop between hammer and bridge must therefore come from band weighting or from an additive component that does not scale with velocity. Check each partial: ΔL_k(ff−pp) should be the same at the hammer and at the bridge.
- **Part B:** Measured boards have a loss factor of "≈2% ± 1% over several kHz". Modal overlap is about 100% near 1 kHz, and modes localise between the ribs above about 1.1 kHz. Makers do not tune individual modes, and measured brightness between adjacent keys (spectral centroid) differs by a mean of 12% and at most 30%. Swings of 25–30 dB between neighbours are artefacts. Target ≤3 dB typical and ≤6–8 dB worst case between adjacent keys above 2 kHz, except at structural breaks.

## Key Findings

| # | Finding | Status |
|---|---|---|
| 1 | Hammer–string contact time: "about 4 ms in the bass to less than 1 ms in the highest treble". At C4 it varies "about +/- 20 % compared to mezzo forte" over p–ff (Askenfelt & Jansson, Five Lectures, 1990). | Measured |
| 2 | pp string spectra are steeper than ff, and both are steeper than −12 dB/oct: "the pianissimo spectrum is much steeper than the fortissimo" (Hall, Five Lectures, 1990, reporting Hall & Askenfelt, JASA 83, 1627, 1988, on a 2 m Grotrian-Steinweg). | Measured (figure only, no tabulated dB) |
| 3 | pp hammer peak force was "less than 1/10 as much as for the hard blow (ff)" against a rigid wall (Hall 1990). | Measured |
| 4 | Total pp–ff level span: "The dynamic span ranges from pp to ff, corresponding to 33 dB" (Askenfelt & Jansson 1990). | Measured |
| 5 | Power-law exponents: Hall & Askenfelt report p between 1.5 and 3.5 (static power law). Stulov's hysteretic fits give p ≈ 3.7–5.0 across the keyboard, with stiffness rising about 170× from bass to treble. | Measured + model fit |
| 6 | Upright soundboard: loss factor "≈ 2% ± 1% over several kHz, without strong systematic variation". Modal overlap ranges "from 30% at 150 Hz to 100% at 1 kHz, decreasing down to 60% at 3 kHz" (Ege, Boutillon & Rébillat, JSV 332(5), 2013). | Measured |
| 7 | Above about 1.1 kHz, "the ribs confine wave propagation", and modes are "localised in restricted areas of the soundboard" (Boutillon & Ege, JSV 332(18), 2013). Slight irregularity in rib spacing causes "strong localization" (Chaigne, Cotté & Viggiano, JASA 133, 2013). | Measured + FEM |
| 8 | Mean bridge impedance of an upright is "about 10^3 kg s^-1" (Wogram 1980; Giordano 1998, as summarised by Ege & Boutillon). | Measured |
| 9 | Spectral centroid on a used piano (C3–C6, accelerometer, onset): "differed between adjacent notes by a maximum of 30%, with a mean of 12%" (Keane, NZ Acoustics 17(4), 2004). | Measured (single piano, limited method) |

---

## PART A: Spectral brightening with dynamics

### A1. Measured data by register

Primary measurements that give tabulated dB values per band and dynamic level are scarce. The core JASA papers (Askenfelt & Jansson III, JASA 93, 2181–2196, 1993, doi:10.1121/1.406680; Hall & Askenfelt V, JASA 83, 1627–1638, 1988; Chaigne & Askenfelt II, JASA 95, 1631–1640, 1994, doi:10.1121/1.408549) show the p/mf/f spectra only as figures. The numbers below come from the authors' own freely available text versions (Askenfelt, ed., *Five Lectures on the Acoustics of the Piano*, Royal Swedish Academy of Music, 1990, hosted by KTH) and from other primary papers.

**Table A1: Measured excitation quantities by register (real grands)**

| Quantity | Bass (≈C2) | Middle (C4) | Treble (≈C7) | Source / quote |
|---|---|---|---|---|
| Contact duration, mf | ≈4 ms | ≈2 ms (forte, staccato: "occupies only about 2 ms") | <1 ms | Askenfelt & Jansson 1990, "Measuring the timing" and "String contact duration" pages |
| Contact duration vs fundamental period | ≈10% of T0 | — | longer than T0/2 | "in the bass the contact duration is only about 10 % of the fundamental period" |
| Contact-time change over p–ff | figure only | ±20% around mf | figure only | "about +/- 20 % compared to mezzo forte" |
| Upper limit of string spectrum, mf | ≈4 kHz | ≈7 kHz | ≈10 kHz | "The bass is very rich in partials, but … they do not extend beyond 4 kHz" (string velocity, not radiated sound) |
| Same C4 string, swapped hammers | C2 hammer: cut-off ≈4 kHz | normal ≈7 kHz | C7 hammer: >10 kHz | "By means of a treble hammer (C7) the spectrum can be extended beyond 10 kHz" |
| Hammer velocities | — | pp 0.618 m/s, mf 1.299 m/s (Bensa et al. 2005 test rig) | — | Bensa, Gipouloux & Kronland-Martinet, JASA 118, 495–504 (2005), doi:10.1121/1.1929230 |
| Hammer velocity range | ff up to ≈5 m/s ("not very far from the highest velocity observed") | 1.06–2.98 m/s over eight levels (Birkett, "Experimental investigation of the piano hammer-string interaction," JASA 133(4), 2467–2478, 2013, doi:10.1121/1.4792357: "eight dynamic levels from 1.06 to 2.98 m/s impact velocity") | — | Askenfelt & Jansson 1990; Birkett 2013 |

**Qualitative but primary spectral evidence:**
- Hall (1990), on Hall & Askenfelt's measured C4 string spectra: "If we compare a 12 dB/oct curve, we can see that the measured spectra are much steeper, especially for pianissimo playing." He continues that ff "is not merely louder, it has a brighter tone quality as well."
- Hall also found that harsh, worn hammers had *smaller* exponents. He interprets this as "we did not get as much darker tone as we expected when trying to play softly". This is direct evidence that soft-note darkness depends on felt nonlinearity.
- In radiated sound, the study "High resolution radiation pattern measurements of a grand piano – The effect of attack velocity" used a 32-channel microphone line array around a Yamaha Disklavier playing C4 at pp/mf/ff. It reports ff−pp differences in "the level of energy between the ff and pp dynamics, up to 16dB, in some locations". The metric is per-harmonic and location-dependent, not band energy.

**Your BiVib number:** BiVib (Papetti, Avanzini & Fontana, DAFx-18, 2018; Applied Sciences 9:914, 2019) records a Yamaha Disklavier DC3 M4 grand at ten MIDI velocities, binaurally, at 24-bit/96 kHz. Your +19 dB (MIDI 45 → 100) for the share of energy above 2 kHz at C4 is plausible but not independently confirmed in the literature I found. Two cautions:
1. Binaural radiated sound includes action noise. Askenfelt & Jansson measured a touch-dependent "touch precursor" and key-bottom impact components, typically "25 dB below" the string precursor but touch-dependent. These scale with velocity and inflate the high-frequency share at ff in the first tens of milliseconds.
2. MIDI velocity on a Disklavier does not map to a published hammer velocity, so calibrate. A plausible 45→100 range is a 2.5–4× ratio in hammer velocity (my estimate, consistent with the 0.6–5 m/s range above).

**What remains unmeasured in the open literature:** per-register tables of spectral centroid in Hz, or of energy above 1/2/4 kHz, at pp/mf/ff for a modern grand. The most promising candidates are the Askenfelt & Jansson III (1993) figures and "Analysis of the similarity of a virtualized historical square piano to its original and a modern grand piano" (Applied Acoustics, 2023). That study plots centroid and spectral slope against key at pp/p/mf/f and reports that "The Steinway B tends to have a lower spectral centroid". I could not retrieve the values. Treat your own BiVib analysis as the validation target, after removing the action-noise transient.

### A2. Mechanisms and their likely contributions

**The core scaling argument (my analysis, based on the measured facts above).** Take a pure power-law felt F = K·u^p hitting a much stiffer reaction. The force pulse is self-similar: F(t) = A·f(t/τ), with τ ∝ v^−(p−1)/(p+1) and A ∝ v^2p/(p+1). The *share* of energy above a fixed frequency fc then depends only on fc·τ. If the pulse's energy spectrum tail falls as f^−n, the change in share is ΔS ≈ n·10·log10(τ_soft/τ_loud).

| p | τ ratio for 3× hammer velocity | ΔS for n=4 (−12 dB/oct tail) | ΔS for n=9 (−27 dB/oct tail) |
|---|---|---|---|
| 2.5 | 1.60 | ≈8 dB | ≈18 dB |
| 3.5 | 1.84 | ≈11 dB | ≈24 dB |
| 4.5 | 2.01 | ≈12 dB | ≈27 dB |

The measured ±20% contact-time change at C4 (ratio ≈1.5 between p and ff) fits p≈2.5 at about a 3× velocity ratio. At that τ ratio, an +8 dB rise means a tail near −12 dB/oct. That is a pulse with slope discontinuities, such as a half-sine shape or a kink at onset or release. The real +19 dB needs a tail near −28 dB/oct, which matches Hall's "much steeper" measured spectra. **Conclusion: the dominant missing contribution is pulse *shape* (tail steepness and how it changes with level), not contact *duration*.**

**Table A2: Mechanisms and estimated contributions to the pp→ff high-frequency share at C4**

| Mechanism | Physics / evidence | Estimated contribution | Status |
|---|---|---|---|
| Felt exponent p | Sets the τ–v scaling. Hall & Askenfelt p = 1.5–3.5. Stulov 3-parameter fits p = 3.7 + 0.015·n (n = key number). Hall: "a greater degree of nonlinearity toward the treble." | Through τ alone: 8–12 dB *if* the tail is steep. Small if the tail is −12 dB/oct. | Measured (p); contribution = my estimate |
| Does p vary with force? | Hall's log-log contact-time-vs-force plots are roughly straight for each hammer, so one p per hammer works over the playing range. Stulov finds p and ε "linear functions of the key (hammer) number". Giordano & Winans (JASA 2000) asked directly "Does a power law make sense?" | Treat p as constant per key. Put force dependence into hysteresis instead. | Measured / interpretive |
| Hysteresis and relaxation (Stulov) | F = F0[u^p − (ε/τ0)∫u^p(ξ)e^{(ξ−t)/τ0}dξ]. Static stiffness Q0 = F0(1−ε). Instantaneous stiffness is F0, so effective stiffness rises with compression rate by up to 1/(1−ε) (2× at ε=0.5). Smooths and skews the pulse and steepens the tail. Giordano: "in order to obtain a realistic piano tone, the modeling should be based on hammer parameters observed in type II measurements, with the hysteresis included". | Probably 3–8 dB extra (rate-stiffening plus smoother release) | Model; contribution = my estimate |
| Contact duration shortening | Measured ±20% at C4. Effect is ∝ n (tail steepness). | Included in the rows above; not independent | Measured |
| Strike position / comb | Linear and velocity-independent. It cannot change pp/ff ratios per partial. It *can* change a band-share metric: at C4 with strike ≈1/8, partial 8 (≈2.09 kHz) is notched right at your 2 kHz edge. | ≈0 per partial; possibly ±1–3 dB metric artefact | Physics |
| Hammer contact width | Hall lists "Hammer width" among complications. The felt patch widens under compression and acts as a spatial low-pass. It smooths reflected-pulse ripples. Chaigne & Askenfelt spread the force over a short string segment. | Steepens the tail at all levels. Main fix for "cornered" pulses in waveguides. | Model |
| Longitudinal / phantom partials | Generated by tension modulation, so amplitude scales with the *product* of transverse amplitudes. They gain about 2 dB for every 1 dB of transverse gain. "Longitudinal vibration of piano strings greatly contributes to the distinctive character of low piano notes" (Bank & Sujbert, JASA 117, 2268, 2005, doi:10.1121/1.1868212). Conklin: phantoms are "longitudinal string forces … that appear at the soundboard bridge". | Bass: several dB in 1–4 kHz at ff. C4: probably 1–3 dB. Treble: small. | Model; size = my estimate |
| String geometric nonlinearity | Produces precursors and phantom partials. Chabassier, Chaigne & Joly (JASA 134, 648–665, 2013) model it to "discriminate piano and fortissimo sounds". | Same budget as the row above, not additive with it | Model |

**Budget for C4, MIDI 45→100 (my estimate):** contact-time scaling with a steep tail (≈10–12 dB), plus hysteretic rate-stiffening (≈3–6 dB), plus phantom/nonlinear string (≈1–3 dB) gives roughly 15–20 dB. That spans your measured 19 dB without exotic mechanisms. Action-noise transients in the recording may add a few dB in early windows.

### A3. Why your model puts too much high-partial energy into soft notes

**First, a hard constraint.** String propagation, loss filters, dispersion filters, the strike-position comb and the soundboard are all linear and time-invariant. None of them can change ΔL_k = L_k(ff) − L_k(pp) for any partial k. Your force share grows 11 dB but your bridge share grows only 7 dB. Only two things can cause that:
1. **Band weighting:** inside the band above 2 kHz, the string/bridge transfer tilts energy toward 2–3 kHz, where the per-frequency growth is smaller. This is legitimate but means your metric is weighting-sensitive.
2. **An additive component that does not scale.** Candidates:
   - fixed-level phantom/longitudinal synthesis (should scale ∝ amplitude²)
   - a fixed-level hammer "knock" or soundboard impulse layer
   - a noise floor, dither or denormal-protection noise
   - energy from DC/offset handling
   - a release/re-contact artefact whose level does not scale

**Second, probable numerical causes of a velocity-invariant tail:**
- **Waveguide hammer coupling with a point contact.** In a digital waveguide, the hammer sees impedance 2Z (Z = √(Tμ)). Reflections from the agraffe return during contact. Hall's own oscilloscope traces show "individual reflected waves travelling between the hammer and the agraffe". If dispersion and loss are lumped at the termination, the returning pulses arrive *undispersed and sharp*, or with allpass pre-ringing. That puts kinks into F(t) with a −12 dB/oct tail whose *shape* does not depend on velocity. Real strings smear these pulses through distributed dispersion and the finite hammer width.
- **One-sample-delay or explicit coupling.** A non-iterative scheme makes the force jump or kink at a sample boundary. Run the hammer loop 4× oversampled with an implicit or Newton solve, and check that the tail of the |F(f)| force spectrum is still velocity-dependent at 4× rate.
- **Hybrid FD/waveguide solutions exist.** Bensa, Bilbao, Kronland-Martinet, Smith & Voinier (Acta Acustica 91(2), 289–298, 2005) couple a finite-difference string section around the hammer to waveguides. A short FD segment of about 5–10 cm around the strike point gives distributed dispersion where it matters for the contact.

**Third, what published models do and don't do:**
- **Touch-dependent string damping:** no physical basis. String losses are amplitude-independent in all the cited models (Chaigne & Askenfelt; Chabassier et al.; Bank et al.). Don't add it.
- **Velocity-dependent strike position:** no. Strike position is fixed by the action.
- **Velocity-dependent contact time:** this should *emerge* from the felt law, not be imposed.
- **Velocity-dependent hammer parameters:** Bensa et al. (2005) fitted hammer–string parameters to measured string signals at pp, intermediate and mf using a three-band "tristimulus" criterion. Their result was "better sound quality", and "Both the sound's attack and its brightness were better preserved" with "parameter values very close to the initial ones". Small parameter re-fits are legitimate. Large velocity-indexed fudge factors signal a structural error.
- **Nonlinear string:** needed for the bass (phantom partials, precursor) and for ff realism. It is not the main lever at C4.

### A4. Recommended parameters and validation targets by register

**Table A3: Hammer parameters (Stulov fits, key number n: A0=1, C4=40, C8=88)**

| Register (key) | Q0 = 183·e^(0.045n) [N/mm^p] | p = 3.7 + 0.015n | Hysteretic time α, fit 1 (JOS PASP): 248 + 1.83n − 0.055n² [µs] | α, fit 2 (Stulov 2008 via Kartofelev): 4th-order polynomial [µs] | Hammer mass m = 11.074 − 0.074n + 1e-4·n² [g] |
|---|---|---|---|---|---|
| Bass C2 (n=16) | ≈376 | 3.94 | ≈263 | ≈281 | ≈9.9 |
| Middle C4 (n=40) | ≈1107 | 4.30 | ≈233 | ≈338 | ≈8.3 |
| Upper C6 (n=64) | ≈3259 | 4.66 | ≈140 | ≈436 | ≈6.7 |
| Treble C7 (n=76) | ≈5594 | 4.84 | ≈69 | ≈527 | ≈6.0 |

Notes on Table A3:
- These are model fits to measured force–compression data on unvoiced Abel hammers (Stulov, Acta Acustica 91, 1086–1097, 2005; Applied Acoustics 69, 977–984, 2008). Units are mm, so Q0 is in N/mm^p.
- Stulov reports the stiffness "increases exponentially by a factor 170 from bass to treble".
- **Conflict:** the two published α fits diverge in the treble (69 vs 527 µs). Fit 2 is printed in "[ms]", but its own worked example (n=70 → 0.395 ms) shows the values are µs. Fit α against your own contact-time and spectral targets rather than trusting either one.
- Stulov's four-parameter example hammer gives F0 = 400 N/mm^p, p = 2.4, ε = 0.51, τ0 = 400 µs. It shows how much a fitted p depends on which model it is fitted under: 4-parameter hysteretic, 3-parameter, and static power law (Hall & Askenfelt 1.5–3.5) give different p values. **Do not mix p from one model family with K/Q0 from another.**
- Humidity matters: Stulov found "the influence of air humidity on the hammer parameters is substantial", mostly on F0.

**Table A4: Validation targets by register**

| Target | Bass (C2) | Middle (C4) | Treble (C6–C7) | Basis |
|---|---|---|---|---|
| Contact time at mf | ≈4 ms | ≈2 ms | <1 ms | Measured (Askenfelt & Jansson 1990) |
| Contact time ratio pp/ff | figure only (use ≈1.5) | ≈1.5 (±20% around mf) | figure only | Measured (C4); others are my assumption |
| Upper limit of string spectrum at mf | ≈4 kHz | ≈7 kHz | ≈10 kHz | Measured (string velocity) |
| pp→ff total level span | ≈33 dB | ≈33 dB | ≈33 dB | Measured (overall) |
| Force-pulse tail at ff / pp | steeper than −12 dB/oct; pp steeper | same | same | Measured, qualitative (Hall) |
| Share above 2 kHz, MIDI 45→100 | your BiVib analysis | +19 dB (yours) | your BiVib analysis | Your measurement; confirm per register |
| Per-partial check | ΔL_k identical at hammer and bridge | same | same | Linear-system identity |

Procedure:
1. Fit F0, p, ε, τ0 per register to contact times and the mf spectral limit.
2. Check that the force-tail slope at pp is steeper than at ff.
3. Only then add phantom partials (scaling ∝ amplitude²) in the bass and tenor.

---

## PART B: Key-to-key smoothness of the bridge drive

### B1. Measured bridge mobility and impedance

**Table B1: Measured soundboard dynamic properties**

| Quantity | Value | Instrument | Source / quote | Status |
|---|---|---|---|---|
| Loss factor | ≈2% ± 1%, flat | Upright in playing condition | "The loss factor is ≈ 2% ± 1% over several kHz, without strong systematic variation" (Boutillon & Ege 2013, summarising Ege et al. 2013) | Measured to ~3 kHz |
| Modal overlap | 30% at 150 Hz → 100% at 1 kHz → 60% at 3 kHz | Upright | Ege, Boutillon & Rébillat, JSV 332(5), 1288–1305 (2013), doi:10.1016/j.jsv.2012.10.012 | Measured |
| Modal density, whole board | → ≈0.06 modes/Hz below 1.1 kHz | Upright | "The modal density slowly increases and tends towards a constant value of about 0.06 modes Hz−1" | Measured |
| Apparent local modal density | 0.05 → 0.01 modes/Hz across 300–2500 Hz | Upright | "The modal density of the spruce board varies between 0.05 and 0.01 modes/Hz" (Ege & Boutillon, ISMA/ICA 2010) | Measured |
| Regime change | f_lim ≈ 1.1 kHz (half-wavelength = rib spacing, 10–18 cm) | Upright | "For frequencies above ≈ 1.1 kHz, the ribs confine wave propagation" | Measured + model |
| Bridge impedance | ≈10³ kg/s mean | Uprights (Wogram, Giordano) | "measured a mean impedance for typical upright piano of about 10^3 kg s^-1" | Measured |
| Impedance falloff | Between ribs ≈700 Hz; treble bridge near a rib ≈2.5 kHz | Giordano's upright | Ege & Boutillon's review of Giordano (JASA 103, 2128–2133, 1998) | Measured |
| Grand: bridge mobility, frame vs free | Similar above 200 Hz. FEM matches measurement "up to 4 kHz". | Grand at manufacturing stages | "the effect of the soundboard local dynamic stiffness is predominant over boundary conditions" | Measured |
| Board modes, 0–10 kHz | ≈200 at the bridge (≈0.02 modes/Hz) | Model | Boutillon & Ege 2013, arXiv:1305.3057 | Model |

Measured bridge mobilities from key to key along a whole bridge are not published at 1–10 kHz. Ege & Boutillon state that "Only four measurements of the admittance (or impedance) at the bridge of a piano soundboard have been published" (Nakamura 1983, Wogram 1980, Conklin 1996, Giordano 1998), all on uprights with muted strings. Those curves show a smooth envelope with ±5–10 dB resonance ripple at individual points. They do not provide statistics on differences between adjacent keys. **No direct measurement of mobility differences between adjacent keys at 1–10 kHz exists in the sources I found.**

### B2. Measured key-to-key variation in brightness

- **Keane (NZ Acoustics 17(4), 2004).** Accelerometer recordings of a heavily used Kessels piano, C3–C6, onset FFT. "The centroid differed between adjacent notes by a maximum of 30%, with a mean of 12%." The author notes "The differences were not as large or regular as had been previously found, calling into question the method". Treat this as an upper bound from one piano.
- **Converting to band energy (my estimate).** A 12% centroid shift is about 0.16 octave. With a typical slope above 2 kHz of about −15 to −25 dB/oct, that corresponds to about 2.5–4 dB of energy above 2 kHz. The 30% maximum (≈0.38 oct) corresponds to about 6–9 dB.
- **Makers equalise discontinuities.** Boutillon & Ege note that makers do not adjust individual modal features "except perhaps at very particular locations like string-crossing, bridge ends or where the number of unison strings changes". US patent 4,602,548 ("Tone compensator for piano soundboards", Harold A. Conklin Jr., Baldwin Piano & Organ Company, granted 1986) adds "A small mass having a weight within the range of from about 50 grams to about 200 grams" to the bridge at the bass break. Its purpose is to remove "an undesirable difference in timbre between at least two notes produced by playing at least two adjacent piano keys". This implies that steps between neighbours are considered defects, and makers remove them.
- **Voicing precision.** Hall: "Treatment of hammers by a skilled piano technician will control their effective stiffness within about 5 or 10%." Stulov notes that voicing serves "the purpose of adapting the individual hammers to relatively small key-to-key variations".

**Conclusion:** after regulation and voicing, expect differences between adjacent keys above 2 kHz of about 2–4 dB typically and ≤6–9 dB at worst, excluding structural breaks (derived from measured data). Your 24–25 dB swings (E4 −34 → G#4 −10 → D5 −35) are roughly 3–10× too large.

### B3. Why a finite modal board overstates the variation

1. **Deterministic mode shapes at a point.** Each key's drive weight is φ_k(x_key)². For sin·sin plate shapes this is distributed between 0 and 4 (Boutillon & Ege use random α, β uniform on [0,1]). Near a nodal line the weight drops by 20–40 dB. A smooth, symmetric analytic plate has nodal lines shared by whole families of modes, such as all even-m modes along a mid-line. So *systematic* nulls appear at some bridge points and not others. That fits your pattern of a few keys being 25 dB down.
2. **Too few effective modes per partial.** With modal overlap M = n(f)·η·f, a sum of N independent modal contributions has a level scatter of about 5.6/√N dB. Realistic values (η≈0.02, n≈0.02–0.06/Hz) give M≈1–2 at 2–3 kHz, so many modes overlap and the scatter averages out. If your 256 modes follow the low-frequency density (≈0.06/Hz), they run out near 256/0.06 ≈ 4.3 kHz. Above that, the band above 2 kHz is driven by the tails of a few top modes. Low damping makes this worse.
3. **Wrong physics above about 1.1 kHz.** Real modes localise between ribs, and the bridge, as long as its wavelength is long compared with rib spacing, "is coupled to the whole soundboard and the effect of localisation is expected to be lost". Localisation "is expected to reappear when the half-wavelength in the bridge becomes equal to the inter-rib spacing", around 3 kHz. So a real string at the bridge sees a spatially *averaged* drive up to a few kHz. A global plate's φ_k(x) at a single point is the wrong quantity.
4. **The mean-value result.** Skudrzyk (JASA 67, 1105–1135, 1980): the geometric mean of Re(Y) is the characteristic mobility G_c = n(f)/(4M). It "shows that weak damping has no influence on the average level of the mobility" (Boutillon & Ege). The *average* drive is smooth and set by mass and modal density. Only the scatter around it depends on damping and mode count. Boutillon & Ege compared a modal synthesis with randomised Rayleigh mode spacing and a mean-value curve against Giordano's measured impedance. They found "the match is striking, except in the transition zone".

### B4. How to make the drive smooth (published approaches and recommendation)

| Method | Published basis | Pros / cons for your plugin |
|---|---|---|
| **Statistical (mean-value/SEA) above a crossover** | Skudrzyk 1980. Ege & Boutillon synthesise mobility from M, n(f), η. Langley (1994) gives the resonance/antiresonance envelope. | Smooth by construction and physically grounded. Loses deterministic detail you couldn't hear anyway. **Recommended.** |
| **Patch-averaging of the drive along the bridge** | The bridge couples to the whole board while its wavelength is long compared with rib spacing (Boutillon & Ege). | Cheap: replace φ_k(x)² with its average over ±λ_bridge(f)/4. Physically motivated. |
| **Ribs and bridge stiffness in the modal basis** | Berthaut, Ichchou & Jézéquel (Appl. Acoust. 64, 2003). Chaigne, Cotté & Viggiano 2013. Chabassier et al. 2013 (orthotropic ribbed board). | Realistic but needs FEM-quality modes. With only 256 modes you cannot resolve inter-rib localisation above 1 kHz. |
| **Higher modal damping** | Measured η ≈ 1–3% | Use measured values, not more. Raising η above about 3% darkens decay and does not fix systematic nodal nulls. |
| **Frequency-dependent smoothing of mode weights** | Implied by the Boutillon & Ege transition model (1.1–1.5 kHz) | w_k(x) = (1−a(f_k))·φ_k(x)² + a(f_k)·<φ_k²>, with a rising from 0 at ≈1 kHz to 1 at ≈3 kHz. Simple and keeps the low-frequency character. |
| **Measured or common-pole filters per region** | Bank, Zambon & Fontana (IEEE TASLP 18(4), 809–821, 2010, doi:10.1109/TASL.2010.2040524) consider "FFT-based fast convolution and parallel second-order filters" for the soundboard. Zambon et al.: "Distributed piano soundboard modeling with common-pole parallel filters". | Excludes your no-recordings rule if the responses are measured, but common-pole structures with physically synthesised responses fit your constraints. |

**Recommended method:**
1. **Below about 1.1 kHz:** keep the 256-mode modal board, with η drawn around 2% (Boutillon & Ege use η = 2.3%·r, r chi-square distributed) and Rayleigh-distributed mode spacing.
2. **From 1.1 to 3 kHz:** crossfade the mode weights to their spatial mean (or a bridge-patch average). The transition centre is near 1.3 kHz; Boutillon & Ege put it "at ≈ 1310 Hz for point A5".
3. **Above about 3 kHz:** use a mean-value drive. Re(Y) = n(f)/(4M_eff), with an impedance level near 10³ kg/s at mid-bridge for an upright. Scale it by a *smooth* function of bridge position: slowly varying local mass and local modal density from rib-bay lengths, per the three-waveguide model.
4. **Optionally,** add small, smooth, deterministic key-to-key perturbations (≤±2 dB) to avoid sterility, plus intentional steps at the bass break and where unison count changes.

**Part B validation targets:**

| Metric | Target | Basis |
|---|---|---|
| Difference between adjacent keys in energy above 2 kHz (normalised to own total) | median ≤3 dB; 95th percentile ≤6–8 dB | Derived from Keane 2004 (mean 12%, max 30% centroid) |
| Structural breaks (bass break, unison change, bridge ends) | step allowed, but ≤ about 6 dB after "voicing" | Maker practice (patent 4,602,548; Boutillon & Ege) |
| Modal overlap of the board | ≈0.3 at 150 Hz, ≈1 at 1 kHz, ≥0.6 at 3 kHz | Measured (Ege et al. 2013) |
| Loss factor | 1–3%, mean ≈2%, no strong frequency trend to 3 kHz | Measured |
| Mean bridge impedance | ≈10³ kg/s (upright); falls above about 1–3 kHz | Measured (Wogram, Giordano) |
| Modal density | ≈0.06/Hz globally below 1.1 kHz; local apparent density falls to ≈0.01/Hz by 2.5 kHz | Measured |

---

## Recommendations (in priority order)

1. **Run the per-partial linearity check first.** Compute ΔL_k(ff−pp) on the hammer force spectrum and at the bridge for C4. If they differ, find the additive component that does not scale (fixed phantom layer, knock/impulse layer, noise or denormal floor) before touching physics.
2. **Fix the pulse shape.**
   - Implement the Stulov 4-parameter hysteretic felt.
   - Spread the contact force over a 1–2 cm string segment, or use a short FD section around the strike point.
   - Solve the hammer loop implicitly at 4× oversampling.
   - Target a force-spectrum tail steeper than −12 dB/oct at ff and steeper still at pp.
3. **Fit per register** to contact times (≈4 / ≈2 / <1 ms), the pp/ff contact-time ratio (≈1.5), and the mf spectral limit (≈4 / 7 / 10 kHz). Use Table A3 as starting values and fit α yourself.
4. **Make phantom partials scale ∝ amplitude²** (Bank & Sujbert). Expect a few dB of extra ff brightening in the bass and little at C4.
5. **Do not add** touch-dependent string damping, velocity-dependent strike position, or imposed contact times.
6. **Board:** use a hybrid modal + mean-value drive with a 1.1–3 kHz crossfade and η ≈ 2%. Validate against the Part B targets.
7. **Validate brightness on the analysis side:** use BiVib with a window starting ≥30–50 ms after onset (to exclude action noise), per-partial levels, and the same strike-position notch handling in the model and in the measurement.

## Caveats

- Most dynamic- and register-specific spectral numbers in the classic JASA papers are available only as figures behind paywalls. Quantitative statements here come from the authors' 1990 lecture versions. The scaling budgets (tail slope, hysteresis, phantom contributions) are **my analytical estimates**, not published measurements.
- Soundboard damping, modal density and impedance are measured mainly on **uprights** (Ege et al.; Giordano; Wogram). Grand boards are larger and have different rib layouts. Expect similar loss factors and regime changes, but scale the modal density and mass.
- The key-to-key brightness figure comes from one used piano with a method its author questioned. The conversion of centroid to dB is my derivation.
- Stulov's two α fits conflict, and fitted p depends strongly on the model family. Modartt/Pianoteq, Plath/Bader and Ortiz-Berenguer material were not retrieved in this research, so no values are drawn from them.
