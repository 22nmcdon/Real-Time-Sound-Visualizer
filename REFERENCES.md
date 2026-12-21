# References: the research this instrument stands on

The ideas behind this instrument come from other people's work. This file names that work, so
that anyone who wants to go further with an idea starts where we did. Each entry says what it
gave us. Papers first, then the products and artists we compared against.

Most of these came to us through research reports gathered by the owner (30 Nov 2026) and are
digested in `web/docs/research/plane/`. Not every citation was checked against its source by us;
where a detail matters, read the original.

**Adding to it.** When an idea, a measure, a number or a design comes from someone's paper,
product, patent or post, add it here under its subject, with one line on what it gave us. Name
the place we learned it, and the original if we know it. Licences for anything actually copied
into the code (JUCE, a library, a table) are a separate, legal matter and live with that code.

## The figure as a complex number; frequency shifting

- **Harald Bode**, US patent 4,399,326, "Audio signal processing system" (1983), and "History of
  Electronic Sound Modification", *JAES* (1984). The Bode frequency shifter; a shifter inside a
  phaser for barber-pole phasing; "spiraling echo", which is the Delay's *Shift each repeat* (1 Dec):
  a shifter inside the echo's loop, each repeat a step further on.
- **Scott Wardle**, "A Hilbert-Transformer Frequency Shifter for Audio", DAFx-98. The single-sideband
  shifter as an analytic signal times a complex exponential, and the image leakage as a function of
  the quadrature error.
- **Olli Niemitalo**, the IIR allpass Hilbert pair (comp.dsp, 2003; his notes): two chains of four
  one-multiply sections, 90° ±0.7° over 0.998 of Nyquist. The quadrature engine Spin is built on
  (scope/analytic.h, 1 Dec), its coefficients squared as his notes use them: a public copy that
  left them unsquared leaked the wrong sideband at about -20 dB.
