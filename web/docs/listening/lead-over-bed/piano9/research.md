<!-- The owner's research for round 9, as received from the parent session on 7 Dec. Kept as received, except that the
message's HTML entities for the ampersand and the angle brackets are written as the characters they stand for. -->

# The piano soundboard for real-time physical modelling: modal structure and per-key bridge excitation

Keep the 256 modes as one shared board. Drive it through a small number of bridge "buses" (about 16–24, set by the bending wavelength at roughly 1.2–1.4 kHz), not through one point and not through 88 separate per-key filters. Damp the modes at a loss factor near 2%, the measured value. Space them so the modal overlap reaches about 1 above roughly 400 Hz. Above the rib-waveguide limit (about 1.1–1.6 kHz), each key should excite a different random-looking set of localised modes rather than an interpolation of smooth shapes.

## TL;DR
- **Real board, measured:** the modal density is roughly constant at about 0.05–0.06 modes/Hz on an upright up to about 1.1 kHz. Above that, the modes localise between ribs and the density seen from any one point falls toward about 0.01 modes/Hz by 2.5 kHz. The loss factor stays at 1–3% (mean about 2%) up to several kHz with no strong trend. The modal overlap rises from about 0.3 at 150 Hz to about 1 at 1 kHz, then falls to about 0.6 at 3 kHz (Ege, Boutillon & Rébillat 2013).
- **Bridge per key:** the mean bridge impedance is about 10³ kg/s (about −60 to −65 dB re 1 m/s/N). At any one point it swings ±10–15 dB with frequency. A finite-element model of a Steinway D puts the bass-bridge keys about 10 dB below the long bridge, because its 60 mm bass bridge makes the board "locally stiffer at the bass bridge", and shows lower mobility wherever a string sits on a rib (Elie, Cotté & Boutillon 2022). Measured 88-key mobility maps of a strung concert grand have not been published. Nor has a verified 88-key loudness-evenness dataset for a voiced grand, so budget for about 1 dB between neighbouring keys and a few dB of trend across registers.
- **Method:** build per-key mode-shape tables from a ribbed orthotropic plate model. Reduce them to rank K≈16–24 with an SVD (mix the voices into K buses, then K×256 projections). For 256 modes this costs about 5k multiply-adds per sample in total, independent of polyphony. The failures are audible: one drive point gives every note the same box colour and knock. Too few or too lightly damped modes give pitched, metallic "tok" ringing and wolf-like loud or dull notes. Too few interpolation points give a level and timbre pattern that repeats every few keys.

## Key Findings

1. **There are two regimes, and the boundary between them is your most important design parameter.** Below f_g, the ribbed board behaves like a homogeneous orthotropic plate: its modes are global and its density is near-constant. Boutillon, Ege & Paulello give f_g ≈ 1.2 kHz as the general figure, above which "the modal density depends slightly on the point of observation and strongly decreases with frequency… the vibration is confined between ribs which act as structural wave-guides." Above f_g, half a bending wavelength is shorter than the rib spacing, so the inter-rib strips act as waveguides. Slightly irregular rib spacing then localises the vibration "in restricted areas (one or a few inter-rib spaces)" (Ege, Boutillon & Rébillat 2013), usually on one side of the bridge. Boutillon et al. model it as extending over "three inter-rib regions: the one containing Q and the two adjacent ones." The measured or modelled f_g is 1184 Hz (Atlas upright), 1589 Hz (Hohner upright), 1394 Hz (Schimmel upright), 1477 Hz (Steinway B) and 1355 Hz (Steinway D).
2. **Damping is roughly frequency-independent as a loss factor.** η ≈ 2% ± 1% means the decay rate grows in proportion to frequency: a T60 of about 1.1 s at 100 Hz, about 0.11 s at 1 kHz and about 0.02 s at 5 kHz. Chaigne et al. had to use η = 1.5% for their model to match measured bridge mobility.
3. **256 modes is enough in total, but not enough if spent at the physical density.** Chabassier, Chaigne & Joly needed 2400 FEM modes to cover a Steinway D board from 0 to 10 kHz. With η = 2%, though, a log-uniform spacing giving overlap µ ≈ 1 from 50 Hz to 10 kHz needs only (1/η)·ln(200) ≈ 265 modes (my calculation). Above 1 kHz, a single drive point "sees" only the locally confined modes in any case.
4. **There is no published measured key-by-key bridge-mobility map.** Only a handful of bridge measurements exist (Wogram, Nakamura, Conklin, Giordano), and only Conklin's is on a grand. Key-to-key structure must therefore come from a model (FEM or ribbed-plate) checked against those few curves.
5. **Board size and type change the low-frequency modal structure most, and the mid/high statistics surprisingly little.** Boutillon, Ege & Paulello's models put the modal density and characteristic impedance of three uprights and two Steinways within roughly the spread caused by a 1 mm change in board thickness. Grands have both higher density and higher impedance. The audible differences are in the bottom 50–250 Hz and on the bass bridge.

