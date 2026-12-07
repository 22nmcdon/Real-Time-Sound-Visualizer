<!-- The owner's hammer research for round 10, as received from the parent session on 7 Dec. Kept as received, except
that the message's HTML entities for the ampersand and the angle brackets are written as the characters they stand for. -->

# Per-key piano hammer data for real-time physical modelling: what is actually measured, A0–C8

The only full A0–C8 hammer set in the open literature is Stulov's (2008): smooth laws fitted to measurements on a complete set of new, unvoiced Abel hammers. His mass runs from 11.0 g at A0 to 5.3 g at C8, static stiffness grows exponentially, and p rises linearly from 3.7 to 5.0. Use these as your backbone. Then re-fit K and p per key to voiced-hammer data and to two voicing targets, one for pp and one for ff. The voiced-hammer data are Hall & Askenfelt and Russell & Rossing (p ≈ 2 in the bass, ≈ 4 in the treble) and the five Steinway D notes in Chabassier et al. (2013). Everything else is spot values at 3–15 keys, and much of it comes from model fits rather than direct measurement.

## TL;DR
- **Backbone data:** Stulov's unvoiced Abel set (Applied Acoustics 69, 2008) gives continuous laws for key number n = 1…88. Mass is m = 11.074 − 0.074n + 10⁻⁴n² g. In the hysteretic form F = Q0(u^p + α·d(u^p)/dt), Q0 = 183·e^(0.045n) N/mm^p, p = 3.7 + 0.015n, and α runs from about 260 to 570 µs. The spot values from Chaigne & Askenfelt (C2/C4/C7: K = 4×10⁸ / 4.5×10⁹ / 10¹² N/m^p, p = 2.3 / 2.5 / 3.0) and Chabassier et al. (Steinway D, five notes) are model inputs taken from measurements, not independent per-key measurements. Strike points sit at about 0.12 of string length through the bass and middle, then move toward 1/24 in the top notes.
- **Spectrum versus velocity:** contact time falls from about 4 ms in the bass to under 1 ms in the treble, and varies about ±20% between p and ff (Askenfelt & Jansson). The hammer's "best-excited" frequency scales as v^0.36…0.64. That exponent rises toward the treble and matches (p−1)/(p+1) for the measured p (Russell & Rossing 1998). The only published A0 partial count I found is "up to 50 partials" to about 3 kHz, with the fundamental up to 25 dB below the strongest partial, at an unspecified dynamic. No published source gives "partials within 40 dB" at A0 or C1 for pp versus ff, so you will have to measure it on your own recordings.
- **Voicing:** needling lowers instantaneous stiffness, lengthens relaxation time and changes p permanently (Stulov 2005). Crown needling targets pp harshness and deep shoulder needling targets ff harshness (US 7,196,257; Renner/Baldassin guide). Hard, worn hammers measure lower p (Hall; Russell & Rossing). In the bass, multiple hammer–string contacts at hard blows are real and documented, but I found no listening test showing they matter audibly. Let your coupling solver allow re-contact rather than scripting it.

## Key Findings

