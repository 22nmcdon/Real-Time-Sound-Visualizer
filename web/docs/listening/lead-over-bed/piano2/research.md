# Making a physically modelled waveguide piano sound hammered

Research the owner gathered on 7 Dec for round 2 of the piano study (`web/docs/lead-over-bed.md`),
in answer to a prompt written from round 1's finding that C, the waveguide piano, sounded plucked rather than hammered.
It is kept here as received. The numbers it marks as unverified or secondary are to be treated
as starting points for fitting, not constants, and every source used in the build goes into
REFERENCES.md with a line on what it gave.

## Summary

The prototype sounds plucked mainly because a fixed excitation can't carry the velocity-dependent,
position-filtered, reflection-shaped force pulse a felt hammer produces. The fix that gives the most
perceived improvement for the CPU is to replace that pulse with a nonlinear felt hammer, solved
implicitly and coupled into the waveguide at the strike point, which only costs CPU during the 1–4 ms
of contact. After that, in order: unison coupling and detuning (for two-stage decay), loss filters
fitted per partial, phantom partials in the bass, and a soundboard and sympathetic bank shared by all
voices.

- **Why it sounds plucked:** a real hammer's force pulse lasts about 4 ms in the bass and under 1 ms in
  the treble. It gets shorter, and therefore brighter, as velocity rises: for C4, Askenfelt & Jansson
  measured contact duration varying about ±20 % around mezzo forte across p–ff, because the felt
  stiffens nonlinearly. It is also reshaped by string reflections returning during contact. A fixed
  pulse has none of these, so timbre doesn't change with velocity and the attack has the wrong spectral
  envelope.
- **What to build first:** a mass plus nonlinear spring hammer, either power-law with a
  Hunt–Crossley-style damping term or Stulov's hysteretic law, which at 48 kHz reduces to the same form.
  Inject it as a force into a split delay line at x_h ≈ L/8. Solve each sample's scalar implicit
  equation with 2–5 Newton steps, and only while the hammer touches the string. Averaged over a note
  this is close to free; an open C++/Faust model built this way measured 2.0 % of one core per sounding
  voice in total.