## Details

### 1. The real board's modal behaviour (50 Hz – 10 kHz)

**Measured upright data (Ege, Boutillon & Rébillat, JSV 2013; Ege & Boutillon, ICA 2010).** The board was an Atlas upright with a rectangular soundboard measuring 0.91 m × 1.39 m × 8 mm, tested in playing condition in a pseudo-anechoic room. High-resolution (ESPRIT) modal analysis was carried out up to about 2.5–3 kHz.
- **Linearity:** the nonlinear part of the response was "quantitatively estimated for the first time, at ≈ −40 dB below the linear part at the ff nuance" (range −30 to −50 dB). A linear modal board is therefore physically justified.
- **Loss factor:** "maintained between 1 and 3% over several kHz, with a significant dispersion but without strong systematic variations." The mean is about 2%, close to that of spruce itself. The authors attribute the spread partly to the different radiation efficiencies of individual modes.
- **Modal density:** it increases slowly and tends to about 0.06 modes/Hz below about 1.1 kHz ("behaves more or less like a homogeneous plate"). Their mobility synthesis uses n∞ = 1/19.5 modes/Hz, η = 2% and M = 9 kg. Over 300–2500 Hz the density "varies between 0.05 and 0.01 modes/Hz", falling above 1.1 kHz as the waves localise between ribs.
- **Modal overlap µ = fη/Δf:** above 30% at all frequencies over 150 Hz. It goes from 30% at 150 Hz to 100% at 1 kHz, then falls to 60% at 3 kHz. **For this upright, the measured overlap crosses 1 at about 1 kHz.** It falls back below 1 above that only because the apparent (point-observed) density drops when the modes localise.
- **Boundary conditions:** effectively clamped, except at very low frequencies.

**Chaigne, Cotté & Viggiano (JASA 2013).** FEM of an upright-sized ribbed board (1.41 × 1.01 m, 9 mm thick, 10 ribs), compared with scanning-vibrometer measurements on Pleyel P131 boards.
- About 700 modes lie in 0–5 kHz for an upright board.
- The lowest modes barely depend on rib spacing: regular and irregular spacing put the (2,1) mode at 110 Hz and 108 Hz.
- Above about 1.0–1.2 kHz, "even a slight departure from R spacing induces a strong localization of the mode." The measured P131 rib spacing is 11.6–14.6 cm (mean 13.2 cm, s.d. 0.97 cm).
- The treble bridge moves as a rigid body below 300 Hz. Above that it shows a few free-beam-like modes (one measured at 2010 Hz). Otherwise it acts as an almost fixed boundary, so most high-frequency modes vibrate on only one side of it.
- About 31 modes near a given frequency were needed to reconstruct an operating deflection shape at 2149 Hz; 21 modes gave less than 10% error.

**Berthaut, Ichchou & Jézéquel (Applied Acoustics 2003)** first described the rib-waveguide regime, which Ege et al. and Chaigne et al. confirmed. **Giordano (JASA 1998)** measured impedance from 50 Hz to 10 kHz on an upright. The rib-related impedance drop appears at about 700 Hz between ribs but only at about 2.5 kHz on the treble bridge near a rib. Below that drop, the impedance on the bridge near a rib (1–2·10³ kg/s) is 2–3 times higher than between ribs (0.6–0.7·10³ kg/s).