1. **No published source measures every key directly with one consistent method on a voiced concert grand.** Stulov's continuous laws come from a measured unvoiced set of Abel hammers, fitted in a hysteretic model. Chabassier & Duruflé's INRIA report RT-0425 lists per-note masses, exponents and strike distances for a Steinway D. Several of its values are empirical laws, and their own five-note JASA table has non-monotonic stiffness (see Caveats).
2. **Hammer mass falls by roughly half across the compass.** It goes from 11.0 g at A0 to 5.3 g at C8 in Stulov's set, and from 12.0 g at D♯1 to 6.77 g at G6 on the Steinway D in Chabassier et al. Masses used in single-string models are smaller: Chaigne & Askenfelt's C4 hammer is 2.97 g. Stulov states the reason: the "acting mass" is total hammer mass divided by the number of strings per note.
3. **Stiffness grows roughly exponentially with key number.** Stulov's static stiffness Q0 rises as e^(0.045n), which doubles about every 15 keys. Instantaneous stiffness F0 rises as e^(0.059n). **The exponent p rises toward the treble in every data set**, but its value depends on the model. Plain power-law fits on voiced hammers give p ≈ 2–4 (Hall & Askenfelt; Russell & Rossing). Hysteretic-model fits on unvoiced hammers give p ≈ 3.7–5.0 (Stulov). Never mix K values that were fitted with different p.
4. **The hammer's spectral reach grows sub-linearly with velocity.** f_max = a·v^b, with b ≈ 0.36–0.50 from A0 to A6 and 0.62–0.64 at D7–F7 (Russell & Rossing, voiced Steinway D hammers). At A0, f_max moves from 775 Hz at 1 m/s to 1370 Hz at 4 m/s. At F7 it moves from 1300 Hz to 3038 Hz.
5. **Voicing changes stiffness reversibly at first but p irreversibly.** Stulov found that "the voicing reduces the hammer stiffness F0 and increases the relaxation time τ0, but does not change the hereditary amplitude ε." He also found that p "is changed by needling and remains constant." Technicians aim at evenness over the whole dynamic range, not at a single velocity. Hall puts their stiffness control at "within about 5 or 10%".
6. **Multiple contacts in the bass are documented.** They appear in measurements (Askenfelt & Jansson III, 1993) and in simulations (Hall 1987; Stulov 2008). Shank flexing changes the contact force (Giordano & Winans 2000; Birkett 2013). Audibility has not been shown by any controlled listening test I could find.

## Details

### 1. Per-key hammer parameters

#### 1a. Continuous laws (the only A0–C8 set): Stulov, unvoiced Abel hammers

Source: A. Stulov, "Physical modelling of the piano string scale," *Applied Acoustics* 69 (2008) 977–984, doi:10.1016/j.apacoust.2007.07.008. The underlying measurements are in Stulov, "Experimental and computational studies of piano hammers," *Acta Acustica united with Acustica* 91 (2005) 1086–1097, and Stulov, SMAC 03 (2003). **Status: model fit (hysteretic model) to measured dynamic force–compression curves of a complete new set of unvoiced hammers. These are not voiced concert-grand hammers.**

Stulov's laws, quoted from Eqs. (10)–(11), for 1 ≤ n ≤ 88:
- "F0 = 15500 exp(0.059n); Q0 = 183 exp(0.045n); p = 3.7 + 0.015n; ε = 0.9894 + 8.8×10⁻⁵ n; τ = 2.72 − 0.02n + 9×10⁻⁵ n²; α = 259.5 − 0.58n + 6.6×10⁻² n² − 1.25×10⁻³ n³ + 1.172×10⁻⁵ n⁴"
- "The hammer masses of this set were approximated by m = 11.074 − 0.074n + 10⁻⁴ n²… The mass of hammer 1 (A0) is 11.0 g, and the mass of hammer 88 (C8) 5.3 g."
- F0 and Q0 are in N/mm^p and τ is in µs. α is printed as "(ms)", but the paper's own check value is "α = 310 µs… normal value of retarded time" for n = 49, at "p = 4.43, and static hammer stiffness Q0 = 1660 N/mm^p". The formula reproduces that check exactly, so α is in µs.
- The two models: four-parameter F = F0[u^p − (ε/τ)∫u^p(ξ)e^((ξ−t)/τ)dξ], and three-parameter F = Q0[u^p + α·d(u^p)/dt], with Q0 = F0(1−ε) and α = τ0/(1−ε) (SMAC 03).
- Stulov uses the three-parameter form because the τ ≈ 2 µs of the four-parameter form forces a much finer time step. This matters at 48 kHz, where α (12–27 samples) is resolvable and τ0 is not.

Values I computed from those laws:

