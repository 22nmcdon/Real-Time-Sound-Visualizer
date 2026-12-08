# What a Grand Piano Lid Really Does: Measurements, Estimates and a Cheap Model

Your lid sounds like a level control because you model it only as reflections. The measurements show two other effects. Closing the lid takes away mainly the upper face's radiation above about 200 Hz while the soundboard's underside keeps radiating, so the overall level barely drops. It also turns the space above the board into a leaky resonant box that adds low-frequency build-up and a "boxy" tail. Opening the lid creates a strong, frequency-dependent beam with a sharp shadow. None of this is a broadband gain. Published numbers are thin: I found no peer-reviewed open/closed third-octave table, no measured cavity-mode frequencies and no measured decay-time change. So the specific values below are labelled either **measured** or **estimate** (my physics-based calculation).

## TL;DR

- **Measured:** closing the lid changes timbre and direction far more than level. Sound On Sound's summary of Jürgen Meyer says the overall level "decreases slightly" and high frequencies are lost. A DPA array measurement found the closed case passes only about 10 dB less sound above 200 Hz and nothing less (even about +5 dB) below it. The IEM Graz directivity measurement found open and closed patterns similar at 500 Hz and 1 kHz but different at 3 kHz.
- **The resonance you are missing:** with the lid shut, the upper face of the board drives a thin, leaky air cavity, not free air. Its modes should sit around 70–300 Hz (along and across the case) and about 600–950 Hz (board-to-lid height). These frequencies are estimates; nobody has published measured values. A small IIR resonator bank on the shared "top-face" path, plus a gap-leak low-pass, gives the "boxy, muffled" decay that delays and filters cannot.
- **Open lid:** it is a rigid, finite reflector below about 1.5 kHz. Treat it as an image source arriving about 2 ms after the direct sound at nearly equal level for an audience seat. Its effect starts above roughly 130 Hz (diffraction limit), and its shadow edge narrows from about 40° wide at 500 Hz to about 10° at 8 kHz. Above about 1.7 kHz one operational measurement of a Bösendorfer found the lid's own vibration to be the largest contributor. Everything fits in the shared stage at well under 1% of a core.

## Key Findings