**Grand piano figures.**
- Conklin (1990 lecture; JASA 1996 Part II), measured on a concert grand board: first mode at 49 Hz, second at 67 Hz, third at 89 Hz, eighth at 184 Hz. When fully assembled, the first mode shifts from 48 Hz to "around 60 Hz" and the peaks become broader and lower. A Conklin patent gives 60–70 Hz for a large assembled grand.
- Chabassier, Chaigne & Joly (model): 2400 modes for a Steinway D in 0–10 kHz, an average of 0.24 modes/Hz.
- Elie, Cotté & Boutillon (2022, FEM): a Steinway-D-like reference board has a higher modal density than the measured upright.

**Where µ passes 1:**
- Measured upright: at about 1 kHz.
- Grands: the larger modal density pushes the crossing lower, to an estimated 500–800 Hz. This is an inference from Boutillon et al.'s finding that grands have higher density, not a direct measurement.
- Above f_g, the overlap seen from any single drive point is roughly 0.6–2, depending on how many localised modes the drive point couples to.

**Model assumption to adopt:** η = 2% constant, applied as a per-mode decay α = πfη. Add ±1% random dispersion per mode, which matches the measured scatter and breaks up regularity.

### 2. The bridge per key

**What has been measured (all normal to the board):**
- **Wogram (1980):** impedance at F♯4 (key 46) on an upright in playing condition, about 10³ kg/s on average over 100–1000 Hz. His fall-off above 1 kHz is considered partly a measurement artefact.
- **Nakamura (1983):** mobility at keys 1, 25, 27 and 40 on an upright, up to 5 kHz. Mobility "becomes suddenly much larger" above about 1 kHz (the inter-rib effect). The secondary sources give no numeric levels.
- **Conklin (1996, Part II):** mobility at E2 (key 20) on the bass bridge of a concert grand, with and without strings and plate, up to 3.2 kHz. Assembly raises the first-mode frequencies and lowers the modal peaks by about 15 dB, but changes little above 1 kHz. At the treble bridge (C6, key 64), the longitudinal (string-direction) mobility of the bare board is 10–20 dB above the normal mobility above about 1 kHz. Assembly lowers it by 10–15 dB, leaving it comparable to the normal mobility at 2–3 kHz in playing condition.
- **Giordano (1998):** C4 on an upright, about 1500 kg/s mean, which equals −63.5 dB re 1 m/s/N.
- Ege & Boutillon's mean-value synthesis gives about 800 kg/s at a mid-bridge point, with "fluctuations of ±10–15 dB… consistent with measurements published by Conklin."

**Key-by-key variation (modelled, not measured).** Elie, Cotté & Boutillon (Acta Acustica 2022) simulated a Steinway-D-like board with an FEM: 8 mm panel, η = 2%, geometric-mean mobility over 25–5000 Hz at each string point.
- Reference board: mean mobility −65 to −63 dB on the long bridge.
- Bass-bridge keys 1–18 sit about 10 dB lower (about 5 dB lower with a 16 mm board). The model's bass bridge is 60 mm high against 20 mm for the treble bridge, and in the authors' words "the soundboard is locally stiffer at the bass bridge."
- Mobility dips where a rib runs under a string point: "when a string is located on a rib, the mobility is lower whereas it is higher when the string is located far from a rib." With no ribs, mobility "is almost constant in the medium and treble string range." The reference rib layout keeps keys 40–60 "almost as homogeneous as" a rib-less board, whereas doubling the rib spacing produces about 6 dB of key-to-key oscillation.
- Real makers vary rib dimensions systematically from bass to treble to tune this local impedance. Ege et al. (2013) give rib heights "varying from 15 to 25 mm (thinner toward the treble region)", and the reference board in Elie et al. (2022) uses ribs from 17 mm (treble) to 27 mm (bass).