| Note (n) | Mass m (g) | p | Q0 (N/mm^p) | α (µs) | F_static at 0.5 mm (N) |
|---|---|---|---|---|---|
| A0 (1) | 11.0 | 3.72 | 191 | 259 | 14.5 |
| C1 (4) | 10.8 | 3.76 | 219 | 258 | ≈16 |
| C2 (16) | 9.9 | 3.94 | 376 | 263 | 24.5 |
| C3 (28) | 9.1 | 4.12 | 645 | 275 | ≈37 |
| C4 (40) | 8.3 | 4.30 | 1107 | 292 | ≈56 |
| C5 (52) | 7.5 | 4.48 | 1900 | 318 | ≈85 |
| C6 (64) | 6.8 | 4.66 | 3260 | 362 | ≈129 |
| C7 (76) | 6.0 | 4.84 | 5594 | 439 | 195 |
| C8 (88) | 5.3 | 5.02 | 9600 | ≈571 (quartic extrapolation) | ≈296 |

There is an independent check of the law. Kartofelev et al. (Vienna Talk 2010) use, for n = 70, "static stiffness Q0 = 4270 N/mm^p", which equals 183·e^(0.045·70). For a triple-strung note they also divide the mass per string: "m = 2.1 g".

Between-maker spread is large. For four new hammers of about the same size ("m0 = 9 g ± 0.2 g"), Stulov's SMAC 03 table gives F0 = 44.0 / 31.4 / 16.3 / 23.2 kN/mm^p for Abel / old Renner / new Renner / Imadegawa. Relaxation times were τ0 = 2.30 / 2.0 / 1.82 / 2.0 µs. **That is a factor of about 2.7 in stiffness between makers at the same key.** Treat any single table as one instrument's voicing, not as a universal constant.

#### 1b. Steinway D spot values: Chabassier, Chaigne & Joly and Chabassier & Duruflé

Source: J. Chabassier, A. Chaigne, P. Joly, "Modeling and simulation of a grand piano," *JASA* 134(1) (2013) 648–665, doi:10.1121/1.4809649, Table III. Parameter source: Chabassier & Duruflé, "Physical parameters for piano modeling," INRIA RT-0425 (2012). **Status: model inputs, described as "data either obtained from manufacturers or from our own measurements". Not separated into measured and assumed values.**

| Note | String length L (m) | p | K_H (N/m^p) | M_H (g) | Strike distance x_H (m) | x_H/L (my calculation) |
|---|---|---|---|---|---|---|
| D♯1 | 1.945 | 2.4 | 4.0×10⁸ | 12.00 | 0.25 | 0.129 |
| C2 | 1.600 | 2.27 | 2×10⁹ | 10.20 | 0.2 | 0.125 |
| F3 | 0.961 | 2.4 | 1.0×10⁹ | 9.00 | 0.115 | 0.120 |
| C♯5 | 0.326 | 2.6 | 2.8×10¹⁰ | 7.90 | 0.039 | 0.120 |
| G6 | 0.124 | 3.0 | 2.3×10¹¹ | 6.77 | 0.015 | 0.121 |

The force law is F = K_H·Φ + R_H·dΦ/dt, with Φ = [(compression)⁺]^p. The paper states that p "varies between 1.5 and 3.5". Table III gives no R_H values. The contact is spread over "a few mm to nearly 2 cm" depending on the note.

RT-0425's Appendix A shows bass rows that are probably A0–D1, though the column headers were not visible to me: "p = 2.310, 2.305, 2.300, 2.295, 2.291, 2.287", "x^H (m) = 0.241, 0.240, 0.238, 0.236, 0.233, 0.229" and "M^H (g) = 10.95, 10.89, 10.83, 10.76, 10.70, 10.64". That is a decrease of about 0.06 g per key in mass and about 0.004–0.005 per key in p in the low bass. I could not retrieve the report's K_H law or its dissipation law, because the HAL server blocked access.

#### 1c. Three-key values: Chaigne & Askenfelt (1994), from Hall & Askenfelt's measurements

