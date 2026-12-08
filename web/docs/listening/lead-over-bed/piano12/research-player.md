# What the Pianist Hears from a Grand Piano: Checking a 23–25 dB Treble Loss at the Player's Seat

A 23–25 dB loss above 2 kHz at the player's seat, measured against the board's own modal output, is almost certainly too large. The published measurements and the soundboard physics both point to a real but moderate treble deficit at the bench. My estimate is roughly 5–12 dB in the 2–8 kHz bands against an audience seat in front of the open lid. That figure is inferred: no source gives a clean band-by-band measurement of player versus audience. The extra 10–15 dB in your model most likely comes from how the board is represented (a truncated, smooth, global mode set, no rib-localised modes, no high-band path), not from the acoustics at the bench.

## TL;DR

- **The measured evidence is thin but points one way.** The grand puts its player in a radiation minimum (Wogram/PTB). The open lid barely changes the level at the player: about +1 dB in every octave band, measured on a Broadwood replica (Wulfrank 2017). The board radiates efficiently, not by cancellation, above about 1.4–1.5 kHz (Suzuki 1986; Ege & Boutillon). None of this supports a 23–25 dB hole above 2 kHz at the keyboard.
- **I found no published third-octave table comparing the player with the audience for a modern grand.** Bork's (PTB, 1997) pianist's-ear spectra exist only as figures. They show that treble-side excitation reaches the pianist more weakly than bass-side excitation (20 vs 33 dB on an arbitrary scale), and that "upper octaves are much lower for the pianist at the grand piano than at the upright piano". My engineering estimate for player versus audience is about 3–8 dB at 2 kHz, 5–12 dB at 4 kHz and 6–15 dB at 8 kHz.
- **What to do:** treat the player-seat darkening as a per-listener, register-dependent shelf of about 6–10 dB in the 4–8 kHz region, not about 24 dB. Check it against the open BiVib binaural recordings (lid open vs. removed, KEMAR at the bench) and the Plath/Bader anechoic dummy-head dataset. Also fix the board's high band so it doesn't depend on Rayleigh cancellation among a few hundred smooth modes.

## Key Findings

### 1. Measured spectra at the player's position (what exists)

| Source | What was measured | Result relevant to the player | Status |
|---|---|---|---|
| Bork, "Grand piano and upright piano: differences in sound and radiation", Proc. IoA/ISMA 1997 (PTB) | Transfer spectrum to the pianist's ear for bridge excitation at F1, F3, F5; grand lid open, >2 m from walls | "...for the grand this resonance range begins at 20 dB for high notes and ends at 33 dB" (arbitrary scale, ~100 Hz region); levels "during play in the upper octaves are much lower for the pianist at the grand piano than at the upright piano" | Measured, graphical only; no player-vs-audience dB in text |
| Wogram (PTB) & Mori, "Is A Grand Piano Always Better Than An Upright Piano?", paper 3aMU5, 146th ASA Meeting, 2003 | Binaural head recordings at the players' ears, grand vs upright | "the player is located in a sound maximum when playing an upright piano and in a sound minimum in case of a grand piano" | Measured, qualitative |
| Wulfrank, "The Acoustics of Beethoven's Hearing Machine", 2017 (Broadwood replica) | Leq in octave bands, B&K meter 30 cm behind pianist's head, real playing | "With the original lid projecting sideways, the sound near the pianist is approximately 1 dB stronger than without the lid across the entire frequency range"; a backward-projecting split lid gives "a 4 dB boost... in the 4000 Hz band"; box up to 7 dB, horn up to 10 dB | Measured; historical instrument |
| Brandner, Meyer-Kahlen & Frank, DAGA 2020 (IEM Graz) | 22-mic, 2 m radius array around a grand, lid open/closed, A0–C8 | Open lid: "For higher frequencies the sound is mainly radiating upwards and towards the side of the grand piano" (3 kHz); closed lid: "mainly radiates towards the floor and the 0°-azimuth direction" (away from keyboard) | Measured, plots only, 25 dB display range |
| Bork, Marshall & Meyer, Acustica 81 (1995) | 3-D radiation of attack ("impact") noise, 2 m Bösendorfer | As summarised by Goebl, Bresin & Galembo (JASA 2005): "increased noise levels were found horizontally towards the pianist and in the opposite direction... and vertically towards the ceiling" | Measured; supports "player hears more hammer/thump" |
| Hugh Robjohns, "Recording Real Pianos", Sound On Sound (secondary, drawing on Meyer) | Directivity summary | Upper registers have "a strong directivity between 15 and 35 degrees from the horizontal towards the front"; outside it "upper harmonics can be as much as 10dB below the maximum" | Secondary, not primary measurement |