**What this means for your model:**
- Mean level: the bridge drive-point impedance should average about 10³ kg/s on the long bridge and be roughly 3× stiffer on the bass bridge.
- Frequency detail: at any key it should fluctuate ±10–15 dB with frequency, with the peak pattern different from key to key.
- Position detail: it should vary by a few dB along the bridge as string points cross ribs. Upright bass bridges are often built on spacers, or on cantilevers over cut-off corners (Giordano's upright had its bass bridge "elevated off the surface of the soundboard by a spacer board"), so their bass-bridge behaviour is partly decoupled.

**Loudness and spectral evenness of a voiced grand (thin evidence).** I found no verified, published 88-key SPL measurement at fixed hammer velocity for a voiced concert grand. The available evidence:
- **Goebl et al. (2003/2005), measured:** two C4 forte strokes at the same hammer velocity (2.976 and 2.975 m/s) gave 99.32 and 98.87 dB peak SPL, so repeatability is about 0.5 dB. The velocity–SPL relation reportedly "not at all" differed between the five tested keys (C1–G6). This last point comes from a secondary snippet and is unverified.
- **Unverified fragments:** a Petrof/Mistral comparison reports level spreads of 4–8 dB, and spectral-centroid inconsistencies attributed to voicing. Keane (2004) cites centroid differences of up to 30% (mean 12%) between C and F♯ keys.
- **Perceptual anchors (measured):** the JND for piano tone intensity is 0.68–1.22 dBC (Slade et al. 2023). Listeners matched loudness to brightness more than 90% of the time for steps above 4.9 dB SPL, but only 73.8% at 1.73 dB (Goncalves 2014).
- **Practical target:** neighbouring keys within about 1 dB and register trends within a few dB, with the board's frequency-dependent ±10–15 dB structure riding underneath and decorrelated from key to key.

### 3. Real-time methods for per-key board excitation

| Method | Per-key fidelity | Cost (48 kHz, 256 modes) | Failure sound |
|---|---|---|---|
| Single global drive point / one body filter | None | 256 resonators ≈ 1k MAC/sample | Every note through the same comb of board peaks: one "box" colour and the same knock pitch on all keys; inter-key variation sounds sampled-flat |
| Commuted synthesis (body IR as excitation) | Per key if 88 IRs | Cheapest per voice (wavetable) | Linear/time-invariant: restrikes, string nonlinearity and coupling not handled (Bank et al. 2010); per-key IRs multiply memory |
| FIR / partitioned convolution per region | Per region | Bank et al.: 1000–2000 taps at 44.1 kHz for tonality, tens of thousands for the knock | Truncation dulls knock; few regions give a stepwise timbre across the keyboard |
| Common-pole parallel filters, per-region zeros (Zambon 2013; Bank et al. 2010) | Few regions (4 in Zambon) | Shared poles; zeros per region | Four regions are coarse for high-frequency decorrelation |
| FDN/reverb-like board (Bank 2000; Borin et al.) | Statistical only | Low | Only the statistics and overall damping are settable; no real low-mode identity |
| **Per-key mode-shape table, rank-K bus projection (recommended)** | Exact for low modes; decorrelated high modes | ≈256·(3+K) MAC/sample total; ≈K MAC per voice per sample | If K is too small: neighbouring keys share a high-frequency colour, and a scalloped level pattern appears |

**How many drive points.** These estimates are my calculations from the measured f_g values.
- At f_g the half-wavelength equals the mean rib spacing p, so λ(f_g) ≈ 2p ≈ 25 cm for a Steinway D (p = 12.7 cm, f_g = 1355 Hz).
- Bending wavelength scales as f^−1/2: λ ≈ 92 cm at 100 Hz, 54 cm at 300 Hz, 38 cm at 600 Hz and 25 cm at 1.35 kHz.
- Linear interpolation of mode-shape values between drive points spaced d apart loses up to 1−cos(πd/λ) at mid-segment: −3 dB at d = λ/4, −1.25 dB at d = λ/6, −0.7 dB at d = λ/8.
- Keeping interpolation error under about 1.3 dB up to f_g therefore needs d ≈ λ/6 ≈ 4 cm. That is about 30–35 points along a long bridge of about 1.3–1.5 m, plus 4–6 on the bass bridge.
- Below 300 Hz the bridge moves as a rigid body (Chaigne et al.), so even two points per bridge interpolate correctly there.
- **Above f_g, interpolation is the wrong model.** Modes are localised between ribs and on one side of the bridge, so neighbouring keys excite largely different modes. Use per-key (or per-inter-rib-zone) random-sign gains drawn from a localisation model instead of interpolated smooth shapes. A Steinway D has 17 ribs, so the bridge crosses about 16–18 inter-rib zones; this sets the natural number of independent high-frequency "zones".

**Implementation recommendation (rank-K).**
1. Offline: compute Φ (88 keys × 256 modes) from a ribbed orthotropic plate or FEM model with the real bridge curve and rib layout. Use about 31 modes per region (Chaigne et al.) as a sanity check on how many modes a local response needs.
2. Take the SVD Φ ≈ U_K Σ_K V_Kᵀ.
3. At run time, each voice's bridge force is multiplied by its K-element row of U_K and summed into K buses. Each mode's input is then its K-element row of Σ_K V_Kᵀ applied to the buses.
4. Cost with K = 20: about 256·23 ≈ 5.9k MAC/sample, or about 280 M MAC/s. That is a few percent of one AVX2 core, independent of polyphony, compared with 256 MAC per voice per sample for direct projection (16k MAC/sample at 64 voices).
5. Storing the full Φ costs only 88 × 256 × 4 bytes ≈ 90 kB, so memory is not the constraint.
6. The modes below 1.2 kHz can run decimated by 4 to save roughly half the resonator cost (multirate as in Bank's and Välimäki's work).

### 4. Artefacts of a modal board with too few or too lightly damped modes

**Schroeder threshold, translated to the board (my derivation).**
- Schroeder's rule for colourless reverberation requires a mode density d ≥ T60/6.7, with T60 = 6.91/(πfη) ≈ 2.2/(fη).
- Combining the two gives µ = fηn ≥ 0.33. Below a modal overlap of about 1/3, individual modes stand out.
- For η = 2% the minimum density is 0.0165 modes/Hz at 1 kHz (spacing ≤ 60 Hz), 0.0083 at 2 kHz (≤ 120 Hz), 0.0033 at 5 kHz (≤ 300 Hz) and 0.00165 at 10 kHz (≤ 600 Hz).
- Covering 1–10 kHz at µ ≥ 0.33 takes only about 38 modes; µ ≥ 1 takes about 115. The real board's measured µ of 0.6–1 above 1 kHz sits safely above the threshold.
- A caveat: Schroeder's figure was derived for long room reverbs. Abel, Coffin & Spratt's modal reverberator needed about 1000 modes for an excellent match and sounded "metallic" below about 800, but for a room-length T60.

**Artefacts and their causes:**
- **Pitched "tok" and metallic ringing after the hammer.** Caused by sparse modes (µ < 0.3) or light damping (for example η = 0.2% gives T60 ≈ 1.1 s at 1 kHz instead of 0.11 s). The knock acquires identifiable pitches, and repeated notes ring with the same tone.
- **Wolf-like notes.** With µ < 1, string partials landing on isolated board peaks or troughs differ by 10–15 dB. Some notes jump out and others go dull. Real boards have this too, but spread smoothly and decorrelated across keys.
- **Bidirectional-coupling problems.** If the board loads the waveguide terminations, a lightly damped isolated mode near a partial produces split partials, beating and abnormally fast decay. Wogram observed that impedance dips shorten decay, and said good boards show "as few dips as possible."
- **"Plate reverb" or "box" colour.** Occurs when the same 256 modes are excited identically by every key.

**How much density is needed above 1 kHz.** With η ≈ 2%, keep the per-drive-point overlap at µ ≥ 0.5–1. That means about 0.025–0.05 modes/Hz at 1 kHz, about 0.005–0.01 at 5 kHz, and above f_g each key coupling to a partly different set. A budget that follows the physical constant density (0.05–0.1/Hz) up to about 400 Hz and log-uniform spacing above (µ ≈ 1) works out to about 30 + 160 ≈ 190 modes. That leaves about 60 modes to add local overlap in the 1–4 kHz knock band.

### 5. Source ledger: measured values vs model assumptions

| Source | Instrument / method | Key figures | Status |
|---|---|---|---|
| Ege, Boutillon & Rébillat, "Vibroacoustics of the piano soundboard: (Non)linearity and modal properties in the low- and mid-frequency ranges," J. Sound Vib. 332(5):1288–1305 (2013), arXiv:1212.2323 | Atlas upright, 0.91×1.39 m×8 mm, ESPRIT | η 1–3% (mean ≈2%); n → 0.06/Hz; µ 0.3 (150 Hz) → 1 (1 kHz) → 0.6 (3 kHz); nonlinearity ≈ −40 dB at ff | Measured |
| Ege & Boutillon, "Vibrational and acoustical characteristics of the piano soundboard," ICA 2010, arXiv:1212.3068 | Same upright, 300–2500 Hz | n 0.05→0.01/Hz; waveguides above 1.1 kHz | Measured + FEM |
| Ege & Boutillon, "Synthetic description of the piano soundboard mechanical mobility," ISMA 2010, arXiv:1210.5688 | Review + mean-value synthesis | Z ≈ 10³ kg/s (Wogram, Giordano); ±10–15 dB fluctuation; n∞ = 1/19.5, M = 9 kg | Review of measurements + model |
| Boutillon & Ege, "Vibroacoustics of the piano soundboard: Reduced models, mobility synthesis, and acoustical radiation regime," JSV (2013), arXiv:1305.3057 | Reduced models | η ≈ 2% ± 1%; bridge "sees" ribs above ≈3 kHz | Model fitted to measurements |
| Boutillon, Ege & Paulello, "Comparison of the vibroacoustical characteristics of different pianos," arXiv:1210.3948 (2012) | 3 uprights, Steinway B, D | p and f_g table; D has 17 ribs, 9→6 mm panel; grands have higher n and Z_c | Model (no damping prediction) |
| Chaigne, Cotté & Viggiano, "Dynamical properties of piano soundboards," JASA 133(4):2456–2466 (2013), doi:10.1121/1.4794387 | FEM + Pleyel P131 vibrometry | ≈700 modes < 5 kHz; localisation > 1.0–1.2 kHz; bridge rigid < 300 Hz; η = 1.5% fitted | FEM + measured ODS |
| Berthaut, Ichchou & Jézéquel, Applied Acoustics 64(11):1113–1136 (2003) | Upright, modal range | Rib waveguide regime | Measured + numerical |
| Giordano, "Mechanical impedance of a piano soundboard," JASA 103(4):2128–2133 (1998), doi:10.1121/1.421358 | Upright, 50 Hz–10 kHz | ≈1500 kg/s at C4; rib-related fall at ≈700 Hz between ribs vs ≈2.5 kHz on bridge | Measured |
| Wogram, "Acoustical research on pianos, Part I," Das Musikinstrument 24 (1980) | Upright, F♯4 | ≈10³ kg/s, 100–1000 Hz | Measured |
| Conklin, "Design and tone in the mechanoacoustic piano, Part II," JASA 100(2):695–708 (1996), doi:10.1121/1.416233; 1990 KTH lecture | Concert grand | E2 bass-bridge mobility; modes 49/67/89/184 Hz; first mode ≈60 Hz assembled | Measured (values via secondary sources) |
| Chabassier, Chaigne & Joly, "Modeling and simulation of a grand piano," JASA 134(1):648–665 (2013) | Steinway D model | 2400 modes 0–10 kHz | Model |
| Elie, Cotté & Boutillon, Acta Acustica 6:30 (2022), doi:10.1051/aacus/2022024 | FEM Steinway-D-like | −65 to −63 dB mean mobility; bass keys 1–18 ≈10 dB lower | Model |
| Bank, Zambon & Fontana, IEEE TASLP 18(4):809–821 (2010) | Real-time modal piano | FIR 1000–2000 taps for tonality, ≥10⁴ for knock; parallel filters | Implementation |
| Zambon, SMAC 2013 | Common-pole parallel filters | 4 regions, shared poles | Implementation |
| Smith (CCRMA) after Schroeder & Logan (1961) | Reverb theory | 0.15 modes/Hz per second of T60 | Perceptual rule |
| Slade et al., Psychology of Music (2023); Goncalves, LSU (2014) | Piano JND | 0.68–1.22 dBC; brightness 1.73 / 4.9 dB | Measured perception |

### 6. Board size and type

| Parameter | Upright | Smaller/medium grand | Concert grand |
|---|---|---|---|
| Board size | ≈140 cm wide; length from ≈60 cm in small uprights (Ege et al. 2013; Atlas 0.91×1.39 m; P131 1.365×0.96 m vibrating) | intermediate | ≈140 cm wide, length "more than 2 m for some concert grands" (Ege et al. 2013; Steinway D case 274 cm) |
| Panel thickness | 8–9 mm typical | 6–10 mm (Ege et al. 2013 range across pianos) | 9 mm centre → 6 mm rim (Steinway B, D) |
| Ribs / spacing | ≈10–11 ribs; p 11.2–13.2 cm (10–18 cm across pianos, Ege et al. 2013) | Steinway B p 12.2 cm | Steinway D 17 ribs, p 12.7 cm |
| f_g (waveguide limit) | 1184–1589 Hz | 1477 Hz (B) | 1355 Hz (D) |
| Bridges | Treble bridge 3–4 cm high; bass bridge often on a spacer or cantilever, cut-off corners | Bass bridge 2–3 cm higher than treble | Same, with longer bridges |
| First modes | Higher and sparser | — | 49 Hz bare, ≈60–70 Hz assembled |
| Global mode count | ≈700 to 5 kHz (FEM) | — | 2400 to 10 kHz (FEM) |
| Damping | η ≈ 2% | ≈2% (assumed) | ≈2% (assumed) |

**What is most audible, ranked (inference from the data above):**
1. **The low-frequency mode set (50–250 Hz)** and the bass-bridge impedance. Large boards have lower, denser first modes and a stiffer bass coupling, which shape bass fullness, the bass knock and bass sustain.
2. **The overall density and characteristic impedance.** Grands have more of both, so the overlap crossing comes earlier and the impedance is higher, giving longer sustain.
3. **Mid/high statistics (f_g, inter-rib localisation).** These are nearly the same across pianos, so one high-frequency model can serve all board types.

## Recommendations
1. **Damping:** set η = 2% with ±1% per-mode scatter. Never let isolated modes above 300 Hz fall below η ≈ 1%.
2. **Mode allocation:** use physical density below about 400 Hz (about 25–35 modes for a grand), log-uniform spacing at µ ≈ 1 up to 10 kHz (about 160 modes), and the remainder in the 1–4 kHz knock band.
3. **Per-key excitation:** a rank-K SVD of an 88×256 table built from a model with your real rib layout, with K = 16–24. Use smooth shapes below f_g and per-zone random-sign localised gains above f_g.
4. **Validation:** check against the published curves. Mean bridge impedance about 10³ kg/s on the long bridge; ±10–15 dB frequency fluctuation; bass bridge about 10 dB lower mobility; neighbouring keys within about 1 dB loudness.
5. **Board types:** change the low-mode set, the bass-bridge stiffness and the overall impedance first. Keep the high-frequency localisation model shared.

## Caveats
- The measured modal density and damping come mainly from uprights. Grand values are mostly modelled.
- Measured key-by-key bridge-mobility maps and 88-key loudness-evenness data for voiced grands are missing from the literature I could verify. The evenness figures in section 2 come partly from unverified secondary sources.
- The drive-point counts, Schroeder translation and CPU estimates are my own calculations, not published results.
- The modal-reverberator perceptual thresholds were derived for rooms with long T60, not for short-decaying soundboards.