Source: A. Chaigne, A. Askenfelt, "Numerical simulations of piano strings. II," *JASA* 95(3) (1994) 1631–1640. The felt data come from D. E. Hall & A. Askenfelt, "Piano string excitation V: Spectra for real hammers and strings," *JASA* 83 (1988) 1627–1638. **Status: power-law parameters derived from measured hammers (a Hamburg Steinway), used as simulation inputs.**

| Note | K (N/m^p) | p | Force at 0.5 mm / 1 mm (my calc.) | Mass, strike ratio |
|---|---|---|---|---|
| C2 | 4×10⁸ | 2.3 | 10 N / 50 N | mass and β not verified |
| C4 | 4.5×10⁹ | 2.5 | 25 N / 142 N | 2.97 g, β = 0.12 ("Mh=2.97/1000", "alpha=0.12; % Relative striking position", Teng 2012, reproducing Chaigne & Askenfelt; Bilbao 2014 rounds to "M=0.0029 kg… position 0.12") |
| C7 | 1×10¹² | 3.0 | 125 N / 1000 N | mass and β not verified |

The values quoted for K and p are from Woodhouse, Euphonics §12.2: "C2 (K = 4×10⁸, α = 2.3), C4 (K = 4.5×10⁹, α = 2.5) and C7 (K = 1×10¹², α = 3.0)." I could not check the C2 and C7 hammer masses and strike ratios against the original paywalled table (Chaigne & Askenfelt II, doi:10.1121/1.408549). The figures of about 4.9 g and 2.2 g that circulate secondhand are unverified, so do not cite them.

#### 1d. Exponent across the keyboard on voiced hammers: measurements (Hall & Askenfelt; Russell & Rossing)

- **Russell & Rossing**, "Testing the nonlinearity of piano hammers using residual shock spectra," *Acustica/Acta Acustica* 84 (1998) 967–975. **Status: direct measurement of force pulses from hammers thrown by the action against a rigid force transducer.** The hammers were a factory-voiced Steinway D set ("model D 274 cm"), hard worn hammers from a 1972 Steinway B, and unfinished soft hammers. Quotes:
  - Hall and Askenfelt "measured values of p ranging from 2.2 to 3.5 for hammers taken from pianos, and 1.5 to 2.8 for unused hammers."
  - "Measurements made for voiced hammers from several pianos show a smooth increase from p ≈ 2 in the bass, to p ≈ 4 in the treble."
  - On the D2 hammer: "s = 0.27 corresponding to p = 2.2."
  - Dynamic fits by Suzuki, Boutillon, and Yanagisawa & Nakamura give "typical values of p ranging from 2.3 to 3.6 for voiced piano hammers", with "K and exponent p having different values for compression and relaxation."
- **Hall** (KTH "Five lectures", 1990) reports "a greater degree of nonlinearity toward the treble". He adds that "the decrease in contact time from bass to treble is mainly a result of the decreasing hammer mass."
- **PSU summary (Russell)** says static measurements give "2.2 to 3.5… with no definite trend from bass to treble", and that "the preferred range… is 2 < p < 3" according to performer surveys. This conflicts with the dynamic finding of p rising toward the treble. The dynamic (pulse-width) method is the one relevant to playing conditions.

#### 1e. Strike point (fraction of speaking length)

| Source | Register | Value | Status |
|---|---|---|---|
| Stulov 2008 (Estonia-Minion, 163 cm grand) | A0 / A♯2 / B2 / A4 / A5 | l/L = 150.2/1239.2 = 0.121; 99.2/831.2 = 0.119; 123.0/1031.0 = 0.119; 47.0/399.3 = 0.118; 21.9/208.3 = 0.105 | Design data (Table 1) |
| Stulov 2008 | Upper ~60 notes | "gradually becomes displaced from 1/8 to 1/24 of the whole string length in the direction of the high notes"; A5 "close to 1/8.8 (a = 0.114)" | Practice statement |
| Chabassier et al. 2013 (Steinway D) | D♯1–G6 | 0.129 → 0.120 | Model input |
| Chaigne & Askenfelt 1994 | C4 | 0.12 | Model input |
| Conklin, US Patent 4,674,386 | Lowest bass, "augmented" | Optimum "d/L of approximately 0.172", with a bass hammer head of "approximately 8.3 grams" | Experimental design result |