- **Laurent de Soras**, **HIIR** (the halfband IIR design in his library, reproduced in the
  prototypes' hil.py): the six-section refit at a transition of 0.0002 that the Plane uses, holding
  the quarter turn to -56.9 dB of image at 12 Hz where Niemitalo's four sections leak -18.7 dB.
- **Julius O. Smith III**, CCRMA online books (*Spectral Audio Signal Processing*, *Physical Audio
  Signal Processing*): the Hilbert transform design example, and the complex resonator, which
  "resonates only for one positive or negative frequency".
- **Fabián Esqueda, Vesa Välimäki and Julian Parker**, "Barberpole Phasing and Flanging Illusions",
  DAFx-15. A shifter with a delay or a spectral delay for endless phasing and flanging.
- **Manfred R. Schroeder**, "Improvement of Acoustic-Feedback Stability by Frequency Shifting",
  *JASA* 36(9):1718-1724 (1964). About 5 Hz of shift in a feedback loop for about 6 dB more usable
  gain: the idea of a spin inside the Scan loop.
- **Siegfried Linkwitz and Russ Riley**, "Active Crossover Networks for Noncoincident Drivers",
  *JAES* 24(1) (1976): the fourth-order crossover whose two halves add to an allpass, which is
  Spin's Low keep - the bass split off and left unshifted without a notch where the halves meet.
- **Jürgen Haible**, notes on frequency shifters: a constant beat rate across harmonics as a chorus
  unlike a delay chorus. The Chorus's **Drift** (1 Dec): three to six copies, each a little late
  and each shifted by its own unrelated slow rate.
- US patent 5,671,287, "Stereophonic signal processor": treating left plus j times right as one
  complex signal.
- The prior-art audit's point that positive and negative frequency separation is standard in
  software-defined radio (I/Q image rejection): the root of **Handedness**.

## Resonators and the figure as a physical object

- **Max Mathews and Julius O. Smith III**, "Methods for Synthesizing Very High Q Parametrically Well
  Behaved Two Pole Filters", SMAC 2003. The phasor filter: a rotating, decaying pointer, stable under
  modulation. Csound's `mvmfilter` implements it.
- **Dana Massie**, "Coefficient interpolation for the Max Mathews phasor filter", AES 133rd
  Convention, paper 8698 (2012).
- **Julian Parker and Till Bovermann**, "Dynamic FM synthesis using a network of complex resonator
  filters", SMC 2013.
- **Katja Vetter**, complex resonator tutorial; Pure Data's `cpole~`. Building blocks for **Orbit**.
- **Gabriel Weinreich**, "Coupled piano strings", *JASA* 62(6) (1977). Coupled modes, beating and
  two-stage decay: **Axis**.
- The Zeeman and Foucault splitting of a gyroscopic oscillator (for example Sutherland,
  arXiv:1111.3348): the physics of **Orbit**.
- **Andrew Simper** (Cytomic), "Linear Trapezoidal Integrated State Variable Filter"; **Vadim
  Zavalishin**, *The Art of VA Filter Design*. Stable discretisation of the springs.
- **Tom Mudd**, Gutter Synthesis (xCoAx 2019): a forced Duffing oscillator with a filter bank, the
  nearest precedent for **Gravity wells**. Also Infamous Plugins' Duffer and Ian Fritz's Double Well
  Chaos module.
- **Stefan Bilbao, Michele Ducceschi and Fabiana Zama**, explicit exactly energy-conserving methods,
  *J. Comput. Phys.* 472 (2023): stability for nonlinear springs (**Tension**).
- **Matti Otala and Eero Leinonen**, "The Theory of Transient Intermodulation Distortion", *IEEE
  Trans. ASSP* 25 (1977), and **W. Jung** et al., "An Overview of SID and TIM", *Audio* (1979): what a
  speed limit does to chords (**Beam**).
- **Martin Holters**, "Antiderivative Antialiasing for Stateful Systems", DAFx-19.

### Exciting a resonator: Orbit's Mallet (2 Dec; the study, `web/docs/listening/orbit-excite/`, is on `claude/orbit-excite-study`)

- **Kevin Karplus and Alex Strong**, "Digital Synthesis of Plucked-String and Drum Timbres",
  *Computer Music Journal* 7(2) (1983). A burst of noise into a tuned loop that does the rest: the
  plainest case of a short excitation giving a resonator every harmonic, the study's noise candidate
  (heard, and out: the owner found noise in every form "feels broken").
- **Jean-Marie Adrien**, "The missing link: modal synthesis", in De Poli, Piccialli and Roads (eds.),
  *Representations of Musical Signals*, MIT Press (1991). A sound as modes plus what strikes them,
  kept apart: the Mallet feeds the bank and never the dry.
- **Perry R. Cook**, "Physically Informed Sonic Modeling (PhISM): Synthesis of Percussive Sounds",
  *Computer Music Journal* 21(3) (1997). Short noise bursts into a small resonator bank as a mallet,
  a shaker or a drop: that a few milliseconds is enough, and the droplet image.
- **Antoine Chaigne and Anders Askenfelt**, "Numerical simulations of piano strings", *JASA* 95(2)
  (1994): the felt hammer's contact grows shorter the harder it is struck. The study tried a burst
  that did the same; its falls sounded alike, so the Mallet's is a fixed 60 ms.
- Mutable Instruments **Elements** (Émilie Gillet), its exciter section (bow, blow, strike) into a
  modal resonator, the strike on few controls: the one-knob Mallet.
- **Manfred R. Schroeder**, "Synthesis of Low-Peak-Factor Signals and Binary Sequences with Low
  Autocorrelation", *IEEE Transactions on Information Theory* 16(1) (1970). Phases for a set of
  equal harmonics, pi k (k - 1) / N, that keep their spectrum and lower their crest: the Mallet's
  eight harmonics (`orbitStrike`), which all in phase, round 1's, rang the bank as a pulse train.

### A modelled piano (5 Dec; the lead-over-bed study, `web/docs/lead-over-bed.md`)

- **Harvey Fletcher, E. Donnell Blackham and Richard Stratton**, "Quality of Piano Tones", *JASA*
  34(6) (1962). Inharmonicity, f_n = n f0 sqrt(1 + B n^2), and its range up the keyboard: the
  prototypes' stretch.
- **Neville H. Fletcher and Thomas D. Rossing**, *The Physics of Musical Instruments*, Springer (2nd
  ed. 1998), the piano chapter: B by key, the strike point near an eighth, the decay times.
- **Gabriel Weinreich**, "Coupled piano strings" (above, under Axis): the prompt sound and the
  aftersound, the prototypes' two components a partial and the waveguide's shared bridge.
- **Donald E. Hall**, "Piano string excitation in the case of small hammer mass", *JASA* 79(1)
  (1986), and **Anders Askenfelt and Erik V. Jansson**, "From touch to string vibrations", *JASA*
  88(1) (1990): the hammer's contact time and how it shortens with velocity, the prototypes' hammer.
- **Anatoli Stulov**, "Hysteretic model of the grand piano hammer felt", *JASA* 97(4) (1995): the
  felt stiffening as it is struck harder, why a loud note is brighter.
- **Antoine Chaigne and Anders Askenfelt** (above, under the Mallet): a partial's loss rising with the
  square of its frequency.
- **Balázs Bank**, *Physics-based Sound Synthesis of the Piano*, MSc thesis, Budapest University of
  Technology and Economics / Helsinki University of Technology (2000): the modal-based string and
  the loss law b1 + b3 w^2 the prototypes use.
- **Balázs Bank, Federico Avanzini, Gianpaolo Borin, Giovanni De Poli, Federico Fontana and Davide
  Rocchesso**, "Physically informed signal processing methods for piano sound synthesis: a research
  overview", *EURASIP J. Applied Signal Processing* 2003(10): the survey the study's methods follow.
- **Julius O. Smith III**, "Physical Modeling Using Digital Waveguides", *Computer Music Journal*
  16(4) (1992): prototype C's strings.
- **David A. Jaffe and Julius O. Smith III**, "Extensions of the Karplus-Strong Plucked-String
  Algorithm", *Computer Music Journal* 7(2) (1983): tuning a loop with a fractional allpass.
- **Scott A. Van Duyne and Julius O. Smith III**, "A Simplified Approach to Modeling Dispersion
  Caused by Stiffness in Strings and Plates", ICMC 1994: allpasses in the loop for a stiff string.
- **Jukka Rauhala and Vesa Välimäki**, "Tunable dispersion filter design for piano synthesis", *IEEE
  Signal Processing Letters* 13(5) (2006): the proper design for C's dispersion, where the study
  fitted it by search.
- **Julius O. Smith III and Scott A. Van Duyne**, "Commuted Piano Synthesis", ICMC 1995: the
  soundboard folded into the excitation; set aside because its response is a recording.
- **Juliette Chabassier, Antoine Chaigne and Patrick Joly**, "Modeling and simulation of a grand
  piano", *JASA* 134(1) (2013); **Julien Bensa, Stefan Bilbao, Richard Kronland-Martinet and Julius
  O. Smith III**, "The simulation of piano string vibration", *JASA* 114(2) (2003); **Stefan
  Bilbao**, *Numerical Sound Synthesis*, Wiley (2009): finite differences, the ceiling the study
  measured against and set aside for cost.
- **ITU-R BS.1770**, the K weighting the listening page's clips are matched by.

Round 2 (7 Dec; "Round 2 of the piano" in the same doc, `web/docs/listening/lead-over-bed/piano2/`):

- **Antoine Chaigne and Anders Askenfelt**, "Numerical simulations of piano strings. I. A physical
  model for a struck string using finite difference methods" and "II. Comparisons with measurements
  and systematic exploration of some hammer-string parameters", *JASA* 95(2) and 95(3) (1994): the
  hammer as a mass on a power-law felt, F = K d^p, and its mass, K and p at C2, C4 and C7, round
  2's hammer and its key-by-key values.
- **Scott A. Van Duyne, John R. Pierce and Julius O. Smith III**, "Traveling wave implementation of
  a lossless mode-coupling filter and the wave digital hammer", ICMC 1994: a hammer inside a
  waveguide, the string split at the strike point and the force solved against the waves.
- **K. H. Hunt and F. R. E. Crossley**, "Coefficient of Restitution Interpreted as Damping in
  Vibroimpact", *Journal of Applied Mechanics* 42(2) (1975): F = K d^p (1 + mu d'), round 2's
  second felt, and its restitution law, which set mu.
- **Anatoli Stulov** (above): his hereditary law, F = Q0 [d^p - (eps/tau0) int d^p e^-(t-s)/tau0],
  round 2's third felt and the one recommended.
- **C. R. Nave**, HyperPhysics, "Piano strings": one string for the lowest ten notes, two for the
  next eighteen, three for the last sixty, round 2's breakpoints; and an *Acoustics Today* article
  (Spring 2016) describing a piano with ten and fifteen, which says the count varies by make.
- **Gabriel Weinreich** (above): a lone string's two polarisations as its own double decay, and the
  uneven hammer that starts the unison's out-of-phase motion.
- **Harold A. Conklin Jr.**, "Generation of partials due to nonlinear mixing in a stringed
  instrument", *JASA* 105(1) (1999), and **Balázs Bank and László Sujbert**, "Generation of
  longitudinal vibrations in piano strings: From physics to sound synthesis", *JASA* 117(4)
  (2005): the bass's phantom partials, a product of the string's motion, and the longitudinal
  resonance near sixteen times the fundamental.
- **Anders Askenfelt**, "Observations on the transient components of the piano tone", *STL-QPSR*
  34(4) (1993): the knock of the key and the blow on the frame, *Full*'s knock.
- **The owner's research**, 7 Dec (`web/docs/listening/lead-over-bed/piano2/research.md`): the rank
  of what to build by what it gives for its cost, and the case for fitting the felt to contact times.
- **Anders Askenfelt and Erik V. Jansson** (above), as given in Askenfelt's *Five Lectures on the
  Acoustics of the Piano* (KTH): contact times of about 4 ms in the bass, 2 at middle C forte and
  under 1 at the top, varying about 20 per cent from p to ff, the fitted hammer's targets.
- **Julius O. Smith III**, *Physical Audio Signal Processing* (online book), "Piano Hammer
  Modeling": the hammer mass by key, after Stulov, m = 11.074 - 0.074 n + 0.0001 n^2 g, the fitted
  hammer's masses.
- **Werner Goebl, Roberto Bresin and Alexander Galembo**, "Touch and temporal behavior of grand
  piano actions", *JASA* 118(2) (2005): the key reaches the keybed 12 ms after the hammer meets the
  string at 1 m/s and 3 ms before it at 5 m/s, the timing of *Full*'s knock.
- **coopiano** (C++17, MIT, github.com/peterc/coopiano) and its Faust port **faust-coopiano**
  (github.com/sletz/faust-coopiano), by their GitHub owners `peterc` and `sletz`: the closest open analogues, read for method
  only (no code taken). From them: phantoms below G#3, a felt exponent of 2.85 to 3.7 (tried and
  set aside), one string below MIDI 31 and two below 41, and 2.0 per cent of a core a voice as a
  measured cost to set ours against.
Round 3 (7 Dec; "Round 3 of the piano" in the same doc, `web/docs/listening/lead-over-bed/piano3/`):

- **François Rigaud, Bertrand David and Laurent Daudet**, "A parametric model of the piano tuning",
  DAFx-11 (2011): the treble's inharmonicity, B = exp(0.0926 m - 13.64), round 3's *The top's
  stretch*, and the finding that round 1's law gave half of it at C7.
- **Julien Bensa, Stefan Bilbao, Richard Kronland-Martinet and Julius O. Smith III** (above), their
  fitted losses b1 at C2, C4 and C7 (via the research): the fundamental's fall the top was measured
  against, 80 dB/s at C7.
- **coopiano** (above): its board of 732 poles in four bridge regions, the cost against which round
  3's 256-mode board was set, and its treble voicing (felt hardened by 10^4 over the top three
  octaves), which *Voiced top* follows in kind.

