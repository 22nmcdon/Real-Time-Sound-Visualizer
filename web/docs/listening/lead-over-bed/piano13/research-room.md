# Near-Field Room and Early Reflections for a Physically Informed Grand Piano: Measurements, Models and Validation Targets

The best-supported design is a hybrid. Use about 6 deterministic first-order image taps (floor, ceiling, 2–4 walls), each fed by the piano's directivity sampled in that tap's emission direction, followed by a short decorrelated velvet-noise or small-FDN early tail (20–80 ms). Treat the lid as a change to the per-direction "room send", not as a copy of the direct-path filter. The published evidence is uneven. Perceptual thresholds (D/R, EDT, C80, reflection audibility) and real-time DSP methods are well measured. Measured grand-piano-in-room reflection data by lid state hardly exists. The lid numbers below are therefore anchored to Meyer's directivity work, which I could only reach through excerpts and secondary summaries; everything else is derived from room-acoustic theory and flagged as model.

## TL;DR

- **Distance is mostly the direct-to-reverberant ratio and the early-reflection pattern.** Zahorik (JASA 2002) measured D/R discrimination thresholds of 5–6 dB. Going from a close mic (~0.3 m) to the 4 m audience seat changes D/R by ~20 dB in a studio-sized room, which is 3–4 thresholds. That shift, plus a shorter initial gap, a floor dip that moves to ~400–500 Hz, and lower interaural coherence, is what "4 m" sounds like.
- **Six first-order reflections plus a stochastic tail are enough.** Brinkmann, Gamper, Raghuvanshi & Tashev (AES 148th Convention, Vienna, 2020, Paper 10380) found "the six first-order reflections are sufficient for empty shoebox rooms"; their 27-subject listening study suggested "rendering six early reflections is indiscernible from a fully-rendered" reference. Velvet-noise decorrelators at about 1000 impulses/s, 30 ms long, cost ~34 operations per sample (Alary, Politis & Välimäki, DAFx-17). The whole near-field stage fits well under 1 % of a core at 48 kHz.
- **The lid should change the room send by direction and frequency, separately from the direct sound.**
  - Meyer reports that closing the lid lowers level by only 1–2 dB, and that half-stick barely changes loudness but dulls timbre.
  - Open lid: aim the treble (above ~1 kHz) at the ceiling and the far side wall at the lid's 15–35° elevation.
  - Closed lid: cut the upward and audience-side treble send by ~6–10 dB and keep the floor/underside send unchanged.
  - Lid removed: boost the ceiling send, cut horizontal sends and lose 2–3 dB of bass.

## Key Findings

### 1. What has actually been measured (and what has not)

**Measured, grand piano directivity by lid state (primary or near-primary):**