#### 1f. Contact duration versus velocity and register

- **Measured (Askenfelt & Jansson, KTH "Five lectures"; JASA 88, 1990):** "the contact durations decrease from about 4 ms in the bass to less than 1 ms in the highest treble." At C4, "the variation in contact duration within a comfortably accessible dynamic range (p–ff) is about +/- 20% compared to mezzo forte." In the bass, "the contact duration is only about 10% of the fundamental period."
- **Measured on a rigid target (Russell & Rossing):** for the hard A3 hammer, "the pulse half-width decreased from 0.42 ms at 1 m/s to 0.23 at 5 m/s." At 4 m/s it gave "183 N and the half-width is 0.24 ms." The peak forces measured spanned "5–310 N".
- **Velocity range:** Boutillon measured "0.11 m/s (pianissimo) to 6.83 m/s (fortissimo)" (as quoted by Woodhouse). Goebl, Bresin & Galembo (JASA 118(2), 2005) cite Askenfelt & Jansson (1991, p. 2385) for "approximately 5 m/s final hammer velocity" at a forte keystroke and "1 m/s" at a piano tone. Askenfelt & Jansson's KTH lecture likewise gives a forte maximum hammer velocity of "about 5 m/s (18 km/h)".
- **Interpolation law (derived, not measured):** for a lumped mass on a power-law spring, contact time τ ∝ v^((1−p)/(1+p)) and F_max ∝ v^(2p/(p+1)). That gives τ ∝ v^−0.39 at p = 2.3 and v^−0.5 at p = 3. This matches Hall's relation, τ ∝ F_max^((1−p)/2p), quoted by Russell & Rossing. On real strings, reflections from the agraffe cut bass contacts short, so treat this law as valid on a rigid target and for mid and treble notes.

### 2. Spectral width and centroid versus velocity, by register

- **Hammer-side measurement (Russell & Rossing, Table I, voiced Steinway D).** The fit is f_max = a·v^b, with v in m/s and f in Hz:
  - A0: a = 763.2, b = 0.41
  - D1: a = 732.3, b = 0.39
  - A1: a = 639.7, b = 0.41
  - D2: a = 746.6, b = 0.36
  - A2: a = 723.2, b = 0.40
  - D3: a = 749.6, b = 0.44
  - A3: a = 755.6, b = 0.46
  - D4: a = 849.1, b = 0.40
  - A4: a = 827.1, b = 0.46
  - A5: a = 992.6, b = 0.48
  - A6: a = 1147.0, b = 0.50
  - D7: a = 1261.9, b = 0.64
  - F7: a = 1306.9, b = 0.62

  **Interpretation:** the cutoff is almost flat in absolute frequency (about 650–1300 Hz at 1 m/s) across six octaves. So in partial numbers, the bass gets dozens of partials and the top octave gets one or two. The exponent b agrees with the derived (p−1)/(p+1): p = 2.2 gives 0.375 and p ≈ 4.5 gives 0.64. That is a useful consistency check for your per-key p.
- **Register behaviour (Russell & Rossing).** The quote: "Sound spectra for the A0 string extend up to about 3000 Hz and contain up to 50 partials; the fundamental is as much as 25 dB lower than the strongest partial… In the upper two octaves… only one or two partials are present." For A0 at 1 and 4 m/s, f_max = 775 and 1370 Hz, which are partials of order 28 and 50. The dynamic level of the "50 partials" figure is not stated.
- **Mid-range string spectra (Hall & Askenfelt, C4):** "the pianissimo spectrum is much steeper than the fortissimo," and the measured spectra are "much steeper" than 12 dB/octave, "especially for pianissimo playing."
- **Simulation only (Woodhouse, Euphonics):** for a C2 hammer, the force-spectrum turnover moves from "about 100 Hz" at 0.11 m/s to "up around 1 kHz" at 6.83 m/s.
- **Partials within 40 dB at A0 and C1, pp versus ff: not found in any source I could access.** Askenfelt & Jansson III (JASA 93, 1993) has bass string spectra at p–mf–f and is the most likely primary source, but it is paywalled. For an estimate: take the hammer cutoff f_max(v) from Russell & Rossing's A0/D1 fits. With partial spacing of about 27.5 Hz (A0) or 32.7 Hz (C1), a −40 dB bandwidth of a few times f_max implies something like tens of partials at pp and more than 60 at ff. **This is an inference to test against recordings, not a measurement.**