**Estimated band differences (my synthesis, not measured).** Basis: the off-lobe drop of about 10 dB (Meyer via SOS), the lid's roughly 1 dB effect at the player (Wulfrank), the HF lobe pointing upward and toward the lid side (Brandner), and diffraction shadowing by the music desk and keyframe:

| Band (centre) | Player vs audience in front of open lid | Player vs close mics over strings | Register note |
|---|---|---|---|
| 1 kHz | 0 to −5 dB | −3 to −8 dB | Small; board radiation broad near coincidence |
| 2 kHz | −3 to −8 dB | −5 to −10 dB | Board becomes supersonic (~1.3–1.8 kHz) |
| 4 kHz | −5 to −12 dB | −8 to −14 dB | Treble notes lose most (energy enters near keyboard end but radiates upward/lid side) |
| 8 kHz | −6 to −15 dB | −10 to −18 dB | Attack noise toward the pianist partly fills this in |

Treat these as a plausibility window for your validation, not as data.

### 2. Why the player hears less treble (attribution, mostly estimated)

- **Lid.** Measured effect at the player is small: about 1 dB more level across all bands with the lid open (Wulfrank). On the evidence, the lid mainly adds treble for the audience rather than taking it from the player. An open lid also screens the upper hemisphere: "The timbre from directly above the piano is relatively dull due to the HF screening caused by the lid" (SOS). *Estimated share of the player-vs-audience difference: about 3–6 dB, almost entirely an audience gain.*
- **Music desk, fallboard, keyframe and case.** No direct measurement found. Geometrically, the pianist's ears sit at a shallow elevation above the board at its narrow end, and the desk and action block the line of sight to the nearest part of the board. At 4 kHz (λ ≈ 8.6 cm) a 20–30 cm desk spans several wavelengths, so thin-barrier diffraction predicts several dB of shadowing. A technician's practice is consistent with this path: placing material "under the music rack to extend beyond the rack 1.5' or so... cuts down on action noise and the attack impact" (PTG forum, J. Page). *Estimate: 3–8 dB above 2 kHz. Likely the largest single player-side factor.*
- **Board HF directivity.** Above coincidence the board radiates mainly toward its normal: "the strongest high frequency sound radiation from the soundboard takes place in directions which are approximately normal to the plane of the soundboard" (Steinway patent US4211142). Rib-induced localisation broadens rather than sharpens this: "localization tends to broaden the cone of directivity and to reduce the number of lobes" (Chaigne, Cotté et al., JASA 133, 2013). *Estimate: 2–6 dB at the ears' shallow elevation.*
- **Distance and position at the keyboard end.** These matter mostly at low frequency. Bork's 13 dB spread (20 vs 33 dB) is for the ~100 Hz region. In the treble, the near-field path is short (treble bridge close to the keyboard), so distance alone is a small effect.

### 3. Directivity of the soundboard itself above 1–2 kHz

- **Radiation regime.** Suzuki (JASA 80, 1986) found the radiation efficiency of a 6-ft grand board "very low below 80 Hz, fair in the frequency range of 100 Hz to 1 kHz, and high above 1.4 kHz". Ege, Boutillon & David: "The critical frequency of radiation of the plate is ≈1500 Hz". Above about 1.1 kHz "the soundboard behaves as a set of waveguides defined by the ribs", with mode antinodes "localised between the ribs". Ege & Boutillon also note that the ribbing "considerably extends the subsonic regime" and that a homogeneous-equivalent board "would have ceased at fc ≈1.8 kHz".
- **Sound per unit board velocity.** Giordano (JASA 104, 1998): p/v is "largest at frequencies of order ∼1 kHz, and falls off below a few hundred Hz and above ∼5 kHz". This is a gradual decline, not a 25 dB collapse at 2 kHz.
- **Where the treble goes.** Upward, and with the lid open toward the open side. Brandner et al. (2020): above 1 kHz radiation is "slightly more focused towards the 0°-azimuth direction... the opposite side to the fingerboard", and at 3 kHz it goes "mainly... upwards and towards the side". Bader, Pfeifle & Plath (Univ. Hamburg, ASA meeting abstract, October 2014): "Lower frequencies are radiated stronger on the larger side of the soundboard wing shape, while higher frequencies are radiated stronger on the smaller side." (The smaller side is the treble/bentside region toward the tail.) So the answer to "upward or toward the bentside" is mainly upward, with a bias toward the bentside/lid opening. Lobe sharpness: about 10 dB off-lobe (secondary).