Round 4 (7 Dec; "Round 4 of the piano" in the same doc, `web/docs/listening/lead-over-bed/piano4/`, after
the owner's second research, `piano4/research.md`):

- **Harvey Fletcher, E. Donnell Blackham and Richard Stratton** (above), Tables I to III: A0's and G1's
  fundamentals 23 and 26 dB under their strongest partials, G2's level with them, round 4's bass targets.
- **Hideo Suzuki**, "Vibration and sound radiation of a piano soundboard", *JASA* 80(6) (1986): the
  board's radiation "very low below 80 Hz", the radiation weighting on the board's modes.
- **Werner Goebl and Roberto Bresin**, "Measurement and reproduction accuracy of computer-controlled
  grand pianos", *JASA* 114(4) (2003): higher notes louder at the same velocity, the per-key trim.
- **Julien Bensa, Stefan Bilbao, Richard Kronland-Martinet and Julius O. Smith III** (above), Eq. 37 and
  Table I: each partial's loss across the keyboard, round 4's top and its halo.
- **Anders Askenfelt** (above), "Observations on the transient components of the piano tone": the frame
  and keybed's resonances at 95, 100 and 330 Hz, the frame bank.
- **Alexander Galembo**, "Quality of treble piano tones", SMAC 03 (2003): treble quality as a knock
  competing with the tone, why the knock goes to the top.
- **Chris Haigh, John Dunkerley and Mark Rogers**, *Classical Recording: A Practical Guide in the Decca
  Tradition*, Routledge/AES (2021), ch. 5: G#6 to C8 undamped (the halo's range), and a grand having "no
  obviously clear directional source for any range of notes", why the pan by key went.
- **Balázs Bank, Stefano Zambon and Federico Fontana** (below): radiation as a stage after the string, not
  more loss on it, and the halo driven from the board as their secondary resonators are.
- **Alan Blumlein** (under stereo, below): mid and side, L = M + S and R = M - S, the stereo of round 4.

Round 5 (7 Dec; "Round 5 of the piano" in the same doc, `web/docs/listening/lead-over-bed/piano5/`):

- **Robert Bristow-Johnson**, "Cookbook formulae for audio EQ biquad filter coefficients" (the Audio EQ
  Cookbook): the constant-peak band pass, three in series a third of an octave wide, with which the side's bound
  reads each band of the mid and the side (and the high and low passes of rounds 4 and 5).
- **Julien Bensa et al.** and **Chris Haigh, John Dunkerley and Mark Rogers** (above, round 4): the losses the top
  is fitted to key by key, and the undamped strings the halo keeps, less the struck key's own.

Round 6 (7 Dec; "Round 6 of the piano", section C, after the owner's third research, `piano6/research.md`):

- **Heidi-Maria Lehtonen, Henri Penttinen, Jukka Rauhala and Vesa Välimäki**, "Analysis and modeling of piano
  sustain-pedal effects", *JASA* 122(3) (2007), and **Richard Parncutt and Werner Goebl**'s summary of it in the
  *Oxford Handbook of Music Performance* (2022): the pedal lengthens the middle register's decay by 2 to 5 s and
  barely the bass's or treble's, and raises the residual; the pedal study's targets.
- **Stefano Zambon, Heidi-Maria Lehtonen and Balázs Bank**, "Simulation of piano sustain-pedal effect by parallel
  second-order filters", DAFx-08: the string register as a bank of resonators, the design of the pedal's bank.
- **Bruno H. Repp**, "Acoustics, perception, and production of legato articulation on a computer-controlled grand
  piano", *JASA* 102(3) (1997): post-release decay about half a second, the bank's damped T60.
- **Werner Goebl and Roberto Bresin** (above, round 4): the Bösendorfer SE map, MIDI = 52 + 25 log2(FHV), variant v;
  and **Werner Goebl, Roberto Bresin and Alexander Galembo** (above): the register maxima that cap it.
- **Antoine Chaigne and Anders Askenfelt** (above): repeated notes by putting the hammer back and keeping the string,
  the re-strike.
- **O. L. Railsback**, *JASA* (1938), and **François Rigaud, Bertrand David and Laurent Daudet**, "A parametric model
  and estimation techniques for the inharmonicity and tuning of the piano", *JASA* (2013): the stretch curve's size
  (about -30 to +30 cents), against which the model's own 2:1 stretch is set.

Round 7 (7 Dec; "Round 7 of the piano", the bass):

- **Daniel A. Russell and Thomas D. Rossing**, "Testing the nonlinearity of piano hammers using residual shock
  spectra", *Acustica* 84 (1998), via the owner's second research: the bass hammer's bandwidth law, 763 v^0.41 Hz,
  against which our bass's brightness by touch is measured.
- **Alexander Galembo, Anders Askenfelt, Lola L. Cuddy and Frank A. Russo**, "Effects of relative phases on pitch and
  timbre in the piano bass range", *JASA* 110 (2001): a grand's A0 with over a hundred partials to 4-5 kHz, the bass
  diagnostic's strike measure; and Galembo and Askenfelt's A0 inharmonicity of 1.6e-4 on a concert grand, change i.
- **Harvey Fletcher, E. Donnell Blackham and Richard Stratton** and **Julien Bensa et al.** (above): the bass's
  fundamental against its partials and its losses per partial, the diagnostic's other targets.

Round 9 (7 Dec; "Round 9 of the piano", the board rebuilt, after the owner's fourth research,
`web/docs/listening/lead-over-bed/piano9/research.md`):

- **Kerem Ege, Xavier Boutillon and Marc Rébillat**, "Vibroacoustics of the piano
  soundboard: (Non)linearity and modal properties in the low- and mid-frequency ranges", *J. Sound Vib.* 332(5) (2013):
  the board's loss factor, 1 to 3 per cent with no trend, the flat 2 per cent of change 1; its modal density and overlap.
- **Kerem Ege and Xavier Boutillon**, "Vibrational and acoustical characteristics of the piano soundboard", ICA 2010, and
  "Synthetic description of the piano soundboard mechanical mobility", ISMA 2010: the rib waveguides above 1.1 kHz, and
  the mean bridge impedance of about 10^3 kg/s with its ±10-15 dB, the board's validation.
- **Xavier Boutillon and Kerem Ege**, "Vibroacoustics of the piano soundboard: Reduced models, mobility synthesis, and
  acoustical radiation regime", *J. Sound Vib.* (2013): a localised mode over the inter-rib region of the drive point and
  its two neighbours, the plate drive above f_g.
- **Xavier Boutillon, Kerem Ege and Stephan Paulello**, "Comparison of the vibroacoustical characteristics of different
  pianos" (2012): the Steinway D's 17 ribs at 12.7 cm and f_g of 1355 Hz, the plate drive's layout.
- **Antoine Chaigne, Benjamin Cotté and Roberto Viggiano**, "Dynamical properties of piano soundboards", *JASA* 133(4)
  (2013): the treble bridge rigid below 300 Hz, localisation above 1.0-1.2 kHz, rib spacing's scatter.
- **Benjamin Elie, Benjamin Cotté and Xavier Boutillon**, *Acta Acustica* 6:30 (2022), doi:10.1051/aacus/2022024 (an
  FEM of a Steinway-D-like board): the bass bridge's keys about 10 dB lower in mobility, and lower mobility
  where a string sits on a rib, the plate drive's map.
- **Robert J. Conklin**, "Design and tone in the mechanoacoustic piano, Part II", *JASA* 100(2) (1996): a concert grand's
  first board modes, about 60 Hz assembled, the allocation's floor.
- **Nicholas Giordano**, "Mechanical impedance of a piano soundboard", *JASA* 103(4) (1998), and **Klaus Wogram**,
  "Acoustical research on pianos, Part I", *Das Musikinstrument* 24 (1980): the measured bridge impedances the
  validation is set against.
- **Juliette Chabassier, Antoine Chaigne and Patrick Joly**, "Modeling and simulation of a grand piano", *JASA* 134(1)
  (2013): 2400 modes for a Steinway D's board, against which 256 is a budget.
- **Manfred R. Schroeder and B. F. Logan**, "'Colorless' artificial reverberation" (1961), via **Julius O. Smith III**'s
  CCRMA notes: the modal overlap under which single modes stand out, the allocation's µ of one.
- **Balázs Bank, Stefano Zambon and Federico Fontana** (below) and **Stefano Zambon**, SMAC 2013: the per-region and
  common-pole alternatives the rank-K drive was chosen over.
- **Werner Goebl et al.** (above), **Slade et al.**, *Psychology of Music* (2023), and **Goncalves**, LSU (2014):
  a key's loudness repeatable to half a dB and the piano's loudness JND of 0.7-1.2 dB, the voicing trim's 1 dB target.

Round 10 (7 Dec; "Round 10 of the piano", voicing across touch and the bass):

- **Donald E. Hall and Anders Askenfelt**, "Piano string excitation V: Spectra for real hammers and strings", *JASA* 83(4)
  (1988), as Daniel Russell's notes on the nonlinear hammer give it: exponents of 2.2 to 3.5 for hammers taken from pianos,
  the range the bass felt is fitted in; and **Nicholas Giordano** (above), the exponent rising from about 2 in the bass to
  4 at the top.
- **Anatoli Stulov** (above): eps near 0.9, the refitted bass felt's hysteresis.
- **Daniel A. Russell and Thomas D. Rossing** (above, round 7): the bandwidth law the bass hammer is held to, which it meets.
- **Lothar Cremer, Manfred Heckl and Bjorn A. T. Petersson**, *Structure-Borne Sound* (Springer, 3rd ed. 2005), after
  Heckl: a point-driven plate below coincidence radiates a power independent of frequency, against which the board's mean
  response was found to fall about 7 dB an octave (study 2b).
- **Julien Bensa et al.** (above): the bass's upper partials' losses, the bridge share's target (change 3).

Round 10, the hammer (7 Dec; after the owner's hammer research, `web/docs/listening/lead-over-bed/piano10/research-hammers.md`):

- **Anatoli Stulov**, "Physical modelling of the piano string scale", *Applied Acoustics* 69 (2008): the only A0-C8 hammer
  set, laws for the mass, the static stiffness Q0, p and the retarded time alpha of his three-parameter felt, the research
  hammer's backbone; and "Experimental and computational studies of piano hammers", *Acta Acustica united with Acustica*
  91 (2005): voicing lowers the stiffness and changes p for good, the reason the backbone is refitted to voiced hammers.
- **Daniel A. Russell and Thomas D. Rossing** (above): their Table I of f_max = a v^b for a voiced Steinway D's hammers,
  A0 to F7, the research hammer's fit; their "up to 50 partials" at A0, one of the bass's two targets.
- **Juliette Chabassier, Antoine Chaigne and Patrick Joly** (above), Table III, and **Juliette Chabassier and Marc
  Duruflé**, "Physical parameters for piano modeling", INRIA RT-0425 (2012): a Steinway D's strike ratios, 0.129 to
  0.120, the research hammer's strike points with Stulov's Estonia data.
- **Donald E. Hall**, as the research quotes him (no paper named): technicians voice stiffness within 5 to 10 per cent,
  the scatter study; and multiple contacts in the bass
  (**Anders Askenfelt and Erik V. Jansson**, "From touch to string vibrations. III", *JASA* 93 (1993)), the re-contact hold.
- **Jim Woodhouse**, *Euphonics* (online), section 12.2: Chaigne and Askenfelt's K and p at C2, C4 and C7 as quoted, the
  check on round 2's values (their masses, which round 1's code carries, are unverified secondhand figures).
- **The Renner and Baldassin voicing guide** and **US patent 7,196,257**: voicing at two dynamics, pp at the crown and ff
  at the shoulders, the two-anchor voicing of change 1b.

Round 11 (7 Dec; "Round 11 of the piano", how the sound reaches the listener, after the owner's research,
`web/docs/listening/lead-over-bed/piano11/research-radiation.md`):

- **Neville H. Fletcher and Thomas D. Rossing** (above), ch. 7, "Line sources", and **Gabriel Weinreich** in Askenfelt's
  *Five Lectures*: the strings' own radiation negligible, why the direct path goes to -25 dB (change 1).
- **Hideo Suzuki** (above, round 4), "Vibration and sound radiation of a piano soundboard", and **Nicholas Giordano**,
  "Sound production by a vibrating piano soundboard: experiment", *JASA* 104 (1998): the board's radiation efficiency and
  p / v_b by frequency, change 2's curve.
- **Jurgen Meyer**, *Acoustics and the Performance of Music* (Springer), via **Hugh Robjohns**, "Recording Real Pianos",
  *Sound On Sound* (May 1999): directivity by band and lid state, and the listening points (change 3).
- **Eddy B. Brixen (DPA Microphones)**, "Deep dive: Piano sound fields and miking implications": the coherence of a close
  pair by spacing along the strings, the level by lid stick, the coherence table and the lid's levels.
- **Manuel Brandner et al.**, DAGA 2020: open and closed lid patterns, heard as clearly different (change 4).
- **Federico Fontana, Hanna Jarvelainen, Stefano Papetti and Yuri De Pra**, *JASA* 156(1) (2024), and **Fontana et al.**,
  SMC 2018: notes localised by key noise alone, at the player; why the knock path is placed by key (change 5).
- **Harvey Fletcher, E. Donnell Blackham and Richard Stratton** (above): hammer impact and damper noise among what gave a
  synthesis away, the release noise of change 5.
- **Anatoli Stulov**, SMAC 03 (2003), as the research quotes it: four makers' new hammers of one size differing 2.7 times in
  stiffness at one key, the published spread the darker bass steps (change 0b) are measured against; and **Daniel A. Russell
  and Thomas D. Rossing** (above): unvoiced soft hammers lower in f_max, the darker end of that spread.
- **Anders Askenfelt** (above), "Observations on the transient components of the piano tone": the structure-borne knock
  about 40 dB under the string partials, with resonances near 95, 100 and 330 Hz, the scale on which the thump the owner
  heard was found 6 to 16 dB too loud (the update's 0a).

The knock (8 Dec; the owner's research, `web/docs/listening/lead-over-bed/piano11/research-knock.md`, kept for round 12):

- **Anders Askenfelt** (above), "Observations on the transient components of the piano tone": the knock at the bridge
  about 40 dB under the partials at C4 only, the touch precursor 25 dB under the string precursor, the keybed's 95 and
  330 Hz, the rim's 250 Hz and the key's 290 and 440 Hz; and **Askenfelt and Jansson** (above): the key bottoming after
  the strike at p, with it at mf, before it at f.
- **Mark Keane**, *Applied Acoustics* 68(10) (2007), and **Keane and John Dodd**, *Acta Acustica* 97(4) (2011): eight
  pianos' knock spectra barely differing from note to note, flat to 800 Hz then falling 12 dB an octave, the keybed as
  its source.
- **Werner Goebl, Roberto Bresin and Alexander Galembo**, *JASA* 118(2) (2005), and **Goebl, Bresin and Ichiro
  Fujinaga**, *JASA* 136(5) (2014): the key bottom's timing against the strike by touch, and key-bottom and finger-key
  sounds heard; **Hiroshi Kinoshita et al.**, *JASA* 121(5) (2007): touch noise's level and lead.
- **Harold A. Conklin**, in Askenfelt's *Five Lectures* (above): hammers from 11 g to 3.5 g and the shank's mode near
  260 Hz from A4 up; **Klaus Wogram**, the same book: a concert grand's first board mode at 62 Hz.
- **Federico Fontana et al.** (above), *JASA* 156(1) (2024): keys placed by their action noise alone, the knock as a cue
  to where a key is.
- **Ingolf Bork, Harald Marshall and Jurgen Meyer**, *Acustica* 81 (1995), and **Bork**, AES 4158 (1996): impact noise
  from the frame's and board's modes; **Kerem Ege, Xavier Boutillon and Marc Rebillat**, *J. Sound Vib.* 332(5) (2013):
  the board's modal overlap by frequency; **Alexander Galembo** (above): treble quality as knock against tone.
- **Julius O. Smith and Scott Van Duyne** (ICMC 1995), **Balazs Bank and Laszlo Sujbert** (DAFx-02) and **Bank, Zambon
  and Fontana** (above): how synthesizers carry the knock.

The player's seat (8 Dec; the owner's research, `web/docs/listening/lead-over-bed/piano12/research-player.md`, round 12's
first change):

- **Ingolf Bork**, "Grand piano and upright piano: differences in sound and radiation", ISMA 1997, and **Klaus Wogram
  and Mori**, ASA 146 (2003): the player of a grand sits in a radiation minimum, with less of the upper octaves.
- **Jos Wulfrank**, "The Acoustics of Beethoven's Hearing Machine" (2017): a lid moves the level at the player by about
  1 dB in every octave, the test the lid at the player is held to.
- **Hideo Suzuki** (above), **Kerem Ege and Xavier Boutillon** (above, with **Bertrand David**): the board radiating
  efficiently above about 1.4 to 1.5 kHz, its ribs making waveguides above about 1.1 kHz, why a 23 to 25 dB loss at the
  player is too large; **Nicholas Giordano** (above): p / v falling gently above 5 kHz.
- **Antoine Chaigne, Benjamin Cotte et al.**, *JASA* 133 (2013): localisation between the ribs broadening the board's
  directivity, the high band's spread.
- **Manuel Brandner et al.** (above) and **Rolf Bader, Florian Pfeifle and Niko Plath** (ASA 2014): where a grand's
  treble goes, upward and toward the lid side.
- **Niko Plath, Rolf Bader et al.**, "Influence of Playing on the Tonal Characteristics of a Concert Piano", ISMA 2019
  (Zenodo 3271370): a dummy head at the player in an anechoic room, to measure against only; and **BiVib** (above).
- **Lei Shao, Aaron Williamon and George Waddell**, *Frontiers in Psychology* 17 (2026): pianists translating bench
  sound to the hall; and **Modartt**'s Pianoteq manual: microphones and a dummy head computed from the board.

Brightness with touch and from key to key (8 Dec; the owner's research, `web/docs/listening/lead-over-bed/piano12/research-brightness.md`,
for round 13):

- **Donald E. Hall and Anders Askenfelt**, "Piano string excitation V", *JASA* 83 (1988), and **Hall** in Askenfelt's *Five
  Lectures* (above): string spectra steeper than 12 dB an octave, much more so at pianissimo; harsh hammers have smaller
  exponents; voicing holds stiffness within 5 to 10 per cent.
- **Anders Askenfelt and Erik V. Jansson** (above, and "From touch to string vibrations III", *JASA* 93, 1993): contact
  times of about 4, 2 and under 1 ms, plus or minus 20 per cent over p to ff, the string's spectral limit by register, a
  33 dB dynamic span.
- **Antoine Chaigne and Anders Askenfelt** (above, II, *JASA* 95, 1994): the force spread over a short string segment.
- **Julien Bensa, Olivier Gipouloux and Richard Kronland-Martinet**, *JASA* 118 (2005), and **Bensa, Stefan Bilbao et al.**,
  *Acta Acustica* 91 (2005): hammer parameters refitted by tristimulus, and a finite-difference string segment at the
  hammer; **Stephen Birkett**, *JASA* 133(4) (2013): hammer speeds over eight levels.
- **Anatoli Stulov** (above, 2005 and 2008): the hysteretic felt's laws by key and the conflict in its two alpha fits;
  **Nicholas Giordano and J. P. Winans**, *JASA* (2000): whether a power law makes sense.
- **Balazs Bank and Laszlo Sujbert**, *JASA* 117 (2005), and **Juliette Chabassier, Antoine Chaigne and Patrick Joly** (above,
  2013): phantom partials growing as the square of the amplitude, and the nonlinear string.
- **Kerem Ege, Xavier Boutillon and Marc Rebillat** (above) and **Boutillon and Ege**, *JSV* 332(18) (2013): a board's loss
  factor of 2 per cent, its modal overlap, localisation between ribs over 1.1 kHz, the mean-value drive; **Eugen
  Skudrzyk**, *JASA* 67 (1980): the mean-value mobility; **Wogram** and **Giordano** (above): the bridge's mean impedance.
- **Mark Keane**, *NZ Acoustics* 17(4) (2004): neighbouring notes' centroids 12 per cent apart on average, 30 at most, the
  target for key-to-key brightness; **Harold A. Conklin**, US patent 4,602,548 (1986): a mass at the bass break to even
  neighbouring notes' timbre.

The near-field room (8 Dec; the owner's research, `web/docs/listening/lead-over-bed/piano13/research-room.md`, round 13's
third change; its lid numbers are Meyer's second-hand and its reflection tables image-source model, not measurement):

- **Pavel Zahorik**, "Direct-to-reverberant energy ratio sensitivity", *JASA* 112(5) (2002), and **Erik Larsen, Nandini Iyer,
  Charissa Lansing and Albert Feng**, *JASA* 124(1) (2008): D/R thresholds of 5 to 6 and 2 to 3 dB, the room's tolerances.
- **Anders Christian Gade**, *Springer Handbook of Acoustics*, ch. 9: when a reflection is heard and when it colours, EDT's
  limen, a chamber hall's T, EDT and C80, the stage's support.
- **Fabian Brinkmann, Hannes Gamper, Nikunj Raghuvanshi and Ivan Tashev**, AES 148 (2020), paper 10380: six first-order
  reflections and a stochastic tail are enough.
- **Benoit Alary, Archontis Politis and Vesa Valimaki**, DAFx-17, and **Matti Karjalainen and Hanna Jarvelainen**, AES 30th
  Conference (2007): velvet noise for a decorrelated early tail, and its density; **Juergen Meyer**, 1965 and his book (above),
  as quoted: a closed lid 1 to 2 dB down, the half stick's dulling, the directivity factor; **Robjohns** (above).
- **Brandner et al.** (above) and **Bork** (above): the floor's doubling and the faces' cancellation in the board's plane.
- **Leo Beranek / ISO 3382-1** and **Michael Barron and L.-J. Lee**, *JASA* (1988): the room measures and the revised theory;
  **Lane and Mikeska**, *JASA* 27(6) (1955), and Lamberty: practice rooms' reverberation; **Gloria Dal Santo, Karolina
  Prawda, Sebastian Schlecht and Valimaki**, *EURASIP JASM* (2025), and **Fritz Menzer and Christof Faller**, AES paper 7765
  (2009): colourless small networks and frequency-dependent interaural coherence.

The lid (8 Dec; the owner's research, `web/docs/listening/lead-over-bed/piano11/research-lid.md`, kept for round 12 and not
yet acted on):

- **Jurgen Meyer**, *Acoustics and the Performance of Music* (Springer, 5th ed. 2009), section 4.5, via **Hugh Robjohns**
  (above): the lid's lobes, its shadow and its baffle at 250 Hz by lid position, the research's backbone.
- **Eddy B. Brixen (DPA Microphones)** (above): a closed lid passes about 10 dB less above 200 Hz and up to 5 dB more
  below, the leaky barrier.
- **Manuel Brandner, Nils Meyer-Kahlen and Matthias Frank**, "Directivity pattern measurement of a grand piano for
  augmented acoustic reality", DAGA 2020 (above): open and closed alike at 500 Hz and 1 kHz, different at 3 kHz.
- **Wei Tan, Antoine Chaigne and Antonio Acri**, *Applied Acoustics* 140 (2018): the lid the largest contributor above
  1661 Hz on a Bösendorfer, by operational transfer path analysis; and **Mark Keane**, Acoustics 2006 (Auckland): case
  panels 20 dB under the board, over 90 per cent reflected by a lid.
- **Harold A. Conklin**, US patent 4,211,142 (1980), "Sound reflector for grand pianos": the open lid reducing the
  cancellation between the board's faces, why a lid removed thins the bass.
- **Jens Holger Rindel**, the diffraction limit of a finite reflector: the open lid's reflection from about 130 Hz.
- **Antoine Chaigne**, CCRMA STAN-M-119 (2004): coupling to an air cavity as the main perturbation of a guitar's modes,
  the case for modelling the closed lid's cavity.
- **Stefano Papetti, Federico Avanzini and Federico Fontana**, BIVIB, DAFx-18 (2018), CC BY-NC-SA, and the
  **Cambridge-MT** "Acoustic Grand Piano" multitrack: lid closed, open and removed recordings, to measure against only,
  never shipped.
- **Modartt** (Pianoteq's manual and forum), **Casio**'s Lid Simulator, US patent 7,999,163 (lid masses) and the
  Routledge *Classical Recording: A Practical Guide in the Decca Tradition*, ch. 5: how others present and model the lid.

Round 14 (8 Dec; `web/docs/listening/lead-over-bed/piano14/`, on the owner's research above):

- **Antoine Chaigne and Anders Askenfelt** (above): their hammer masses (2.97 g at C4) against PASP's two to three times
  heavier ones, the direction round 14's lighter hammer went when the strings, not the felt, were found to end a hard blow's
  contact; **Anders Askenfelt and Erik V. Jansson** (above): the contact time held at mf as the hammer was lightened.
- **Manfred R. Schroeder**, "Die statistischen Parameter der Frequenzkurven von grossen Räumen", *Acustica* 4 (1954), and
  with **Heinrich Kuttruff**, *JASA* 34 (1962): a response summed from many overlapping modes of random sign is
  Rayleigh-distributed, about 5.6 dB about its mean - why the board's random-sign treble stepped 15 dB and more from key to
  key, and why a sum of same-signed residues (the drive point's) does not.
- **Robert Bristow-Johnson**, "Cookbook formulae for audio EQ biquad filter coefficients": the room's shelves by tap
  class, in place of a first-order split that leaked past its gain.
- **Harold A. Conklin** (above, US patent 4,602,548) and **Boutillon and Ege** (above): makers even neighbouring keys'
  tone, the licence for voicing each key's treble rather than leaving a step the board's low modes make.

- **Balázs Bank, Stefano Zambon and Federico Fontana**, "A Modal-Based Real-Time Piano
  Synthesizer", *IEEE Transactions on Audio, Speech, and Language Processing* 18(4) (2010): the
  cheaper way to sympathetic resonance, named as the way down if its cost matters.

Round 15 (8 Dec; `web/docs/listening/lead-over-bed/piano15/`, the pedal on round 6's research):

- **Heidi-Maria Lehtonen, Anders Askenfelt and Vesa Välimäki**, "Analysis of the part-pedaling effect in the piano",
  *JASA* 126(2) (2009): a half-pedalled tone's three stages (a fast first fall, a slow middle, a late fall), the
  part-pedal check; **Lehtonen et al.** (2007, above, round 6): the full pedal's 2 to 5 s in the middle and under 10
  per cent at the ends, which the pedal bank's level and corner were set by.
- **Balázs Bank, Stefano Zambon and Federico Fontana** (above): a shared sympathetic bank, stretched and run below the
  voices' rate, its partials grown from the halo; **Zambon, Lehtonen and Bank** (above): the strings as a bank of
  resonators.
- **Gabriel Weinreich** (above): una corda as the struck pair's coupling changed - fewer strings struck, less beating
  and a relatively larger aftersound, the una corda check.
- **Bruno H. Repp** (above): the damper's fall in about half a second, the landing's time.
- **Siegfried Linkwitz and Russ Riley** (above): the four-pole split at 0.7 of each key's fundamental, which takes the
  knock's thump out of a key's loudness trim without the phase error of a low pass subtracted from the sound.
- **Robert Bristow-Johnson** (above): the brightness anchor's high shelf at 1.8 kHz and low shelf at 300 Hz.

Round 16 (9 Dec; `web/docs/listening/lead-over-bed/piano16/`, its brief `research.md` checked against the papers):

- **Heidi-Maria Lehtonen, Henri Penttinen, Jukka Rauhala and Vesa Välimäki** (2007, above): the pedal's two measures that
  the model is now held to - the residual (the struck key's partials cancelled), 1 s from 110 ms after the strike, rising 5
  to 30 dB on Bark bands 1 to 14 and falling to about nought by 2.5 kHz; and the struck strings damped under the pedal,
  about -30 dB for the lowest tones and -45 for the highest - and the listeners' "regular and metallic" synthetic pedal
  in the middle register, which the bank's strings in pairs answer.
- **Heidi-Maria Lehtonen**, *Analysis, perception, and synthesis of the piano sound* (doctoral thesis, Helsinki
  University of Technology, 2010): the thesis and its six papers, read on aaltodoc to check the brief's tags; the damper's
  nonlinear limit exciting missing modes in the bass (not modelled this round).
- **Balázs Bank and Heidi-Maria Lehtonen**, "Perception of longitudinal components in piano string vibrations", *JASA
  Express Letters* 128(3) (2010): audible up to C5 at fortissimo, subtle from A3 - so C5's knock was checked for them
  (the model has none above G#3).
- **Alexander Stulov, Vesa Välimäki and Heidi-Maria Lehtonen** (2012) and **Lehtonen, Askenfelt and Välimäki** (2009,
  above): the damper chokes the string and moves its energy up while it rubs, rather than adding a sound of its own -
  the reason round 15's landing burst and rub buzz were taken out.
- **ISO 226:2003**, *Normal equal-loudness-level contours*: the knock's loudness by band; **Eberhard Zwicker**'s critical
  bands (the Bark scale) and sone; **Ernst Terhardt** (1979), the masking's spread over the Bark scale; **James D.
  Johnston** (1988), a tone masking a noise 14.5 + z dB under it - the knock measure's masking.
- **Stefano Zambon, Heidi-Maria Lehtonen and Balázs Bank** (2008, above): coupling that differs string to string, tried as
  a scatter on the bank's strings; it made the bed no less regular, so it is not in the model.
- **Gabriel Weinreich** (above): the unison's mistuning, which the bank's strings now have as pairs, so the pedal's bed
  beats as the struck strings do.
Round 17 (9 Dec; `web/docs/listening/lead-over-bed/piano17/`, its brief `research.md`):

- **Cumhur Erkut, Vesa Välimäki, Matti Karjalainen and Mikael Laurson**, "Extraction of physical and expressive parameters
  for model-based sound synthesis of the classical guitar", AES 108th Convention, preprint 5114 (2000), §3.1, and **Mikael
  Laurson, Erkut, Välimäki and Mika Kuuskankare**, *Computer Music Journal* 25(3) (2001): a damped string's loop filter
  changed by its gain alone, its coefficient kept - the diagnosis (`lpfix17`) that found the squeak.
- **Julius O. Smith III**, the CCRMA pages on the two-zero (symmetric FIR) string damping filter: a loop filter whose delay
  does not move with its brightness - round 17's damper.
- **Hanna Järveläinen**, *Perception of attributes in real and synthetic string instrument sounds* (doctoral thesis, HUT,
  2003), with Järveläinen and Välimäki (ICMC 2001): about 0.1 ERB for an initial pitch glide in a string tone - the bound the
  squeak's check is set well under.
- **Brian R. Glasberg and Brian C. J. Moore** (1990): the ERB, by which that threshold is in cents.
- **Jyri Pakarinen**, flageolet tones (EUSIPCO 2005) and dissertation (TKK, 2008): a point damper inside the string, not tried.
- **Donald E. Hall**, "The hammer and the string", in Askenfelt (ed.), *Five Lectures on the Acoustics of the Piano* (KTH,
  1990), and the brief's toy hammer after him: a felt change moves soft blows most - the brightness control as the felt's K.

Round 24 (9 Dec; `web/docs/listening/lead-over-bed/piano24/research.md`, which says how each number was reached - search
extracts and later papers' accounts, the primary pages not being reachable from the session):

- **Anders Askenfelt**, "Observations on the transient components of the piano tone" (above): the touch-dependent noises
  (finger-key and key bottom) about 25 dB under the touch-independent string precursor, the structure's resonances
  (soundboard about 100 Hz, keybed 95 and 330, rim 250) as the thump - round 24's keybed knock lowered to 25 dB under the
  string's onset (`kk=-2.69`) and its thump kept under 330 Hz (`thumplp24`).
- **Anders Askenfelt and Erik V. Jansson** (above) and **Werner Goebl, Roberto Bresin and Alexander Galembo** (above): the
  keybed reached 12 ms after the string is struck at 1 m/s and 3 ms before at 5 m/s, for the keybed knock's timing (`kkt24`).
- **Anders Askenfelt and Alexander Galembo**, "The touch precursor of the piano tone", *JASA* 100(4) Suppl. 2779 (1996,
  abstract): the finger-key precursor, only in a struck touch, longer as the level falls - which this model does not have.
- **Werner Goebl, Roberto Bresin and Ichiro Fujinaga**, "Perception of touch quality in piano tones", *JASA* 136(5) (2014),
  and **Goebl and Fujinaga**, "Do key-bottom sounds distinguish piano tones?", ICMPC 10 (2008): listeners tell touches apart
  by their finger-key noise - why the precursor is named as the missing part.
- **Federico Fontana, Hanna Järveläinen, Stefano Papetti and Yuri De Pra**, "Acoustic cues of keyboard mechanics enable
  auditory localization of upright piano tones", *JASA* 156(1) (2024): the precursor about 20 to 25 ms long, with a thud from
  the keybed.
- **Lawrence Fritts, University of Iowa Electronic Music Studios**, *Musical Instrument Samples* (theremin.music.uiowa.edu),
  the Steinway & Sons model B, recorded 2001, every note at pp, mf and ff: read for diagnosis only (`piano24/diag24.py`), outside the
  repository and deleted after. It showed which parts of our onset differ from a real one's - the thump's level and its trend across the
  register, the partials' start, the bite's arrival. Nothing was derived from it and none of its audio is in the repository.

Round 25 (9 Dec; `web/docs/listening/lead-over-bed/piano25/`):

- **Anders Askenfelt**, "Observations on the transient components of the piano tone" (above): the structure's resonances in the bridge's
  vibration - the soundboard about 100 Hz, the keybed 95 and 330, the rim 250 - the frequencies of the rebuilt thump's bank (`thump25`).
- **Lothar Cremer, Manfred Heckl and Björn A. T. Petersson**, *Structure-Borne Sound* (Springer, 3rd ed. 2005): an infinite plate's
  driving-point mobility, real and flat in frequency, which a finite plate's tends to over its modal overlap - the reasoning behind
  `bite25`, the board's high band without its modes' build-up (which turned out not to be the cause).

Round 28 (9 Dec; `web/docs/listening/lead-over-bed/piano28/`):

- **Robert Bristow-Johnson** (above), the cookbook's peaking EQ: rung 2's dip fill, one filter at the listening point whose centre, gain
  and Q are read off our own board model's response (`fill28.py`), not from any recording.

Round 29 (10 Dec; `web/docs/listening/lead-over-bed/piano29/`):

- **Lothar Cremer, Manfred Heckl and Björn A. T. Petersson** (above): modal overlap - a band's modes broadened until they overlap smooth
  its response - the reasoning behind round 29's board loss near 500-600 Hz, which measured otherwise at C5 (its dip a cancellation between
  modes of opposite sign, which broader modes deepen).

Round 30 (10 Dec; `web/docs/listening/lead-over-bed/piano30/`):

- **Lord Rayleigh**, *The Theory of Sound* (1877-78), the baffled-plate integral already behind round 11's listening points (`plate11.py`):
  `plate30.py` sums its complex pressures over 33 points filling a ball of 5 or 10 cm radius, the listener averaged over a small area. It
  moved no key's dip, since C5's is in the board's drive, not at the ear.
- **Manfred R. Schroeder**, "Die statistischen Parameter der Frequenzkurven von grossen Räumen", *Acustica* 4 (1954) (in English, *J. Audio Eng. Soc.* 35,
  1987), and **Schroeder and K. H. Kuttruff**, "On frequency response curves in rooms", *JASA* 34 (1962): a room's response to a held tone
  is a random curve, its deep notches as common as its peaks and about as wide as the inverse of its decay. That reading of B6's knock -
  its fundamental in a notch of our short room tail at the player - and the reason another seed only moves the notches.
- **Frank R. Hampel**, "The influence curve and its role in robust estimation", *JASA* 69 (1974): the median absolute deviation, scaled
  by 1.4826, as a spread that a few outliers do not inflate - the unit of `sweep30.py`'s flags, each measure's own.

Round 31 (11 Dec; `web/docs/listening/lead-over-bed/piano31/`):

- **Harold A. Conklin Jr.**, "Design and tone in the mechanoacoustic piano. Part II. Piano structure", *JASA* 100 (1996): the bass
  bridge as a separate, cantilevered structure from the long bridge - the reading of D2's standout as the model's own break (A0 to D2
  on the bass bridge, D#2 up on the long one), and the reason the blend across it is offered rather than a key's own fix.
- **Anders Askenfelt**, "Measuring the piano" (KTH, Music Acoustics lectures,
  https://www.speech.kth.se/music/5_lectures/askenflt/measure.html): the damper reaching the string some 80 ms after the key is let
  go - what our damper's landing about 100 ms after key-up at E6 matches.
- **Neville H. Fletcher and Thomas D. Rossing**, *The Physics of Musical Instruments* (Springer, 2nd ed. 1998), the piano chapter: the
  top strings left without dampers, ringing until their own losses end them. Piano technicians' damper felts, lighter and smaller up
  the treble (their makers' density ranges, softer felt in the treble than the bass), are the reason for round 31's taper: our dampers
  stopped every string from C4 to E6 in the same 0.12 s. The taper's shape is ours, not measured.
- **D. H. Martin**, "Decay rates of piano tones", *JASA* 19 (1947): the strings' own decay faster up the keyboard - the check on our
  undamped strings, which held, fall in two stages much as E6's below them do.

Round 32 (11 Dec; `web/docs/listening/lead-over-bed/piano32/`):

- **Harold A. Conklin Jr.** (above), the bridge cap's width (about 2 cm in a grand's treble) and the unison's three strings at three
  places along it: the size of `unison32.py`'s spread drive, which at C5's fundamental changes nothing (a unison is a point to a wave
  41 cm long).
- **Robert Bristow-Johnson** (above), the peaking filter again, negative: A2's fix, the board's peak at 219.9 Hz cut at the point.

Round 33 (11 Dec; `web/docs/listening/lead-over-bed/piano33/`, after an independent review, `review33/REVIEW.md`):

- **Gabriel Weinreich** (above): the second stage needs a motion the bridge barely damps. A bass unison's out-of-phase motion is one, but
  at hundredths of a hertz of mistuning it is heard only over tens of seconds (measured here). So each string got its horizontal
  polarisation on the bridge's other direction, which is the second stage switch 39 makes.
- **Kerem Ege, Xavier Boutillon and Marc Rébillat** (above): the board's mean loss factor on an assembled upright is about 2 per cent (1
  to 3), with more only at the lowest resonances, probably the rim. That is the figure switch 40's ladder starts from: the model already
  has it.
- **Hideo Suzuki** (above), as reported by **J. Miranda Valiente, G. Squicciarini and D. J. Thompson** (University of Southampton,
  eprints.soton.ac.uk/497574): 0.032 for the board's first mode and 0.01-0.015 above, and their own range for a finished board in a
  piano, 0.007-0.047. That bounds the ladder: x2 inside it, x3 the review's figure, x5 past it.
- **ISO 226:2003**, the equal-loudness contours (its Table 1 and its formulas): the loudness `measure33.py` reads, at a stated playback
  level, in place of a K-weighted meter that the review showed credits a 110 Hz fundamental the ear barely hears. ISO 532-1 (Zwicker)
  was wanted; its library could not be installed in the session.
- **Julien Bensa et al.** (above) and round 10's measure of them (`piano8/bass8.py`): the upper partials' fall the new bridge is held
  to, against the resistive bridge, which falls 2.5 times faster.


Round 34 (11 Dec; `web/docs/listening/lead-over-bed/piano34/`):

- **Chris Haigh, John Dunkerley and Mark Rogers** (above, round 4): G#6 to C8 undamped on a Steinway D, the halo's range, which puts the
  last damped key at G6. Switch 46 moves `damped()` there from E6.
- **Anatoli Stulov**, the hysteretic felt (above, via round 10's research): a hereditary time of microseconds with eps near 0.9, which
  bounds the smooth hammer law's alpha (5 us, every key).
- **The piano tuner's practice of matching octaves on higher coincident partials** (4:2, 6:3) in the bass, and the Railsback curve it
  makes (general knowledge, not looked up in this session): the rule switch 50's stretch follows, on the model's own B.
- **Ivan Galembo and Anders Askenfelt** (above, via round 7's research): the bass's B the dispersion now reaches, 1.6e-4 at A0.


Round 35 (21 Dec; `web/docs/listening/lead-over-bed/piano35/`):

- **Brian C. J. Moore, Brian R. Glasberg and Thomas Baer**, "A model for the prediction of thresholds, loudness, and partial loudness"
  (J. Audio Eng. Soc. 45(4), 1997), and **Glasberg and Moore**, "Prediction of absolute thresholds and equal-loudness contours using a
  modified loudness model" (JASA 120(2), 2006): the excitation pattern on the ERB scale and the compressive specific loudness
  (C 0.047, alpha 0.2, A 4.62) that `meter35.py` uses in its simplest steady form, so a tone between two third octaves is not counted
  twice, as `measure33.py`'s band-summed sones counted it (C#7 read 8.6 sone dB loud).
- **Roy D. Patterson** and the roex(p) auditory filter (via Glasberg and Moore 1990, above): the filter shape `meter35.py` spreads each
  bin's power with, one ERB wide, symmetric and level-independent.
- **Julius O. Smith III**, digital waveguides (via round 2's string): the hammer's point on a waveguide is a time along the whole loop,
  dispersion and loss filter included, which is what switch 52 restores; and the first-order allpass for its fraction of a sample, as
  the string's tuning already used.


Round 36 (21 Dec; `web/docs/listening/lead-over-bed/piano36/`):

- **Gabriel Weinreich**, "Coupled piano strings" (above): that the imaginary part of the bridge's admittance, not its real part, holds a
  unison's normal modes together where it exceeds the mistuning - the reason round 33's nearly resistive bridge let the unisons beat
  freely into the pedalled tail, and the design of switch 56's reactive bridge (a passive mass-spring-dashpot, resonant at 3 f0).
- **Kerem Ege, Xavier Boutillon and Marc Rébillat** (above): the 1 to 3 per cent spread of the board's loss factor that the model draws
  from, whose bottom the ring on B4 and C5 was found at; switch 54 floors it.

## The screen as memory; scanned synthesis; wave terrain

- **Bill Verplank, Max Mathews and Robert Shaw**, "Scanned Synthesis", ICMC 2000, and **Verplank and
  Mathews**, "The Plank", NIME 2002. A slow dynamic shape read out at audio rate: Scan's ancestor,
  and **Scan String** (`web/docs/scan-string.md`): a ring of masses on springs, pulled by a slow input
  and joined to its neighbours, whose shape is the wave, its upper modes moving faster than its lowest.
  Csound's `scanu` and `scans`. Scan String solves its ring as independent spatial harmonics, the
  textbook diagonalisation of a circulant (shift-invariant) system, each a damped oscillator stepped by
  its exact solution. Built on 4 Dec as round 3's law (f), Drift, on two knobs, String and Pace.
- **Hermann Weyl**, "Über die Gleichverteilung von Zahlen mod. Eins", *Mathematische Annalen* 77
  (1916): the fractional parts of *k* times an irrational fill the unit interval evenly, and the golden
  ratio's do so most evenly of all (the additive recurrence, or Kronecker sequence, of low-discrepancy
  sampling). Scan String spreads its harmonics' rates along that sequence, within three quarters of an
  octave, so no two swing at a simple ratio and their swings never line up into one beat.
- Wave terrain synthesis: **Gold** (1978), **Mitsuhashi**, *JAES* 30(10) (1982), **Borgonovo and Haus**
  (1986); **Stuart James**, "Possibilities for Dynamical Wave Terrain Synthesis", ACMC 2003, and his
  2005 thesis (video feedback as a terrain); **Aaron Anderson**, Terrain (recursive trajectory
  feedback and a spatial compressor). The **Phosphor Loop**'s lineage.
- **James P. Crutchfield**, "Space-Time Dynamics in Video Feedback", *Physica D* 10 (1984).
- **Krzysztof Cybulski**, "Kamer/Ton", NIME 2025: an analogue audio-to-video-to-audio loop.
- **m1el**, woscope and "How to draw oscilloscope lines with math and WebGL": the Gaussian beam and
  brightness falling with beam speed.
- Phosphor decay: the Becquerel (inverse power) law, for example **Lattanzi, Casasanta and Garra**,
  arXiv:2103.05979: **Afterglow**'s kinetics, and since 1 Dec the Delay's **Phosphor** fade, each
  pass's feedback divided by one plus twenty times the returning repeat's level, its rate constant
  fixed at one (the prototypes' round 3, which measured loud and soft trails level there).

## Oscillators, shapes and granular

- **Jari Kleimola, Victor Lazzarini, Joseph Timoney and Vesa Välimäki**, "Vector Phaseshaping
  Synthesis", DAFx-11.
- Polygonal synthesis: **Dominik Chapman and Mick Grierson**, "N-gon waves", ICMC 2014; **Christoph
  Hohnerlein, Maximilian Rest and Julius O. Smith III**, "Continuous Order Polygonal Waveform
  Synthesis", ICMC 2016, and anti-aliasing at DAFx-17.
- **Curtis Roads**, *Microsound* (2001): grains, windows, density.
- **Chris Carlson and Ge Wang**, "Borderlands", NIME 2012; **Diemo Schwarz** et al., CataRT, DAFx 2006
  (Bow and Fence triggering): **Touch**.
- **David Wessel and Matthew Wright**, "Problems and Prospects for Intimate Musical Control of
  Computers", *Computer Music Journal* (2002): the 10 ms latency bound.
- **Paul Nasca**, Paulstretch: the spectral freeze.
- **Julius O. Smith III, Stefania Serafin, Jonathan Abel and David Berners**, "Doppler Simulation and
  the Leslie", DAFx-02.
- **Michael Gerzon**, "Unitary (energy-preserving) multichannel networks with feedback",
  *Electronics Letters* 12(11) (1976).

## Where the sound sits: stereo

Space (30 Nov) is built from three conventions of stereo that are common knowledge rather than
anything we took from a paper; these are where they began, as far as we know.

- **Alan Blumlein**, British patent 394,325 (1931), "Improvements in and relating to
  sound-transmission, sound-recording and sound-reproducing systems". Stereo as sum and difference,
  mid and side: **Width** scales the side and keeps the mid, so the mono sum never changes.
- The sine and cosine (constant-power) pan law, -3 dB at the centre: **Turn** is a rotation of the
  pair, which on a mono source is exactly this pan, held within 45 degrees either way so that it
  stays mono-safe; and **Swing** is it swung by a sine, an auto-pan. Past 45 degrees a rotation
  turns a line towards the side, where it cancels in mono - our own study's -90 dB at 90 degrees
  (`web/docs/listening/plane-space/`).
- **Helmut Haas**, "Über den Einfluss eines Einfachechos auf die Hörsamkeit von Sprache",
  *Acustica* 1 (1951): the precedence effect, a copy a few milliseconds late heard as one sound
  from the earlier side. **Offset** delays the right channel up to 20 ms, which in mono is a comb
  whose first notch is at 1 / (2 × offset), as its line says.

## Products and artists we compared against

- **Modartt Pianoteq**: a physically modelled piano that shows modelling can be good enough to
  play, the bar the lead-over-bed study's piano is set against (5 Dec).
- Frequency shifters and shifting delays: Sonic Charge **Echobode**, Valhalla **FreqEcho** (and Sean
  Costello's writing), Xfer **Serum 2**'s Bode, Ableton **Frequency Shifter**, Full Bucket **Frequency
  Shifter**, Polyverse **Filterverse** (BarberPole), Sinevibes **Whirl**, Iron Ether **Arcing Prisms**,
  the Moog/Bode **1630**.
- Resonators and modal tools: Mutable Instruments **Elements** and **Rings**, Ableton/AAS **Corpus**,
  Madrona Labs **Kaivo**.
- Granular: Mutable Instruments **Clouds** and **Beads**, Make Noise **Morphagene**, Tasty Chips
  **GR-1**, Audio Damage **Quanta**, **Samplr**.
- Slew and inertia: Make Noise **MATHS**, Befaco **Slew Limiter**, Airwindows **Slew** and
  **Acceleration** (Chris Johnson); Jed Margolin and Jürgen Müller on vector-monitor deflection.
- Oscilloscope music: **Jerobeam Fenderson and Hansi Raber** (*Oscilloscope Music*, OsciStudio,
  Oscilloscope!), **James H. Ball**'s osci-render and sosci (the closest X–Y competitor), **Chris
  Allen**.
