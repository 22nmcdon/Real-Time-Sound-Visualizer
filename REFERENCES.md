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

## The screen as memory; scanned synthesis; wave terrain

- **Bill Verplank, Max Mathews and Robert Shaw**, "Scanned Synthesis", ICMC 2000, and **Verplank and
  Mathews**, "The Plank", NIME 2002. A slow dynamic shape read out at audio rate: Scan's ancestor,
  and **Scan String** (`web/docs/scan-string.md`): a ring of masses on springs, pulled by a slow input
  and joined to its neighbours, whose shape is the wave, its upper modes moving faster than its lowest.
  Csound's `scanu` and `scans`. Scan String solves its ring as independent spatial harmonics, the
  textbook diagonalisation of a circulant (shift-invariant) system, each a damped oscillator stepped by
  its exact solution. Built on 4 Dec as round 3's law (f), Drift, on two knobs, String and Pace; on one, String, since 7 Dec.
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
- **Vesa Välimäki and Antti Huovilainen**, "Antialiasing Oscillators in Subtractive Synthesis",
  *IEEE Signal Processing Magazine* 24(2) (2007): **polyBLEP**, the two-sample polynomial correction
  at each step that band-limits the square, saw and pulse (`scope/wave.h`), nought when the step is
  nought, so an LFO's shapes are untouched.
- **Fabián Esqueda, Vesa Välimäki and Stefan Bilbao**, "Rounding Corners with BLAMP", DAFx-16:
  **polyBLAMP**, the same correction one integral up, at the triangle's corners (`scope/wave.h`); its
  scale of 4 was found by measurement here, not taken from the paper.
- **Robert Bristow-Johnson**, "Cookbook formulae for audio EQ biquad filter coefficients" (the music-dsp
  list; now the W3C Audio Working Group's *Audio EQ Cookbook*, the form Web Audio's BiquadFilterNode
  uses): every biquad in the core - the EQ's shelves, mid and cuts (in `scope/plane.h`), the capture
  filter - and the response the voice filter and the EQ are held to in `core/tests/pieces/`.
- **Fredric J. Harris**, "On the Use of Windows for Harmonic Analysis with the Discrete Fourier
  Transform", *Proc. IEEE* 66(1) (1978): the four-term Blackman-Harris window, the spectrogram's (no
  leakage banding under a loud partial) and the oversampler's windowed-sinc taps (`scope/voice.h`).
- **Paul Kellet**, the refined pink-noise filter (posted to music-dsp, kept on musicdsp.org): seven
  one-poles summed, the generator's pink noise (`scope/noise.h`).
- **Tommy Ettinger**, mulberry32 (a public-domain 32-bit generator, 2017): the noise's random numbers,
  written the same in JavaScript and C++ so the core could be held to the page's noise sample for
  sample while the page had an engine (`scope/noise.h`).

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

## The rotary speaker (8 Dec; `web/docs/rotary-speaker.md`, the study `web/docs/listening/rotary/`)

All of these came through the owner's research, `web/docs/research/rotary-and-organ.md`, section 1;
the study used their numbers and laws, never a recording or a response of theirs.

- **Julius O. Smith III, Stefania Serafin, Jonathan Abel and David Berners**, "Doppler Simulation and
  the Leslie", DAFx-02: the Doppler as a delay read at the source's distance over the speed of sound,
  so that the shift is r·ω/c by construction, which the study's Doppler measure holds; the horn's
  measured directivity as mostly a level drop off axis with the top falling faster; and the
  cabinet's reflections as further read points, each with its own Doppler.
- **Henricksen**, on the Leslie speaker, *Recording Engineer/Producer* (April 1981), as the research
  cites it: the 800 Hz, 12 dB an octave crossover the prototype's is; the drum
  doing "probably" nothing under 200 Hz, so the drum's swing starts there; the drum's inertia as why
  it lags the horn.
- **John Fisher's measured Leslie 147**, in the Hammond-Leslie FAQ 1.4.2: the speeds, 48 and 400 rpm
  for the horn and 40 and 342 for the drum, which are the prototype's chorale and tremolo.
- **The Leslie 147 service manual**: the drum slowing to chorale "in approximately five to eight
  seconds", the band the drum's fall is held to.
- **The Leslie 122H/142H owner's manual** (Hammond Suzuki): factory ramps of 1.8 and 2.4 s for the
  horn and 7 and 5.5 s for the drum, one end of the bands the ramps are held to; and an enthusiast's
  stopwatch on a 1967 122 (Organ Forum, "delaware dave") the other.
- **Jyri Pekonen, Tapani Pihlajamäki and Vesa Välimäki**, DAFx-11: the spectral-delay alternative the research weighed and the study did not take,
  since its delay does not follow r·ω/c and so cannot be held to the Doppler measure.
- **Herrera, Hanson and Abel**, AES 127 (2009), preprint 7925, the measured rotating responses of a
  Leslie 44W: the route to measured directivity that the owner's
  rule closes except as numbers to fit; not used.
- **Zach Mishur**, "Miking the Legendary Leslie Tone Cabinet" (Shure): a coincident pair on the horn
  "collapses down to mono perfectly", the case for the coincident default and its mono test.
- **Siegfried Linkwitz**, "Active Crossover Networks for Noncoincident Drivers", *JAES* (1976): the
  Linkwitz-Riley pairs, second order (the crossover) and fourth (the drum's 200 Hz split), each summing
  to an allpass so the bands come back together whole.
- **Jont B. Allen and David A. Berkley**, "Image method for efficiently simulating small-room
  acoustics", *JASA* 65(4) (1979): the image sources the three reflections are.
- **Timo I. Laakso, Vesa Välimäki, Matti Karjalainen and Unto K. Laine**, "Splitting the Unit Delay:
  Tools for Fractional Delay Filter Design", *IEEE Signal Processing Magazine* 13(1) (1996): the
  four-point Lagrange read (`scope/rotary.h`) that takes the horn's and the drum's moving read points
  between samples. The code names Lagrange and no source; this is the standard treatment.

## Products and artists we compared against

- **Modartt Pianoteq**: a physically modelled piano that shows modelling can be good enough to
  play, the bar the lead-over-bed study's piano is set against (5 Dec).
- Multitimbral layering: the performance or combination of a workstation synthesiser - **Korg**'s
  Combinations, **Yamaha**'s Performances - where a sound is chosen into one part of a layer or a
  split rather than built there. The shape of *Load into Lower / Upper* (7 Dec, the lead-over-bed
  study's option 1); the owner's own accident, two instruments on one MIDI input, was the sound.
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