### 4. Lid open, at the player

The only measurement I found at the player position is Wulfrank's: about +1 dB in all octave bands, original lid open versus removed. That was on a Broadwood replica, measured 30 cm behind the head. For a modern grand, expect a small change of the same order: a dB or two, possibly a little more HF from lid-edge diffraction and room return. BiVib contains exactly the recordings needed to measure this on a modern grand (lid closed, open and removed, KEMAR at the bench). **Implication for your model: if switching the lid changes the player's treble by more than about 3 dB, the lid model is suspect.**

### 5. What pianists and technicians report

- Shao, Williamon & Waddell, "Playing to the room", Frontiers in Psychology 17 (2026), a qualitative study of RCM pianists. It describes "a learned translation between bench-side sound and hall-side result". Pianists rely on listeners "sitting farther back" to report the hall sound, and say a piano "could seem brighter, duller, fuller, thinner". There is no quantitative timbre comparison.
- Beghin (via Wulfrank) expressed "enthusiasm for the augmented clarity of the Broadwood's treble" when treble was reflected back to him. Fragments were up to six seconds shorter with the split lid: "amplification of only the high frequencies... invites the pianist to play faster." Treble at the bench measurably changes playing.
- Forum and anecdotal accounts (low weight): with the lid closed "the very cutting high frequencies don't hit the ears of the player" (Piano World); a recording engineer in Mix magazine's 1997 "Recording Piano" roundtable said the sound "actually focuses about ten or 12 feet in front" of the lid side.
- Bork/Meyer: the open-lid grand has "frequencies and deep gaps of which the pianist is not aware" in the lid direction. This is consistent with player and audience hearing different spectra, and with the player hearing relatively more attack noise.

### 6. Datasets

| Dataset | Player position | Audience/other position | Use for this check |
|---|---|---|---|
| BiVib (Papetti, Avanzini, Fontana, DAFx-18; Zenodo 10.5281/zenodo.1213210 and later versions), CC BY-NC-SA 4.0 | KEMAR 45BM "at the height and distance of an average pianist"; Yamaha Disklavier grand DC3 M4; 88 keys × 10 velocities; 24-bit/96 kHz | None; lid closed/open/removed | Lid effect at player by register; HF balance at the bench (room ~6×4 m included) |
| Plath/Bader et al., "Influence of Playing on the Tonal Characteristics of a Concert Piano" (ISMA 2019; Zenodo 3271370) | HSU 3.2 dummy head "in player position in an anechoic chamber", concert grand | None | Anechoic player-position spectra per note: the best reference for absolute treble at the bench |
| Fontana et al. piano localization dataset (Zenodo 10.5281/zenodo.11654054) | Upright, listener ~82 cm from panel | None | Context only |
| Brandner et al. 2020 (IEM) | Not public as far as I found | 22 directions, 2 m, lid open/closed | Directivity reference if obtainable from authors |