1. **Level is the smallest effect.** Sound On Sound (Hugh Robjohns, "Recording Real Pianos", May 1999, paraphrasing Meyer's lid measurements) says that with the lid closed "the sound becomes duller as the high frequencies can not radiate as effectively, and the overall level decreases slightly". German recording practice agrees ("der Schallpegel bei geschlossenem Flügeldeckel kaum geringer… lediglich der Obertonanteil gemindert", proaudio.de). So do pianists: one says a grand "mit geschlossenem Deckel… praktisch nicht leiser wird, aber dafür seine Klangfarbe merklich verändert" (clavio.de forum).
2. **The closed lid is a leaky, frequency-selective barrier, not a gain.** DPA's Eddy Bøgh Brixen measured sound passing between a microphone inside the case and the outside, with the lid on short stick, long stick, removed and closed. "Closing the lid reduces external sound only above 200 Hz", and "at low frequencies, you may unfortunately experience a gain of approximately 5 dB". DPA's companion page puts closed-lid isolation "in the range of 10 dB, often with no attenuation at low frequencies due to resonances inside the cabinet." By reciprocity, the same transfer applies to the board's upper-face sound getting out.
3. **Open, short-stick and removed differ mainly in direction.** In the treble, Meyer's data (via Sound On Sound) show a lobe "between 15 and 35 degrees from the horizontal towards the front", only "about 10 degrees wide for the highest frequencies". Outside it, upper harmonics are "as much as 10dB below the maximum". The short stick (about 10°) is "remarkably similar" to full stick but weaker, "particularly at the higher frequencies". Removing the lid sends energy upward and makes the sound "thinner" with "a pronounced reduction in the low‑frequency components".
4. **At low frequencies the lid acts as a baffle.** At 250 Hz the level is "about 5dB higher behind the piano… compared to the front" with the lid open, which Meyer attributes to lid interference with out-of-phase radiation from the two ends of the board. A 1980 US patent (4,211,142, "Sound reflector for grand pianos", issued to Harold Conklin) notes that the open lid "serves to reduce part of this cancellation" between the board's upper and lower faces. That is why removing the lid thins the bass.
5. **The lid vibrates, but matters only in the high treble.** Tan, Chaigne and Acri (Applied Acoustics 140, 2018) analysed a Bösendorfer 280VC-9 by operational transfer path analysis. The soundboard dominated "except for the highest frequency range (⩾1661.2 Hz)", where "the lid contributes the most". Keane (Acoustics 2006, Auckland) measured case panels radiating "at least 20 dB lower than the radiation from the soundboard", with more than 90% of incident sound reflected by a normal lid. These two results conflict; they are reconciled under Details §3.
6. **No published measurement isolates decay change or cavity modes.** I looked specifically for both and found none (Details §2). Treat any numbers here as design estimates to tune by ear, or derive them yourself from the open BIVIB recordings (closed, open and removed lid at the pianist's ears).

## Details

### 1. Measured spectral and level differences by position

**What exists (measured):**

- **Brandner, Meyer-Kahlen & Frank, "Directivity pattern measurement of a grand piano for augmented acoustic reality", DAGA 2020 (IEM Graz).**
  - Setup: 22 microphones on a 2 m sphere around a grand, single notes A0 to C8, lid open and closed, in a room with T60 = 700 ms.
  - Result: "At 500 Hz and 1 kHz the patterns resemble the results… with the open lid. The largest differences occur for higher frequencies… where the sound of the grand piano mainly radiates towards the floor and the 0°-azimuth direction."
  - They modelled directivity with 512-tap minimum-phase filters and 3rd-order spherical harmonics. Users "can hear clear differences between the closed lid and the open lid condition."
  - No dB difference table is published. The 3–4.8 dB figures in the paper are fitting errors, not lid effects.
- **Meyer, *Acoustics and the Performance of Music* (Springer, 5th ed. 2009).** This is the canonical source. The German edition's contents list separate sections for lid open, closed, half-open and removed (4.5.1–4.5.4). The polar figures there are the closest thing to band-level data per lid position. I could not access the figures, so the numbers above come through Sound On Sound's paraphrase.
- **DPA/Brixen array.** Measured 60 cm from the bentside ("arch"), in front of the lid opening, with 12 cm, 28 cm and 80 cm sticks. Levels were 80, 79 and 78 dB in one set and 82, 82 and 81 dB in another. Brixen: "the variance of the SPL with respect to stick length appears smaller than one would expect." The closed-versus-open transfer curves are as in Key Finding 2.

**Synthesis by position (measured where marked, otherwise estimate):**

| Position | Open (full stick) → closed | Open → short stick | Open → removed |
|---|---|---|---|
| Audience, in front of lid | Treble partials lose the lid beam: up to ~10 dB above ~2 kHz (measured lobe depth, Meyer via SOS). Mid band small change. Bass roughly unchanged or slightly up (estimate) | Similar pattern, a few dB weaker in the treble (measured qualitatively; dB estimate 2–4 dB) | Horizontal energy falls, duller and thinner, less LF (measured qualitatively) |
| Player's seat | Little level loss. A "stronger lobe appears towards the player (principally through the opening behind the music stand)" (measured, Meyer via SOS). Timbre duller, boxier | Pianists report the lowered lid focusing sound back at them | More direct upward HF reaching the player (estimate) |
| Behind/bass side (lid shadow) | Shadow disappears. HF here changes least or even rises slightly (estimate). At 250 Hz the open-lid "behind louder by ~5 dB" anomaly goes away (estimate from the measured anomaly) | Shadow persists | No shadow; level here rises (estimate) |
| Above the piano | Closed lid blocks the upper face: ~10 dB loss above 200 Hz (DPA, measured as isolation) | — | Strong increase (measured qualitatively) |

**Register dependence (measured qualitatively, Meyer via SOS):** "The upper registers of the instrument are much more strongly affected by the lid." Bass notes radiate largely symmetrically. Their audible spectrum, though, is carried by partials in the 200 Hz–2 kHz range, so bass notes lose "clarity" while treble notes lose brilliance. That matches a technician's report that with the lid closed "you lose upper overtones in both the tenor and treble… and the bass loses clarity" (Piano World forum).

### 2. Resonance, decay and the closed-lid cavity

**Measured:**
- DPA: "no attenuation at low frequencies due to resonances inside the cabinet", plus a measured low-frequency gain of about 5 dB with the lid closed. This is direct evidence of low-frequency cavity build-up, from a non-peer-reviewed industry source.
- Engineering practice: microphones under a closed lid need "heavy EQ… to remove the boxiness" (SOS, 1999). Sound On Sound's later guide says "the closed box attenuates high frequencies more than low frequencies, so you get quite a muffled sound", and that removing the lid "changes the resonant qualities of the instrument and often results in a reduction in the sound's low-end weight."
- Anecdote: a Piano World thread titled "Two notes sound shrill only when the lid is closed" suggests note-specific colouring, but nothing in it was measured.
- Decay/T60 versus lid position: **no quantitative source found.** The BIVIB recordings (Papetti, Avanzini & Fontana, DAFx-18, 2018) captured every key at 10 velocities, lid closed, open and removed, at a dummy head in the pianist's seat, with notes "so as to cover their full decay". They are the best raw material for measuring this yourself.

**Estimates (physics, to tune by ear):**
- **Geometry.** Board-to-closed-lid height h ≈ 0.18–0.28 m. Inside length 1.6–2.6 m and width about 1.45 m, depending on model.
- **Lateral cavity modes.** Pressure-release-free walls give c/2L ≈ 65–105 Hz along the case and c/2W ≈ 118 Hz across, with their overtones and cross modes through about 300 Hz. Below the height mode the cavity behaves as a 2-D waveguide, so lateral modes dominate.
- **Height mode.** c/2h ≈ 610–950 Hz. The iron plate, strings and dampers break up the cavity, so expect broadened, merged peaks rather than sharp lines.
- **Sharpness.** Leakage through the gaps at the music desk and front flap, and along the rim joint, plus absorption by felt and the action, should keep Q around 5–15. At Q = 10, a 150 Hz mode decays with τ = Q/(πf) ≈ 21 ms (T60 ≈ 150 ms) and an 800 Hz mode with T60 ≈ 27 ms. Tails of that length after each attack are what ears call "boxy". A delay-and-filter reflection cannot produce them.
- **Loading of the board.** The trapped air adds a stiffness ρc²S²/V to modes that displace net volume. With board area S ≈ 1.5–2 m² and V ≈ S·h, this is comparable to the modal stiffness of the lowest board modes for a sealed box. The real box leaks, so expect small upward shifts (a few per cent at most) in the first few odd-odd board modes. Radiation damping from the upper half-space is replaced by a reactive, partly absorptive cavity load. The net effect on treble decay could go either way, and no one has measured it. Chaigne's CCRMA notes (STAN-M-119, 2004) show for the guitar that coupling to the cavity is "the main perturbation effect" on frequencies and damping, which supports modelling it, not ignoring it.
- **Bottom line for decay.** Most of what is heard as changed "sustain" with the lid closed is probably spectral (the bright partials that carry the perceived tail are filtered out) plus the cavity's own short tail. A large change in board damping is less likely. This is a hypothesis.

### 3. The lid as a vibrating panel

**Measured:**
- Tan, Chaigne & Acri (2018), Bösendorfer 280VC-9: soundboard dominant below 1661.2 Hz; lid the largest contributor above it. Tan's thesis summary adds that the iron frame and lid "also play a significant role, especially at high frequencies."
- Keane (2006): case panels driven at their operational levels radiated at least 20 dB below the soundboard, and "more than 90% of the incident sound is reflected with a normal lid."

**Reconciliation (estimate):** both can be true.
- Bösendorfer says it uses "more than 80% of spruce tone wood building our instruments, more than any other manufacturer", including a spruce core in the rim, which is unusual.
- In the top octaves the soundboard itself radiates weakly, because ribs confine its vibration above about 1 kHz.
- A lid about 2 cm thick has a coincidence frequency of roughly 0.8–1.2 kHz. Above it, even small lid vibration radiates efficiently. This is my plate-theory estimate, using orthotropic plywood-like stiffness.
- Lid mass is 21–65 lb (about 10–30 kg) over about 3–4 m², per a lid-support patent (US 7,999,163). That gives 3–8 kg/m², hence a mass-law transmission of about 10–25 dB from 100 Hz to 1 kHz. Gaps dominate in practice, consistent with DPA's ~10 dB.

**For modelling:** below ~1.5 kHz the open lid is acoustically a rigid reflector. Above it, add a small, partly decorrelated high-frequency component radiated from the lid surface. When closed, the lid's vibration is the transmission path for upper-face high frequencies (mass law), together with gap leakage.

### 4. Directivity, timing, comb filtering

**Measured (Meyer via SOS):**
- Full stick ≈ 35–38°. *Classical Recording: A Practical Guide in the Decca Tradition* (Routledge, Chapter 5 "The Piano") gives "about 35°", with the short stick "about an eighth of the length of the full stick".
- Mid-range projection runs "between horizontal and 55 degrees up". Treble runs 15–35° up, with lobes about 10° wide.
- In the horizontal plane the main lobe points straight forward, with a second lobe "about 30 degrees towards the bottom end".
- "The timbre from directly above the piano is relatively dull due to the HF screening caused by the lid."

**Estimates (image-source geometry, rigid finite lid):**
- **Audience seat** 6 m out, ear 1.2 m high, lid at 36°. The image of the board centre lies about 0.6 m behind the lid plane. Extra path ≈ 0.7 m (**≈ 2.1 ms**), spreading loss ≈ −1 dB, so the reflection arrives at nearly the same level as the direct sound. For points across the 1.5 m-wide board the path difference ranges from about 0.3 to 1.2 m (1–3.5 ms).
- **Treble at that seat.** The rim shadows the board's direct path for frequencies whose wavelength is short compared with the rim height. Above about 1–2 kHz the lid path therefore dominates rather than interfering. Comb interaction is strongest from 200 Hz to 1 kHz.
- **Low-frequency limit of the reflection.** Rindel's diffraction formula, f_g = c·d*/(2(a·cosθ)²) with d* = 2r₁r₂/(r₁+r₂), gives f_g ≈ 130 Hz for a 1.5 m lid at these distances. Below that, the reflection falls about 6 dB per octave.
- **Shadow edge** (half-plane, source about 0.8 m from the lid edge). The transition is about √(λ/2r) wide: roughly 38° at 500 Hz, 19° at 2 kHz and 9° at 8 kHz, with −6 dB at the geometric boundary. That agrees with Meyer's measured 10° treble lobes.
- **Player's seat.** The lid reflects away from the player, so the open lid contributes little early energy here. A short stick at about 10° makes a wedge 0.2–0.45 m high, and multiple reflections between board and lid give a weak flutter around c/2d ≈ 0.4–0.9 kHz.

**Is the comb audible? (opinion and practice, not tested):**
- At far seats, the delays vary across the distributed board and room reflections fill in the notches, so the comb is smeared into a colouration.
- Close microphones are different. The same Routledge Decca-tradition guide warns that when microphones move in, "the lid reflections can combine with the direct radiation… to produce a muddy sound with a perceptible loss of clarity", and calls the lid "a lens that focusses the sound at this distance".
- Expect audibility mainly for virtual microphones within about 2 m.

### 5. What players and listeners report

No controlled listening test of lid positions turned up. Brandner et al.'s informal note ("clear differences") is the only research statement. Reported descriptions, and the acoustic change each matches:

- **"Muffled, dull, muted" when closed** → the upper-face path is low-passed (about 10 dB above 200 Hz) and the treble beam is lost (Meyer: "duller").
- **"Boxy, closed-in"** → short cavity tails at 70–300 Hz and around 700–900 Hz, and the low-frequency build-up of about +5 dB (DPA). Engineers EQ the 2–6 kHz region to undo the "closed‑in" sound (SOS).
- **"Not quieter, but a different colour"** → the board's underside still radiates at full strength; only the upper face is filtered.
- **"More intimate / sound comes at me"** when closed or on short stick → the lobe toward the player through the music-desk opening (Meyer), and a short-stick wedge directing energy back toward the keyboard. Concert pianist Jon Nakamatsu, trying a Bösendorfer 225, found that "with the lid partly down, the sound was focusing toward him too much and overwhelming him, and the lid fully up was much better" (as relayed on the Piano World forum).
- **"Thinner bass" with lid removed** → loss of the lid's baffle effect against upper/lower-face cancellation (Meyer via SOS; US patent 4,211,142).
- **Short stick "slightly duller projection, without the full brilliance"** → the same beam shape at lower treble amplitude.

### 6. How others model the lid, and what is cheapest

**Practice:**
- **Pianoteq (Modartt).** The manual places lid position in the microphone panel "because it is part of the acoustic radiation model and thus directly influences the sound waves captured by the microphones." A user expected the lid to affect "the tonal balance… [and] the parameters of the cavity resonance." Modartt's Philippe Guillaume replied: "This is exactly what we tried to do". He said the lid model "is independent from the room reverberation, but… coupled to the previous resonances models." A lid-off option arrived with Pianoteq 7.3.0 on 7 April 2021 ("Piano lid removal now possible (double click on lid)"). Modartt has published no equations.
- **Chabassier, Chaigne & Joly** (INRIA RR-8181; JASA 2013). Their time-domain model treats "rim, keybed, lid, iron frame" as "perfectly rigid" and radiates around the rigid rim. I could not confirm lid-position results in their published papers.
- **Casio** "Lid Simulator": the Privia PX-870 and AP-470 user guides list "Lid closed", "Lid partially open", "Lid fully open" and "Lid removed". Its implementation is undisclosed.
- **Brandner et al. (IEM).** They switch per-direction 512-tap minimum-phase directivity filters between lid states. This is cheap and measured, but contains no resonance.

**The cheapest model that keeps the resonance change (recommended):**

1. **Split the board's radiation into an upper-face and a lower-face output** (opposite sign) in the shared modal stage. Your radiation weighting already computes per-mode coupling, so this is one extra accumulator per mode: about 256 MACs per sample. Every lid effect then acts only on the upper face, which reproduces "same level, different colour."
2. **Open lid, per virtual microphone, shared:**
   - One image source per mic (delay plus a high-pass at about 130 Hz with 6 dB/octave below, from Rindel).
   - A one-pole "edge" low-pass whose cutoff depends on how far the mic sits from the shadow boundary (≈38°/19°/9° transition at 0.5/2/8 kHz).
   - Use 2–3 image taps spread across the board width (1–3.5 ms) instead of one, so the comb smears as it does in reality.
   - Add a high-shelf of about −10 dB above 2 kHz for mics outside the 15–35° treble lobe.
3. **Short stick:** same structure with a lower lid angle, plus a weak feedback comb (delay 2d/c ≈ 1–2.5 ms, g ≈ 0.3, low-passed) for the board–lid wedge. Treble beam gain −2 to −4 dB (estimate).
4. **Closed lid**, replacing step 2's image sources on the upper-face path:
   - A **6–8 band resonator bank**: about 4 lateral modes at 70–300 Hz (Q 5–15) plus 2 broad height modes at 600–950 Hz (Q 3–6).
   - In parallel, a leak path: a low-pass/shelf giving about −10 dB above 200 Hz and roughly +3 to +5 dB below it.
   - Re-emit the result mainly from the keyboard-end opening (pointing at the player) and from the rim.
   - Leave the lower-face path untouched.
   - About 8 biquads × number of mic channels at 48 kHz: roughly 2 million MACs per second per channel, well under 0.1% of a core.
5. **Optional, zero runtime cost:** swap the soundboard modal parameter set when the lid closes. Raise the first 3–6 volume-displacing modes by 1–3% and scale the damping of modes above 1 kHz by 0.9–1.1, as a tuning knob. Keep it only if A/B listening against BIVIB recordings justifies it.
6. **Removed:** no reflection. Apply upper/lower-face cancellation at low frequencies (the dipole short-circuit) to mics near the board plane, and send more high frequencies upward.
7. **Per-voice cost: zero.** All of this lives on the shared upper-face and lower-face buses, inside your "few per cent" shared budget.

## Recommendations

- **Do first:** the upper/lower-face split plus a closed-lid resonator bank. That alone removes the "level only" problem, because closing the lid then leaves half the radiation intact and adds a recursive tail.
- **Calibrate against data you may analyse but not ship:**
  - BIVIB's closed, open and removed grand-lid recordings (CC BY-NC-SA) for third-octave differences and decay at the player's seat.
  - The Cambridge-MT "Acoustic Grand Piano" multitrack, which has closed, half-open, open and off takes from identical microphone positions, for audience-side differences.
  - Fit the resonator frequencies and Q to the closed-minus-open spectral ratio and to any lengthening of the early decay.
- **Buy or borrow Meyer's book (§4.5).** Digitising its four lid-position polar plots will give you real per-band directivity targets for each lid state.
- **Do not spend budget** on modelling lid vibration below about 1.5 kHz. Above that, a small decorrelated high-frequency lid component is optional realism.

## Caveats

- Several key numbers come from non-peer-reviewed sources: Sound On Sound's paraphrase of Meyer, and DPA's industry measurement. DPA's ±5 dB and 10 dB figures describe sound passing through the closed case, applied to the piano's own radiation by reciprocity.
- The OTPA result comes from one unusual piano (a Bösendorfer with a spruce case) and conflicts with Keane's panel measurements.
- Cavity frequencies, Q values, reflection delays, diffraction limits, shadow widths and board-loading effects are my estimates from geometry and textbook formulas. No published measurement confirms them. Treat them as starting points to tune by ear.
- No controlled perceptual study of lid positions was found. The descriptions in §5 are practitioner and forum reports.
- Two hobby open-source piano models (GitHub) implement similar lid ideas. Both are unvalidated, and one notes that "no open/shut measurement of one piano was found." They are not evidence.