### 3. Voicing: what it does to the felt and how it maps to parameters

**Measured effects on the felt:**
- **Stulov 2005 (needling, measured on his testing device):** "The voicing reduces the hammer stiffness F0 and increases the relaxation time τ0, but does not change the hereditary amplitude ε." Also: "The voicing process have a similar effect as an increase in air humidity, making the hammer softer." And: "the nonlinearity exponent p reflects the character of the felt structure. This value is changed by needling and remains constant, indicating that the voicing process introduces irreversible changes." Stiffness showed "a recovery towards the initial characteristic after a large number of strikes."
- **Hall & Askenfelt's matched set (via Russell & Rossing):** for four matched hammers voiced from very hard to very soft, the results were "p = 2.3 for the hardest hammer, p = 2.8 for the softest hammer, and p = 3.3 for a hammer so soft it was effectively ruined." Worn hard hammers measure lower p than voiced ones, a finding that agrees across Hall and Russell & Rossing. Hall's interpretation is that a harsh sound means the pp tone does not get dark enough.
- **Russell & Rossing:** hard hammers have higher f_max at a given velocity over the lower two-thirds of the keyboard, with a similar f_max range. Unvoiced soft hammers (outer layers not yet filed off) have lower f_max and a narrower range.
- **US Patent 5,537,862 (load-cell method, Steinway M action):** cutoff for voiced hammer #1 was 1.53 kHz and for #88 was 3.46 kHz. The slope of cutoff against velocity was 4.876 Hz per in/s unvoiced versus 9.350 voiced for hammer #1. Factory finishing roughly doubled the velocity sensitivity of brightness.

**Technician practice (not measured; craft guides):**
- **US 7,196,257 (computer-aided voicing):** "a tone that is judged to be hard at predominantly loud volumes (forte) is indicative of a hammer requiring deep-needling at the shoulders… hard at soft (pianissimo) volumes… shallow needling at the striking surface." Listed techniques: "needling, chemically treating, filing, lacquering, and steam ironing."
- **Renner/Baldassin guide (Steinway service collection):**
  - "Start needling low on the shoulder (9:00 and 3:00) and work up toward the crown (10:30 and 1:30)."
  - "If the attack is too bright, very light needling at or just under the crown will soften the striking surface."
  - "ironing over the crown… harden[s] the surface… ironing on the crown has a tendency to make the sound 'pingy'."
  - Test procedure: "Dynamic Range—Play sample notes from pianissimo… to fortissimo… using ten blows," then "Evenness—Play chromatically up and down the keyboard."
- **PTG consumer guidance:** for a weak or mellow tone, harden "by filing away soft outer layers of hammer felt or by applying a chemical hardening solution." PTG forum practice uses dilute lacquer, for example "6:1 acetone/lacquer" on the lower shoulders, or "10 parts thinner, 1 part lacquer". This is anecdotal, and technicians warn that furniture lacquers "rob the fiber of elasticity."

**Mapping to F = K·x^p with hysteresis.** This mapping is my synthesis of the sources above.