- **Meyer, *Acoustics and the Performance of Music* (Springer, 5th ed. 2009) and *Akustik und musikalische Aufführungspraxis*.** Section 4.5 of the German edition has sub-sections for open (p.132), closed, half-open and removed lid (p.135), plus statistical-directivity-factor tables (appendix, p.323). The original paper is Meyer, "Die Richtcharakteristiken des Flügels", *Das Musikinstrument* 14 (1965) 1085–1090. I could reach Meyer's piano text only as excerpts quoted in search results, from an unverified German handbook chapter attributed to him:
  - "das Schließen des Deckels senkt ihn um 1 bis 2 dB" (closing the lid lowers the level by 1–2 dB).
  - At half-stick, "ändert sich also kaum die Lautstärke, wohl aber die Klangfarbe in Richtung auf ein undeutlicheres Timbre" (loudness hardly changes, but timbre becomes less distinct).
  - In the main direction (to the player's right), "der statistische Richtfaktor … für Frequenzen bis 250 Hz nur einen Wert von 1,2 (entsprechend 1,5 dB)" (the statistical directivity factor up to 250 Hz is only 1.2, i.e. 1.5 dB).
  - Treat these as Meyer's numbers, quoted secondhand.
- **Sound On Sound, "Recording Real Pianos" (H. Robjohns, 1999).** This is a secondary summary that is uncited but matches Meyer's PTB data:
  - Open lid at full stick (~38°): "at 250Hz the sound level is about 5dB higher behind the piano (to the player's left) compared to the front".
  - Treble shows "strong directivity between 15 and 35 degrees from the horizontal towards the front … Above and below these limits the upper harmonics can be as much as 10dB below the maximum found 'on‑axis'".
  - Half-stick sets "an angle of about 10 degrees but, surprisingly, the radiation pattern is remarkably similar to the condition with the lid fully open … although the maximum amplitude is less … particularly at the higher frequencies".
  - Closed lid: "a stronger lobe appears towards the player (principally through the opening behind the music stand)".
  - Lid removed: "a reduction in energy in the horizontal plane and a marked increase in the vertical plane … pronounced reduction in the low‑frequency components".
- **Brandner, Meyer-Kahlen & Frank, "Directivity pattern measurement of a grand piano for augmented acoustic reality", DAGA 2020 (IEM Graz).**
  - Setup: 22 microphones at 2 m, in a 10.3 × 12 × 4.8 m room with T60 = 700 ms; lid open and lid closed only.
  - Open lid, high frequencies: "mainly radiating upwards and towards the side".
  - Closed lid at 3 kHz: "mainly radiates towards the floor and the 0°-azimuth direction".
  - The floor-ring microphones were corrected by −6 dB and the nadir microphone by −12 dB as boundary mics. That is a reminder that a floor near the source adds up to +6 dB pressure doubling at low frequencies.
- **Bork (PTB), "Grand piano and upright piano: differences in sound and radiation" (Proc. IOA).** Measured with the lid open, ">2 m away from the next wall". It shows a pressure cancellation in the soundboard plane at 100 Hz: the upper and lower faces radiate in anti-phase. I could not retrieve the full text.
- **DPA Microphones, "Piano sound fields and miking implications".** This measured how much *outside* sound reaches microphones *inside* the piano for each lid state: "Closing the lid reduces external sound only above 200 Hz. At low frequencies … a gain of approximately 5 dB". By reciprocity this indicates a closed lid attenuating radiation above ~200 Hz, but it is an isolation measurement, not a directivity measurement.

**Not found in published form:** any measured impulse response or reflection table for a grand piano in a room by listening position and lid state (floor, lid and wall arrivals with delays and levels). I also found nothing on this from Lehmann, Baumann or Tohyama. Bader's group (Plath, Pfeifle, Koehn & Bader) measured soundboards with up to 1289 near-field microphone positions, but that is source characterisation, not room data. **The reflection delays and levels below are therefore computed by image-source geometry and are model, not measurement.**

### 2. Perceptual thresholds that set the required accuracy (measured)

- **D/R discrimination:** Zahorik, "Direct-to-reverberant energy ratio sensitivity", JASA 112(5):2110–2117 (2002): "Over a range of direct-to-reverberant ratios from 0 to 20 dB … these thresholds ranged from 5 to 6 dB". A later JASA study (Larsen, Iyer, Lansing & Feng, "On the minimum audible difference in direct-to-reverberant energy ratio", JASA 124(1):450–461, 2008) found "substantially higher sensitivity to D/R at 0 and 10 dB D/R (2-3 dB) than has been reported previously". **Design implication:** D/R errors under ~2 dB are safe.
- **Single reflections:** Gade, Springer Handbook of Acoustics, Ch. 9:
  - A reflection is inaudible below "about −20 dB and almost independent of the delay".
  - "For delays lower than about 30 ms, this single reflection also causes an unpleasant change in timbre", which is comb filtering.
  - If a reflection is louder than the direct sound with delay under ~50 ms, the image shifts.
  - Vertical-only angle differences cause "a change in timbre or coloration" rather than spaciousness. This matters for floor and ceiling taps.
  - Masking raises the threshold "substantially in the delay range already occupied by other reflections".
- **EDT:** difference limen "about 5%" (Gade). **C80:** a difference limen of ±0.5 dB has been used in one prediction study; ISO 3382-1 usually quotes 1 dB.

### 3. How many reflections are enough (measured, perceptual)

- Brinkmann (TU Berlin), Gamper, Raghuvanshi & Tashev (Microsoft Research), "Towards encoding perceptually salient early reflections for parametric spatial audio rendering", AES 148th Convention, Vienna, 2020, Paper 10380:
  - "the six first-order reflections are sufficient for empty shoebox rooms".
  - Its detector picked "between 1 and 4 (2.6 avg.) first order reflections".
  - It cites "40−118 image sources before the perceptual mixing time".
- "Early-time sound field reconstruction from binaural room impulse responses and perceptual evaluation in auditory augmented reality" (EURASIP JASM 2026, article 44) cites Brinkmann et al. (AES 148, 2020) as showing that "accurately rendering six early reflections with stochastic late reflections produces results perceptually indistinguishable from including all early reflections".
- A METU perceptual-simplification study reduced image-source sets to "only 30% of all early reflections" without degradation.

## Details

### A. Early reflections around a grand: geometry, delays, levels, colour (model)

Default geometry (assumptions):
- Soundboard top ~0.72 m above the floor, underside ~0.65 m.
- Open-lid treble "mouth" ~1.0 m high.
- Seated ear height 1.2 m.
- Player ~0.9–1.0 m horizontally from the soundboard's acoustic centre.
- Audience ear 4 m away on the lid side.
- c = 343 m/s, so 1 m of path = 2.92 ms.
- Levels are spherical spreading only (before absorption and directivity).

| Path | Listener | Ceiling 2.6 m (living room) | Ceiling 3.5 m (studio) | Ceiling 8 m (recital hall) |
|---|---|---|---|---|
| Floor (underside → floor → ear) | Player | +3.0 ms, −6 dB | same | same |
| Floor | Audience 4 m | +1.1 ms, −0.8 dB | same | same |
| Ceiling (lid mouth → ceiling → ear) | Player | +6.2 ms, −9.8 dB | +11.3 ms, −13.6 dB | +37 ms, −22.6 dB |
| Ceiling | Audience 4 m | +2.9 ms, −1.9 dB | +6.5 ms, −3.9 dB | +30 ms, −11.1 dB |

What this means:
- **Floor at the audience** arrives within the ±2.5 ms "direct" window used for D/R and is nearly as loud as the direct sound. It is part of the perceived direct sound and sets timbre, not spaciousness.
- **Floor at the player** is 6 dB down and 3 ms late. In reality it is partly shielded by the keybed and case (assumption: a further −3 to −6 dB above ~1 kHz).
- **Ceiling with the lid open:** the lid lobe (15–35° up) points almost exactly at a 2.6–3.5 m ceiling reflection point for the audience, which lies at ~35–40° elevation. The direct path to a seated listener 4 m away runs at only ~3° elevation, below the lobe, where Meyer/SOS report treble up to 10 dB down. **In low-ceilinged rooms the open-lid treble therefore reaches the audience as strongly via the ceiling as directly.** This is the main way "lid open sends energy up and out" shows up in a small room. In an 8 m recital hall the same energy arrives at ~30 ms and ~11 dB down, which reads as clarity and support rather than colour.
- **Walls:** with the piano 1–2 m from a side wall, the wall reflection to the player arrives at ~5–12 ms and −6 to −10 dB. The player is dominated by sound behind and beside them; the audience sees the walls at 10–25 ms. Hard plaster or glass: α ≈ 0.02–0.05 (flat colour). Curtains and bookshelves: α rising to 0.5+ above 1 kHz, so these taps should be low-passed.
- **Spectral colour per tap:** apply the material's |R| = √(1−α) per octave, plus the directivity of the radiation feeding that tap. Floor and ceiling taps are vertical-plane reflections, so their main audible effect is timbral (Gade). Wall taps provide width.

### B. The floor reflection under a grand

**Size.** Audience: ~−1 dB re direct, 1.1 ms. Player: ~−6 dB, 3 ms, before shielding. The path difference is roughly 2·h_source·h_ear/d, so it shrinks as you move away and the comb moves up in frequency.

**Comb filtering.**
- With an in-phase reflection, notches fall at f = (2k+1)/(2τ): at the audience, τ ≈ 1.1 ms gives **~455, 1364, 2273 Hz…**.
- At low frequencies the underside of the soundboard radiates in anti-phase to the top (Bork; the soundboard-plane cancellation), so a floor reflection of underside radiation flips the pattern: notches at 0, ~900, ~1800 Hz. This is part of why a grand's bass is thin directly in front at low heights.
- Notch depth for amplitude ratio g is 20·log((1+g)/(1−g)). For parquet (g ≈ 0.91 after spreading and α ≈ 0.07) that is ~26 dB peak-to-dip.

**Why real pianos don't sound combed (model reasoning):**
1. **The source is extended.** Across a ~1.5 m soundboard the distance to a 4 m listener varies from ~3.25 to ~4.75 m, so τ varies from ~1.4 to ~1.0 ms and the first notch slides between ~360 and ~520 Hz. Higher notches smear into a gentle ripple. At the player the distance varies from 0.3 to 1.8 m and the comb is fully smeared above a few hundred Hz.
2. **Floors absorb at high frequencies.** Random-incidence α values (standard tables):
   - parquet on concrete: 0.04/0.04/0.07/0.06/0.06/0.07 (125 Hz–4 kHz), so |R| loses ≤0.3 dB;
   - "9mm pile carpet, tufted on felt underlay": 0.08/0.08/0.30/0.60/0.75/0.80, so |R| is −4 dB at 1 kHz, −6 dB at 2 kHz and −7 dB at 4 kHz;
   - a generic thin carpet: 0.01/0.02/0.06/0.15/0.25/0.45, so only −2.6 dB at 4 kHz.
   
   Carpet cuts notch depth at 2 kHz from ~26 dB to ~9 dB. The floor's role at audience geometry (~65° from normal) is only approximated by random-incidence data.
3. **Recommended model:** split the floor tap into 3 sub-taps (bass, mid and treble regions of the board) with delays spread ±0.2 ms at the audience and ±1 ms at the player. Feed them from the underside-radiation bus of the modal soundboard (anti-phase at low frequencies is automatic if the modal model radiates both faces). Then apply a one-pole or shelf floor-material filter. That gives the correct ~455 Hz first dip with naturally filled-in higher notches.

### C. EDT, C50/C80, D/R by position, room and lid (model, with measured anchors)

**Measured anchors:**
- Small practice rooms: T ≈ 0.4–0.5 s design target (Lane & Mikeska, "Study of acoustical requirements for teaching studios and practise rooms in music school buildings", JASA 27(6), 1955, cited at ISMA 2019). Lamberty, as summarised at ISMA 2019, found "59% of music students preferred a 'live' room", meaning 0.8–0.9 s, and an overall preferred value "in the region of 0.7 seconds".
- IEM CUBE studio: T60 0.7 s.
- Chamber-music halls: T 1.5 s, EDT 1.4 s, C80 +3 dB (Gade, Handbook Table).
- Stage support: Gade's optimum ST1 is −11 to −13 dB; the ISO 3382-1 typical range for ST_early is −24 to −8 dB.

**Model:** classical diffuse-field theory with Q = 2 (Meyer's low-frequency factor of 1.2 times floor doubling, rounded). Critical distance r_c = 0.057·√(QV/T). Barron & Lee's revised theory (JASA 1988) lowers reflected energy with distance in halls. Use it for the recital hall if you want ~1 dB more realism.

| Room (V, T) | r_c | Player 1 m: D/R / C50 / C80 / EDT | Audience 4 m: D/R / C50 / C80 / EDT |
|---|---|---|---|
| Living room (52 m³, 0.45 s) | 0.9 m | −1 dB / +9 dB / +13 dB / 0.34 s | −13 dB / +6 dB / +10.5 dB / 0.44 s |
| Studio (170 m³, 0.5 s) | 1.5 m | +3.4 dB / +9 dB / +14 dB / 0.25 s | −8.6 dB / +5.5 dB / +10 dB / 0.47 s |
| Small recital hall (1900 m³, 1.4 s) | 3.0 m | +9.5 dB / +11 dB / +13 dB / ≈0 (direct-dominated) | −2.6 dB / +1.5 dB / +4 dB / 1.1 s |

Model ST_early at a 1 m player position: about −13 dB in the recital hall (inside Gade's optimum), −6 dB in the studio and −2 dB in the living room. That is above the ISO range, which matches the familiar complaint that grands overload small rooms.

**Lid-state deltas (model built on Meyer/SOS/DAGA):**
- Audience on the lid side, open lid: D/R above 1 kHz is +2 to +3 dB versus the omni assumption (higher effective Q).
- Closed lid: audience treble D/R falls 3–5 dB, because the direct treble loses more than the total power, which Meyer puts at only 1–2 dB.
- Player: roughly unchanged when closed (the music-desk lobe compensates). Slightly lower D/R when open, because the lid throws treble away from the player and into the room.

**What makes 4 m sound like 4 m:**
1. D/R about 20 dB lower than a 0.3 m close mic: 3–4 Zahorik thresholds.
2. Reflections compressed in time and level relative to the direct sound (ceiling at ~3–6 ms and only ~2–4 dB down in small rooms).
3. The floor dip near 450 Hz instead of an uncombed near field.
4. Lower interaural coherence of the early field.
5. The piano shrinking from a ~70° wide source at the bench to ~20° at 4 m.

Air absorption over 4 m is negligible, so do **not** fake distance with a strong high-frequency roll-off. The treble loss at 4 m comes from directivity (being below the lid lobe) and absorbing surfaces.

### D. Efficient real-time models

**Recommended architecture, per listening point (player, audience; the close pair gets only the floor tap and a very low diffuse send):**
1. **Floor:** 3 sub-taps as described in B.
2. **First-order image taps:** 5 taps (ceiling, 2 side walls, front wall, back wall). Each has a delay line read, a first-order or biquad material filter, a 1/r gain, and a directional room-send filter taken from the piano's directivity at the emission angle. For binaural output, add ITD (≤0.65 ms) and a broadband ILD/shelf per ear. Recompute only when the room, position or lid changes; no per-sample geometry.
3. **Early diffuse tail (≈15–80 ms):** two independent segmented velvet-noise sequences (one per ear) or a 4–8-line FDN.
   - Alary, Politis & Välimäki (DAFx-17): "a density of a 1000 impulses per second … has been found sufficient for decorrelation". A 30 ms segmented sequence with 4 gain segments costs "34" operations per sample versus "252" for FFT convolution ("87% fewer operations").
   - Karjalainen & Järveläinen (AES 30th Conf., 2007): low-pass-filtered velvet noise (1.5 kHz cut-off) "sounds smoother than Gaussian white noise even with the lowest pulse density they tested, 600 pulses/s" (as summarised by Välimäki et al., *Applied Sciences* 2017).
   - Use 1000–2000 pulses/s with an exponential envelope set to the room's T, followed by a one-pole air/absorption filter.
4. **Hand-off** to the separate hall module at 50–100 ms with complementary fades, so the early-to-late energy split hits the C50/C80 targets in C.

**Cost estimate (model):** ~8 taps × 2 ears × ~7 ops, plus 2 × 34 ops of velvet noise, plus an optional 8-line FDN with a fast Hadamard mix (~60 ops). That is ≈250–350 ops per sample per listening point, or ~15–20 Mops/s at 48 kHz for two listening points: well under 1 % of a modern core.

**Avoiding comb filtering, metallic tone and mono collapse:**
- **Comb:** keep discrete taps above ~−20 dB only where physics puts them (floor, near ceiling). Smear the floor as in B. Diffuse everything below about −15 dB re direct into the velvet tail rather than adding more discrete taps; masking makes them redundant (Gade).
- **Metallic:** "coloration is more pronounced when fewer delay lines are used" (Dal Santo, Prawda, Schlecht & Välimäki, "Optimizing tiny colorless feedback delay networks", EURASIP JASM 2025). Either use ≥8 mutually prime delays with a dense unitary matrix, or optimise a 4-line FDN for a flat modal excitation (Schlecht & Habets' modal-decomposition work). Velvet tails have no recirculation and so no modal ringing, which is their main advantage here.
- **Interaural decorrelation:**
  - Discrete taps get physically correct ITD/ILD per direction; never random decorrelation, which smears transients.
  - The diffuse part gets independent L/R sequences, with low-frequency coherence restored to the binaural diffuse-field target (coherent below ~300 Hz, near zero above ~1 kHz) by sharing the bass band, as in Menzer & Faller's frequency-dependent coherence matching (AES Conv. Paper 7765, 2009).
  - For the spaced-pair output, target sin(kd)/(kd) coherence instead.
- **Mono:** velvet sequences sum to mono without combs because they are random. Discrete taps with ITD produce a mono comb starting at 1/(2·ITD) ≥ 770 Hz. Use the mid-signal tap set in fold-down (consistent with your earlier fold-down work).

### E. How the radiation pattern should feed the room: recommended numbers by lid state

Principle: **each tap samples the directivity at its own emission direction; the diffuse tail is fed by the radiated power (directivity averaged over all directions)**. The lid therefore changes the room send separately from the direct path. The values below are model recommendations, relative to the full-stick room send, anchored as noted.

| Lid state | Total power to diffuse tail | Ceiling / upward tap (>1 kHz) | Audience-side wall tap (>1 kHz) | Player-side / rear taps | Floor / underside | Low end (<250 Hz) |
|---|---|---|---|---|---|---|
| Full stick (~38°) | 0 dB (ref.) | +3 to +6 dB re omni average (lobe 15–35°) | +3 dB | −3 dB at HF | 0 dB | rear +5 dB at 250 Hz (Meyer/SOS) |
| Half-stick (~10°) | −0.5 to −1 dB (Meyer: "kaum" a loudness change) | −2 to −4 dB re full stick | −2 dB | 0 dB | 0 dB | 0 dB |
| Closed | −1 to −2 dB (Meyer) | −6 to −10 dB, plus a low-pass shelf from ~1 kHz | −6 dB | +1 to +2 dB (music-desk lobe) | 0 dB (relatively dominant at 3 kHz: DAGA 2020) | 0 to +1 dB |
| Removed | −1 dB | +3 dB (marked vertical increase) | −3 dB (horizontal reduction) | upper-mids toward the tail +2 dB | 0 dB | −2 to −3 dB ("pronounced reduction", SOS) |

The direct-path filters stay with your existing lid model. These room-send numbers should be checked for consistency with it: the power-average of your directivity should reproduce the "total power" column.

### F. Validation targets you can check numerically

Compute these from the plugin's own impulse responses: an impulse into the hammer/soundboard excitation, or better, the soundboard-radiation buses.

1. **D/R** (direct = ±2.5 ms, includes the audience floor tap): within ±2 dB of the table in C, per room and position. Open-to-closed delta at the audience above 1 kHz: −3 to −5 dB. At the player: within ±1 dB.
2. **C50/C80 (octave bands 500 Hz–2 kHz):** within ±1 dB of the table in C. Recital-hall audience C80 ≈ +3 to +4 dB, consistent with Gade's chamber-hall +3 dB.
3. **EDT:** within 10 % of the table at the audience (EDT at the player is direct-dominated and unstable, so don't fit it). Recital hall: EDT/T ≈ 0.8 at 4 m.
4. **Floor reflection:** audience delay 1.1 ± 0.2 ms; first dip 400–520 Hz; dip depth ≤10 dB with a carpet preset; no 1/3-octave ripple above 2 kHz larger than ±3 dB. Player: no 1/3-octave dip deeper than 4 dB above 300 Hz.
5. **Ceiling tap, audience, lid open, 2.6 m ceiling:** delay ~2.9 ms; 2–4 kHz level within −3 to 0 dB of the direct sound. With the lid closed: ≥6 dB lower.
6. **Model ST_early (20–100 ms re 0–10 ms, 1 m):** recital hall −11 to −15 dB.
7. **Tail quality:** interaural coherence of the 20–80 ms segment ≤0.2 above 1 kHz and ≥0.7 below 200 Hz (binaural). Third-octave spectral standard deviation of the diffuse segment ≤ ~2 dB, and no isolated mode more than ~6 dB above its neighbours (FDN colouration check).
8. **Mono fold-down:** the 1/3-octave magnitude of (L+R)/2 minus the stereo power sum within ±1 dB, 100 Hz–10 kHz.
9. **Lid sanity:** total radiated power closed vs open −1 to −2 dB; half-stick vs open within 1 dB overall with a ≥2 dB treble loss.

## Recommendations

1. Build the floor tap first, from the soundboard's underside radiation, as 3 smeared sub-taps with a floor-material shelf. It matters most for timbre at both seats.
2. Add 5 first-order taps fed by directivity sampled at their emission angles. Don't add second-order taps; push that energy into a 1000–2000 pulses/s velvet tail per ear.
3. Implement the lid as the per-direction room-send table in E, and keep total-power changes within Meyer's 1–2 dB.
4. Offer three room presets (living room, studio, recital hall) defined only by dimensions, T and floor/wall α. Fit only T and the overall reflection gain to the C50/C80 and D/R targets in C.
5. Use JNDs as tolerances: D/R ±2 dB (well under the 5–6 dB threshold), C80 ±1 dB, EDT ±5–10 %.

## Caveats

- **The Meyer lid numbers are secondhand.** I could not access the 2009 book's piano pages or the 1965 paper; the quotes come from search excerpts of a Meyer-attributed handbook chapter and from Sound On Sound's uncited summary. Please verify against Meyer §4.5 and its statistical-directivity tables before freezing the numbers.
- **No measured grand-piano-in-room reflection table exists in what I found.** All delays and levels in A–C are image-source and diffuse-field model results with stated geometry. Classical theory overestimates late energy far from the source in halls (Barron & Lee). EDT and C values near the source are very sensitive to how the direct-sound window is defined.
- **The floor and carpet α values are random-incidence data**, and quality varies between tables (one carpet table even lists 0.50 at 125 Hz). Near-grazing behaviour at the audience seat can differ.
- **Ignore the GitHub simulator assumptions** ("Q = 2" closed lid, an estimated "lid_leak" value) that turned up in searches. Their authors state "no open/shut measurement of one piano was found". The same goes for forum lid claims.