I found no public dataset that records the same grand at both the bench and an audience seat. The TU Berlin/Ackermann et al. database (41 instruments, JAES 2024) was not confirmed to include a grand piano. I did not verify MAPS, SMD or MAESTRO for player-position recordings; none is documented as binaural (BiVib's authors note MAPS is not).

### 7. How synthesizers handle the player's perspective, and the cheapest adequate representation

- **Pianoteq (Modartt)** computes the field at each virtual microphone from a soundboard radiation model: "The acoustic pressure and pressure gradient are measured where you place the microphone". "The Binaural mode involves physical modelling of a dummy head". Lid position is part of the radiation model. Its "Player" presets are mic pairs near the player's head, distinct from the binaural head.
- **Brandner et al.** represented a measured grand directivity with 3rd-order spherical harmonics and 512-tap minimum-phase filters. Minimum-phase modelling added negligible error, and 3rd order was perceptually sufficient for coincident source and receiver.
- **Cheapest representation that keeps the difference** (my recommendation): keep the board → mic computation shared, then apply per listener, per register bus (3–4 buses: bass/tenor/mid/treble) a 2–3 biquad minimum-phase correction. That means one high shelf (about −4 to −10 dB above 3–4 kHz at the player, register-dependent) plus one peaking term. For the player, add a short attack-noise path from hammer and action that is not shadowed by the desk. This costs a few dozen multiply-adds per sample per listener, well inside your shared budget. Binaural head filtering (if used) belongs after the mix, once per listener.

## Details: Is 23–25 dB plausible?

**Verdict: too large, by roughly 10–15 dB.** The reasons, in order of likely importance:

1. **Mode-set truncation.** 256 modes on a concert-grand board probably cover only the low few kHz. Above the last mode, "radiation" in a Rayleigh integral comes only from off-resonant tails of low-order, spatially smooth modes. These cancel strongly at any oblique angle, so the integral produces a steep, artificial HF roll-off. That roll-off would be largest exactly where the geometry is most oblique: at the player. An open GitHub issue on another physical piano model reports the same symptom: string partials and attack "reach the microphones only through soundboard modes up to 2.4 kHz, so the instrument sounds muffled". It proposes a statistical high-frequency board path.
2. **Missing rib-localised modes.** Real boards above about 1.1 kHz vibrate in inter-rib strips. These are narrow, high-wavenumber-along-strip and broad-across-strip patterns, which "broaden the cone of directivity". Smooth global mode shapes give narrower lobes and deeper nulls than the real board.
3. **Radiation regime.** Above the board's coincidence frequency (about 1.3–1.8 kHz) radiation is supersonic and efficient. A correct velocity field should not cancel by 20+ dB toward a listener 1–2 m away at moderate elevation. A large loss there indicates the modelled velocity field is too smooth (subsonic), not that the listener is shadowed.
4. **Missing non-board paths.** Hammer/action noise radiates toward the pianist (Bork et al. 1995). Direct string radiation is negligible, but action and case radiation are not, especially at the bench.

**What the remaining real effect looks like:** desk and case shadowing plus the upward lobe probably give 5–12 dB at 4–8 kHz versus the audience in front of the open lid, larger for treble notes, with the lid itself contributing about 1 dB at the player.

## Recommendations

1. **Diagnose the model before tuning it.** Compute radiated power and the on-axis (above-board) response from your 256-mode Rayleigh integral. If on-axis HF is also low, the problem is the board, not the player's geometry.
2. **Add a high-band board path** above the top mode: a diffuse/statistical radiator with a measured radiation efficiency of about 1 above about 1.5 kHz, and directivity broadened per Chaigne et al. Add a contact-force-driven attack-noise source routed preferentially to the player.
3. **Add player-specific occlusion explicitly:** a desk/keyframe shadow shelf, register-dependent, about −3 to −8 dB above 2 kHz. Don't let it emerge from cancellation.
4. **Validate against data:** BiVib lid open vs removed (target: about 1–2 dB change at the player), Plath/Bader anechoic player-position spectra for absolute balance, and a target player-vs-audience difference of about 5–12 dB at 4 kHz.
5. **Use the cheap representation:** register-bus, per-listener minimum-phase shelves (2–3 biquads), plus binaural HRTF after the mix.

## Caveats

- I found no primary third-octave comparison of player and audience for a modern grand. The band tables are labelled estimates. Meyer's book chapter and the full Bork PDF (graphs) could not be read, and may contain the numbers needed to tighten these ranges.
- Wulfrank's lid result comes from a historical Broadwood replica with a sound-level meter behind the head, not a modern concert grand with a dummy head.
- The Bork 20/33 dB figures are on an arbitrary scale at about 100 Hz. They compare registers and instruments, not positions.
- The SOS 10 dB figure is a secondary summary of Meyer, and forum statements are anecdotal.
- Brandner et al.'s directivity was measured in a 700 ms room with 22 microphones and a 3rd-order truncation, so fine lobe structure is not resolved.