- **What comes next:** two or three detuned strings per note with a shared bridge admittance (unisons
  about 1–2 cents apart, giving Weinreich's prompt sound plus aftersound); measured T60s per partial; a
  squared-tension phantom-partial path for keys below about G♯3; and a soundboard (modal or parallel
  second-order filters), sympathetic bank and action noise that run once for all voices rather than
  per voice.

## Key findings

1. **Hammer–string interaction is the single biggest lever.** Askenfelt & Jansson: "the contact
   durations decrease from about 4 ms in the bass to less than 1 ms in the highest treble"; in the bass,
   contact is only "about 10 % of the fundamental period". For C4, contact duration varies "about +/- 20 %
   compared to mezzo forte" across p–ff (*Five Lectures on the Acoustics of the Piano*,
   https://www.speech.kth.se/music/5_lectures/askenflt/stricont.html). Smith: in a real piano, "this
   brightness increase is caused by the nonlinear felt-compression in the piano hammer" (PASP,
   https://www.dsprelated.com/freebooks/pasp/Commuted_Piano_Synthesis.html).
2. **The physical hammer is cheap if it only runs during contact.** In faust-coopiano the per-sample
   contact solve (seven `pow` calls per sample) had been about 40 % of a voice's cost; gating it to run
   "only from the strike to the separation" brought one sounding voice to 2.0 % of a core natively
   (https://github.com/sletz/faust-coopiano).
3. **Bank, Zambon & Fontana's modal real-time piano** (IEEE TASLP 18(4):809–821, 2010,
   https://home.mit.bme.hu/~bank/publist/taslp10.pdf) ran full polyphony with 10,000 second-order
   resonators and four 20,000-tap convolutions at about 30 % load on a 2.4 GHz Core 2 Duo. String
   transverse vibration was 40 % of the string/hammer cost, secondary (coupling/sympathetic) resonators
   30 %, longitudinal vibration 25 % and hammer updates 5 %.
4. **Pianoteq** (Modartt) is covered by US 7,915,515 B2 (Philippe Guillaume), which uses finite elements
   to compute "an impedance value Z_np of the sounding-board for each partial n of the note p"
   (https://patents.google.com/patent/US7915515B2/en): modal/partial real-time synthesis driven by
   offline physics, not waveguides.

## 1. Hammer–string interaction (highest priority)

### 1.1 Felt models

- **Power law** (Hall, Boutillon, Chaigne & Askenfelt): F_h = K·δ^p for δ > 0, else 0, δ = y_h − y_s(x_h);
  m_h·ÿ_h = −F_h. Bank et al. 2010, Eq. 12. Chaigne & Askenfelt, "Numerical simulations of piano
  strings I", JASA 95(2):1112–1118, 1994, and II, JASA 95(3):1631–1640 (hammer mass, stiffness and strike
  position explored).
- **Hunt–Crossley**: F = K·δ^p·(1 + λ·δ̇). coopiano uses F = K·d^p·(1 + 0.12·d′). Chabassier, Chaigne &
  Joly use F = K·Φ(δ) + R·dΦ(δ)/dt with Φ = δ^p, p "between 1.5 and 3.5" (JASA 134(1):648–665, 2013,
  https://perso.ensta-paris.fr/~touze/PDF/Batwoman/chabassier-jasa.pdf).
- **Stulov's hysteretic model** (JASA 97(4):2577–2585, 1995):
  F(t) = Q0·[u^p(t) − (ε/τ0)·∫₀ᵗ u^p(ξ)·e^{(ξ−t)/τ0} dξ]. Exactly: z[n] = a·z[n−1] + (1−a)·u^p[n],
  a = e^{−T/τ0}, F = Q0·(u^p − ε·z). The slope of force against compression rises with hammer velocity
  (https://www.ioc.ee/~stulov/actaa2005.pdf; https://www.ioc.ee/~stulov/Device.pdf).
- **At 48 kHz** with τ0 ≈ 2 µs ≪ T = 20.8 µs it collapses to F ≈ Q0′·(u^p + α·d(u^p)/dt),
  Q0′ = (1−ε)·F0, α = ε·τ0/(1−ε). Stulov's hammer "Ab": F0 = 44.0 kN/mm^p, ε = 0.998, τ0 = 2.3 µs,
  quoted as Q0 = 88.0 N/mm^p, α = 1150 µs (https://www.ioc.ee/~stulov/smac03.pdf). So a Hunt–Crossley
  law with a d(u^p)/dt term is the real-time form; the hereditary integral is not needed.

### 1.2 Coupling a hammer to a waveguide

- The hammer sees 2R, R = √(T0·μ). With velocity waves, v_s[n] = v_in,L[n] + v_in,R[n] + F[n]/(2R); each
  outgoing wave is the incoming plus F/(2R). With the hammer's equation and the felt law, one scalar
  implicit equation in F a sample: Newton (coopiano: "five Newton steps from a bracketing start"), or
  the K-method (Borin, De Poli & Rocchesso, IEEE TSAP 8(5), 2000). The naive one-sample delay "can lead to
  numerical instabilities at high impact velocities" (Bank et al. 2010).
- **Wave digital hammer** (Van Duyne, Pierce & Smith, ICMC 1994, pp. 411–418,
  http://hdl.handle.net/2027/spo.bbp2372.1994.106): mass and spring wave-decomposed at a series junction,
  the spring constant depending on compression; passive by construction (Pierce & Van Duyne, JASA
  101:1120–1126, 1997).
- **Bank's modal trick**: impulse-invariant modes put a z⁻¹ in every mode, removing the delay-free loop.
- **Commuted hammers** (Smith & Van Duyne, ICMC 1995, "Commuted Piano Synthesis" and "Developments for
  the Commuted Piano"): velocity-indexed lowpass filters driven by impulses, "the harder the strike, the
  wider the bandwidth", one to three pulses for a multi-lobed force
  (https://ccrma.stanford.edu/~jos/Piano/Piano_2up.pdf). Weakness: "the hammer force-pulse depends only on
  the hammer-string velocity at the time of their initial contact", so restrikes are not modelled. Bank
  et al. (EURASIP JASP 2003) avoid the tables "by running an auxiliary string model connected to a
  nonlinear hammer model in parallel".
- **Signal-model excitations** (Bensa, Jensen & Kronland-Martinet, EURASIP JASP 2004; Rauhala's thesis):
  rejected by Bank et al. 2010 since "a fully physical excitation model is necessary to provide the
  required responsiveness to the player."

### 1.3 Parameter values

| Quantity | Bass (C2) | Middle (C4) | Treble (C7) | Source / status |
|---|---|---|---|---|
| Felt stiffness K (N/m^p) | 4×10⁸ | 4.5×10⁹ | 1×10¹² | Hall & Askenfelt via Chaigne & Askenfelt, quoted by Woodhouse, https://euphonics.org/11-2-hitting-strings-the-piano-and-its-relatives/ |
| Exponent p | 2.3 | 2.5 | 3.0 | same |
| Hammer mass | ≈4.9 g | ≈2.97 g | ≈2.2 g | Chaigne & Askenfelt II, **unverified** |
| Contact time | ≈4 ms | ≈2 ms (C4 forte) | <1 ms | Askenfelt & Jansson, https://www.speech.kth.se/music/5_lectures/askenflt/measure.html |
| Length L / speed c | 1.23 m / 160.9 m/s | 0.63 m / 329.6 m/s | 0.10 m / 418.6 m/s | Bensa, Bilbao, Kronland-Martinet & Smith, JASA 114 (2003), Table I |

- Stulov's fit to Abel hammers (key N = 1…88): p = 3.7 + 0.015N; ε = 0.9894 + 8.8·10⁻⁵·N;
  τ0 = 2.72 − 0.02N + 9·10⁻⁵·N² µs; Q0 = 183·e^{0.045N} N/mm^p.
- Hammer mass in PASP: m = 11.074 − 0.074n + 0.0001n² g, citing Stulov
  (https://www.dsprelated.com/freebooks/pasp/Piano_Hammer_Modeling.html): about 11 g bass, 5.3 g top.
  The two mass sources disagree (head mass against equivalent mass): pick one and fit K to contact times.
- Stulov's fitted sets vary a lot (F0 = 400 N/mm^p, p = 2.4, ε = 0.51, τ0 = 400 µs in one; Giordano &
  Jiang, EURASIP JASP 2004: p = 3.5, ε = 0.90, τ0 = 10 µs). Starting points, not constants.
- Final hammer velocity about 1 m/s (p) to 5 m/s (f); map MIDI velocity on a log-like curve over about
  0.5–6 m/s.
- Strike position about 1/7–1/9 of the speaking length (a design value); contact spread "a few mm to
  nearly 2 cm" (Chabassier et al.).

### 1.4 Bounce and multiple contacts

Reflections from the agraffe end return during contact, giving the force pulse ripples or several lobes;
the hammer can separate and re-contact. A waveguide-coupled nonlinear hammer does this by itself;
commuted hammers approximate it with 1–3 pulses. Askenfelt's deceleration time m·c/(2T) is the scale of
contact duration.

### 1.5 Why a fixed pulse sounds plucked

1. No velocity-to-timbre mapping: ff is a louder pp.
2. Wrong excitation: a pluck is a displacement released abruptly; a strike injects momentum through a
   smooth force whose spectrum rolls off above about 1/(contact time). In the treble contact can last
   longer than half a period, lowpassing the upper partials.
3. The strike point's comb (partials with n·x_h/L ≈ integer notched) is lost if injected elsewhere.
4. No interaction: no ripple, no dependence on the string's state (restrikes), no hammer-mass loading.
5. Missing attack companions: the soundboard's knock ("perceptually highly significant", Chabassier et
   al.), key-bottom and action noise, longitudinal precursors (c_long ≈ 2914 m/s against c_trans ≈
   209 m/s for C2), phantom partials.
6. No prompt sound and aftersound without coupled unisons.

### 1.6 Cost and weaknesses

About 50–150 flops plus 1–7 `pow` a sample for 50–200 samples a strike, under 1 % of the string loop
amortised (an estimate); 5 % of the string/hammer budget in Bank et al. 2010. The power law misses
hysteresis without damping; parameter sets disagree; ff treble needs oversampling (coopiano at 44.1 kHz
was exact to 1 % except the shortest treble contacts, −14 % peak at C8 velocity 1 against a 32×
reference); shank flexibility (Giordano & Winans, JASA 107, 2000) neglected.

## 2. Multiple strings per note

- **Strings per register**: a Piano Technicians Guild forum post (not peer-reviewed) gives the Steinway
  D's bass as "20-bass (8 mono, 5 bi, 7 tri)": singles about A0–E1, bichords F1–A1, wound trichords
  A♯1–E2, plain trichords to C8; the Model C "8 mono, 12 bi". Check against Conklin, "Design and tone in
  the mechanoacoustic piano III", JASA 100(3), 1996.
- **Detuning**: Kirk (1959), "the most favored amount of mistuning is 1 or 2 cents among strings of a
  note" (J. Acoust. Soc. Jpn (E) 10(5), 1989); Woodhouse simulates 0.1–5 cents
  (https://euphonics.org/7-3-multiple-strings-and-double-decays/); a tuner measured a trichord varying 4.4
  cents. Use 0.3–2 cents, randomised per key, with per-string variation in hammer contact.
- **Weinreich** (JASA 62:1474–1484, 1977): the bridge couples a note's strings; the in-phase mode drives
  the bridge and decays fast (prompt sound), the antisymmetric barely moves it and is "much longer-lived"
  (aftersound). Smith: summing detuned strings "does not provide a true two-stage decay. A more realistic
  simulation of coupling requires signal to flow from each coupled string into all others"
  (https://ccrma.stanford.edu/~jos/pasp/Coupled_Strings.html).
- **Real-time options**: (1) waveguide strings on a shared bridge admittance (Smith, ICMC 1993), about
  10–20 flops a note; (2) Van Duyne–Pierce–Smith's lossless mode-coupling filter; (3) Bank's 5–10 beating
  resonators beside one full string (Bank, Välimäki, Sujbert & Karjalainen, EUSIPCO 2000); (4) Rauhala's
  beating equaliser (CMJ 32(4), 2008); (5) a second polarisation at a slightly different frequency and
  loss (coopiano: two resonators a mode sharing the force).
- **Weaknesses**: bidirectional coupling must stay passive; modal systems fall back to one-way coupling.
  Bank et al. fold string–soundboard coupling into each string's modes, the board's impedance being "around
  a thousand times larger than that of the string".

## 3. String physics

- **Inharmonicity**: f_n = n·f0·√(1 + B·n²), B = π³·E·d⁴/(64·T·L²) for plain wire. A0 about 160×10⁻⁶ on a
  Steinway concert grand, 560×10⁻⁶ on an upright (Galembo & Askenfelt). Treble: B ≈ exp(0.0926·m − 13.64)
  for MIDI m (Rigaud, David & Daudet, DAFx-11), C4 ≈ 3.1×10⁻⁴, C7 ≈ 8.7×10⁻³. A minimum around 10⁻⁴ at the
  wound/plain break (weakly sourced; fit it).
- **Dispersion filters**: Rauhala & Välimäki, "Tunable dispersion filter design for piano synthesis",
  IEEE SPL 13(5):253–256, 2006 (closed-form first-order Thiran cascade from B and f0; eight stages in one
  implementation, https://dafx.de/paper-archive/2008/papers/dafx08_36.pdf). Abel & Smith, "Robust design of
  very high-order allpass dispersion filters", DAFx-06 (cheap enough to update in real time; Abel,
  Välimäki & Smith, IEEE SPL 2010). Cost 10–35 flops a string in the bass, one or two sections above about
  C5. A lumped dispersion filter makes mode shapes non-orthogonal; the loop length must absorb its phase
  delay at f0.
- **Loss**: 1/τ_k = b1 + b3·ω_k². Bensa et al.'s b1 = 0.25, 1.1, 9.17 s⁻¹ for C2, C4, C7 bound the
  fundamental's T60 at about 28, 6.3 and 0.75 s. Per loop g(f) = 10^(−3/(f0·T60(f))). One-pole fitted to
  measured decays (Bank & Välimäki, IEEE SPL 2003); multi-ripple (Rauhala, Lehtonen & Välimäki, ICMC 2005).
  3–10 flops.
- **Phantom partials**: transverse-to-longitudinal coupling (Conklin, JASA 105, 1999; Bank & Sujbert, JASA
  117(4):2268–2278, 2005). Longitudinal fundamental 16–20 times the transverse. T(t) = T0 +
  (π²·ES/4L²)·Σ n²·y_n²(t); in a waveguide, tap a bridge-slope signal, lowpass to fs/4, square, through a
  few resonators at k·f_long, into the bridge force. coopiano runs phantoms only below G♯3. Most important
  in the bass's "metallic character" (Bank et al. 2010); audibility in Bank & Lehtonen, JASA-EL 128(3), 2010.
- **Damper**: lifts about 15 ms before the strike; in a staccato C4 falls about 80 ms after contact and
  bounces (Askenfelt & Jansson). coopiano blends each mode's pole radius to a damped T60 (0.18 s) over
  0.04 s; F♯6–C8 have no damper. In a waveguide, crossfade the loss filter's gain and cutoff over 20–80 ms,
  highs faster, with a short damper-felt noise.

## 4. Soundboard and body

- **Commuted** (Smith & Van Duyne 1995): the board's response drives the string; cheapest, cannot do
  restrikes; under the no-samples rule it must be synthesised, not recorded.
- **Convolution**: 1000–2000 taps for tonality, tens of thousands for the knock; 20,000 taps partitioned at
  N = 128 about 633 flops a sample (Bank et al. 2010). Only with a synthesised response.
- **Parallel second-order filters** (Bank, ICMC 2007): log-spaced poles, least-squares zeros; 100 pole
  pairs; stereo shares the poles.
- **FDN boards** (Bank's MSc thesis; Borin et al. 1997): cheap, only statistical.
- **Modal board with bridge regions** (coopiano: 732 poles, 48 Hz–16.5 kHz, 4 regions, stereo; 36 % of a
  core imaged, 10 % mono).
- **Physical boards** (Chabassier et al. 2013, Reissner–Mindlin orthotropic plate, spruce Ex = 11.0 GPa,
  Ey = 0.65 GPa, 6–9 mm): offline, to generate modal data.
- **Action thump**: contact comes 12 ms before key bottom at 1 m/s, 3 ms after it at 5 m/s, so at ff the
  thump precedes the tone (Goebl, Bresin & Galembo, JASA 2005). Filtered noise with envelopes into the
  board's input.
- **Stereo**: per-region board responses, pan by key along the bridge ((m−21)/87).

## 5. Sympathetic resonance and the pedal

- Shared secondary resonator banks fed one way from the summed strings, an R×R gain matrix over 8 regions
  (Bank et al. 2010).
- Pedal-down response as 1500 parallel second-order sections (Zambon, Lehtonen & Bank, DAFx-08).
- Twelve waveguide strings in a reverberator (Lehtonen et al., JASA 2007); the pedal raises C4's T60 to
  about 161 %.
- coopiano: 1002 one-pole complex resonators, up to 16 partials a key, driven below 7 kHz; damped keys
  sleep; its halo 17–25 dB weaker than Pianoteq's with the pedal.
- Recommended: one shared bank, 8–16 partials a key, dampers as pole-radius blends, the played key's own
  contribution removed; 5–15 % of a core for the instrument, whatever the polyphony.

## 6. Whole systems and code

- Bank, MSc thesis (2000, https://home.mit.bme.hu/~bank/thesis/pianomod.pdf) and PhD thesis (2006,
  https://home.mit.bme.hu/~bank/phd/phd.pdf).
- Bank, Zambon & Fontana 2010; sound examples https://home.mit.bme.hu/~bank/publist/taslp-piano/index.html.
- Bank & Chabassier, "Model-Based Digital Pianos: From Physics to Sound Synthesis", IEEE SPM 36(1):103–114,
  2019 (https://hal.science/hal-01894219): the best single overview.
- Chabassier, Chaigne & Joly 2013; parameters in Chabassier & Duruflé, INRIA RT-0425, 2012.
- Bank et al., EURASIP JASP 2003 overview; Välimäki, Pakarinen, Erkut & Karjalainen, Rep. Prog. Phys. 69,
  2006; Smith's PASP; "Four Decades of Digital Waveguides" (arXiv 2604.12878).
- Rauhala et al., "A parametric piano synthesizer", CMJ 32(4), 2008, and Rauhala's thesis (Aalto 2007).
- Pianoteq: the patent describes offline presynthesis of modal parameters; no published algorithm papers.
- Listening tests: components only (Galembo & Askenfelt on bass inharmonicity; Bank & Lehtonen on
  longitudinal components); none of a whole real-time model. coopiano against Pianoteq 9: agreement on
  inharmonicity, stretch, decay and stereo image; coopiano's "brightness stops growing above velocity 64".
- Code: coopiano (C++17, MIT, https://github.com/peterc/coopiano) and faust-coopiano
  (https://github.com/sletz/faust-coopiano), the closest open analogue; Faust-STK `piano.dsp`
  (commuted, after Van Duyne's SynthBuilder piano).

## Recommended architecture, by perceptual gain per unit of CPU

| Rank | Component | Gain | Per-voice cost | Notes |
|---|---|---|---|---|
| 1 | Implicit nonlinear hammer at x_h (mass + K·δ^p·(1+λ·δ̇)) | Very high | ~100 flops + pow, only in contact, ≈0 averaged | coopiano 2 % a voice |
| 2 | Force injection into a split delay; read bridge force | High | ~0 | replaces the plucked shape |
| 3 | Coupled unisons + second polarisation (shared bridge admittance, 0.3–2 cents) | High | +25–60 per extra string | or 5–10 beating resonators |
| 4 | Loss filter fitted to T60 per partial | High | 3–10 a string | one-pole or multi-ripple |
| 5 | Dispersion, tuned per key | Medium–high | 10–35 bass, 2–6 treble | Rauhala closed form |
| 6 | Action and key-bottom noise, timed by velocity | Medium–high | ~10–20 for <100 ms | into the board; at ff 3 ms before contact |
| 7 | Phantom path, keys < G♯3 | Medium | 20–40 | lowpass, square, resonators |
| 8 | Shared soundboard, 4 regions, stereo | High, shared | 0 a voice; 10–36 % of a core | mono ≈10 % |
| 9 | Shared sympathetic bank + damper blends | Medium | 0 a voice; 5–15 % | one-way, sleep damped keys |
| 10 | Full hereditary Stulov felt | Low at 48 kHz | +5 | only if fitting demands |

Implementation notes: double precision for the contact; warm-start Newton from the last F, clamp δ ≥ 0;
pow as exp2(p·log2(δ)); oversample the contact 2–4× only above about C6 or past about 3 m/s; split each
string at x_h; first-order Thiran fractional delays, crossfaded when switched; tune the loop for the loss
and dispersion filters' phase delay at f0, stretch-tuned; audio, block and 20–50 Hz parameter rates;
structure-of-arrays voices for SIMD; FTZ/DAZ; free voices below −100 dB; fit B and T60 per partial, hammer
K, p, λ and m at 3–5 velocities, and detuning and coupling against two-stage decay curves, against
recordings, interpolated per key by smooth laws.

## Caveats

Several per-key numbers are secondary or unverified (the hammer masses, the strings-per-register
boundaries, the bass's minimum B); the two hammer-mass conventions differ by 2–3×. Hysteretic-felt
parameters differ by orders of magnitude between studies, so fitting is unavoidable. coopiano's costs and
its Pianoteq comparison are self-reported. The per-voice flop counts are estimates; profile them.