| Voicing action | Felt region | Main audible effect | Model parameter change |
|---|---|---|---|
| Shallow crown needling | Surface | Softer pp and mf attack | Lower force at small compression (≤0.2 mm), which means lower K and higher p at fixed ff force |
| Deep shoulder needling | Core and foundation | Less ff harshness, more "bloom" | Lower force at large compression, which means lower p (or a softened high-x branch); longer α/τ0 (Stulov) |
| Ironing or filing the crown | Surface | Brighter pp ("pingy" if overdone) | Raises small-x stiffness, which means higher K and lower p |
| Lacquer in shoulders or core | Foundation | More power and sustain at f–ff | Raises large-x stiffness, which means higher p (with K re-solved); may reduce hysteresis |
| Wear (string grooves, packing) | Surface | Harsh at all levels, poor pp | Lower p and higher K (Hall; Russell & Rossing) |

**How a technician evens tone across touch, translated into a procedure.** Voice for two anchor dynamics per note, not one. At pp, aim for consistent attack brightness note to note, adjusted by surface treatment. At ff, aim for a consistent power and harshness ceiling, adjusted by the shoulders and core. Then check the whole pp–ff ramp chromatically. In model terms, each key needs two constraints (brightness or f_max at about 0.5 m/s and at about 5 m/s). Those two constraints determine K and p. A single-velocity match leaves p, the timbre spread across dynamics, uncontrolled.

### 4. Hammer shank and multiple strikes in the bass

- **Multiple contacts exist in the bass at hard blows.** Askenfelt & Jansson III (JASA 93, 1993) analyses "multiple contacts in the bass" in measured string motion. Stulov (2008) simulated the A0 string at 5 m/s. He wrote that "for a hard blow the hammer leaves the string just before the first reflection returns from the agraffe… the reflection pulse may catch up with the hammer and make a renewed contact. This undesirable phenomenon is referred to as multiple contacts." Raising the A0 tension to 1350 N made "the second pulse magnitude… extremely small for all the values of hammer velocity". In other words, piano designers scale the bass to suppress multiple contacts. Hall (JASA 81, 1987) handles the same multiple contacts analytically for a hard hammer.
- **The shank flexes and vibrates.** Giordano & Winans (*JASA* 107 (2000) 2248–2255, doi:10.1121/1.428505) concluded that "bending of the hammer shank, and also the time required for the force to be transmitted from the outer edge of the hammer to its core, play significant roles". Askenfelt & Jansson measured shank modes, including a "ripple" mode at 250 Hz on C4. Relative to C4, it was "lower… (−15%)" for a bass hammer and "much higher (+80%)" for a treble hammer, and it influences the hammer "during the last milliseconds before string contact." Birkett (JASA 133(4), 2013) found from high-speed imaging that "actual felt compression [can] be greater than the apparent, if physical contact is broken while the string is embedded in the felt."
- **Simulations of the action are mixed.** Vyasarayani, Birkett & McPhee (JASA 125(6), 2009, doi:10.1121/1.3125343) found that, compared with a rigid stop, a real string increases scuffing and contact time and decreases shank vibration amplitude and peak force. Hammer–string friction "decreases the duration of contact," and "significant differences in hammer and string motion were predicted for a highly flexible hammer shank." Izadbakhsh, McPhee & Birkett (ASME J. Comput. Nonlinear Dyn., 2008) used a Rayleigh-beam shank and found that shank flexibility "does not significantly affect the rotation of the other parts" of the action.
- **Audibility: unproven.** Stulov calls multiple contacts "undesirable". In a conference abstract, Saitis, Orr & van Walstijn (JASA 125, 2684, 2009) reported "small audible differences… for bass strings struck with high initial hammer velocities," but that concerns string stiffness, not double strikes. I found no controlled listening test isolating second contacts or shank vibration. **My position:** a correct waveguide coupling with realistic bass mass, strike point and hysteresis will produce second contacts by itself when they physically occur. Do not script a double strike. Shank flexibility is a second-order refinement for the attack. Revisit it only if ff bass attacks sound too clean against recordings.

## Recommendations

1. **Build the backbone from Stulov's laws (1a), but re-scale them to voiced, played-in hammers.** Keep his mass law and the e^(0.045n) stiffness growth, which gives smooth spectral continuity. Re-fit p and Q0 so that the pulse-width exponent matches the voiced-hammer measurements (p_eff about 2.2 at D2 rising to about 4 near D7–F7) and so that f_max(v) matches Russell & Rossing's a·v^b table within about 10%. Their table is the closest thing to a per-register brightness-versus-velocity target.
2. **Compare and interpolate stiffness only as force at a reference compression** (for example F at 0.5 mm and at 1 mm), never as raw K. Then solve for K and p per key. This also makes Chaigne & Askenfelt, Chabassier and Stulov comparable.
3. **Use the three-parameter hysteresis F = Q0(u^p + α·d(u^p)/dt).** α runs from about 260 µs in the bass to 440–570 µs at C7–C8. That is 12–27 samples at 48 kHz, so it is resolvable without oversampling. The four-parameter τ0 of about 2 µs is not.
4. **Set strike ratio β at 0.12–0.13 from A0 to about C5, then taper to about 1/16–1/24 at C8, staying monotonic.** Expect a strong notch at partial ≈ 1/β. Stulov notes that small shifts (0.114 → 0.105 at A5) give a "more uniform spectrum".
5. **Implement voicing as two per-key controls, "pp brightness" and "ff brightness".** Each control maps to F(0.1–0.2 mm) and F(≈1 mm), which in turn determine K and p. Add a third control for hysteresis (α), following Stulov's finding that needling lengthens τ0. Even the instrument the way a technician does: match at pp and at ff, then audit the ramp.
6. **Contact model:** keep contact detection live for at least two round trips from strike point to agraffe after the first separation, so that bass re-contacts occur naturally. For the effective mass per string, use total hammer mass divided by the number of strings when coupling to separate waveguides, as Stulov does. Add ±5–10% per-key stiffness scatter, the voicing tolerance Hall describes.
7. **Close the A0/C1 partial-count gap yourself.** Measure partials within 40 dB at pp (about 0.5 m/s) and ff (about 5 m/s) on licensed reference recordings or measurement data. Treat the measurement as a calibration target only, since no samples ship.

## Caveats

- **Measurement versus fit:**
  - *Direct measurements:* Russell & Rossing's force pulses, p and f_max; Hall & Askenfelt's p; Askenfelt & Jansson's contact times; Stulov's raw curves.
  - *Model fits:* Stulov's laws.
  - *Model inputs of mixed origin:* Chaigne & Askenfelt; Chabassier et al.
- **Chabassier et al.'s Table III is internally non-monotonic.** At 0.5 mm, C2 (K = 2×10⁹, p = 2.27) gives about 64 N, which is stiffer than F3 (about 12 N) and close to C♯5 (about 73 N). G6 gives about 29 N. This probably reflects transcription differences or per-note tuning in the model. Do not interpolate through it blindly.
- **Hammer parameters depend on the test conditions.** Stulov found F0 = 480 N/mm^p against a flat surface but 400 N/mm^p against a 4.3 mm string. He also found F0 = 330, p = 2.0 against a 2.25 mm string and F0 = 270, p = 1.8 against a 1.25 mm string. Rigid-target data overstate stiffness on real strings.
- **Whether a power law is valid at all is disputed.** Giordano & Winans' title asks exactly that. Giordano (2004) reports an "effective softening of the hammer during playing conditions" that standard forms miss. The exponent p is model-dependent: about 2–4 in a plain power law and about 3.7–5 in Stulov's hysteretic form.
- **Unvoiced versus voiced, and maker spread.** Stulov's set is new and unvoiced. Makers differ by about 2.7× in F0 at the same key, and voicing changes p irreversibly.
- **Static versus dynamic trend.** Static measurements report "no definite trend" in p across the keyboard. Dynamic measurements show a clear rise toward the treble. For synthesis, use the dynamic data.
- **Not verified:** the C2 and C7 masses and strike ratios in Chaigne & Askenfelt's Table I; RT-0425's stiffness and dissipation laws (the server blocked access); and any published "partials within 40 dB" count at A0 or C1.
