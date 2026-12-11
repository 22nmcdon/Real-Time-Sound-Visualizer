# The rack (Space & Memory)

The modules, their switches, the Plane's types, the free rack's order, Add, Duplicate and Delete, and each note's Planes.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **Space & Memory is a rack of effect modules** (F5, 7 Nov), one wide
  column top to bottom in the order the engine runs them - to begin with (any
  order under the Plane since R3, below) Plane, Space (30
  Nov: where the sound sits), the EQ (17 Nov: three bands, the same on both
  channels), Phaser, Chorus, Delay, then the
  Reverb (9 Nov; a dashed slot until then) - each a line of icon, name, switch, what it is doing and its
  main knobs, Mix first. Its arrow, shown whether the module is on or off
  (19 Nov: off, only the EQ's showed), opens the rest under it, one module at a
  time, and never switches it on; and, in a rack nobody grew (one of a type at most), the modules
  not open fold to their lines only if the
  tab would scroll with their knobs showing (`fitRack`, F8; while one was open only, until Space's
  seventh line left the rack with every effect on and nothing open over at 1200x680, 30 Nov): with every
  effect on they fold at 1400x900 too since the EQ's line (17 Nov; they kept
  their knobs there until then), and folded so their lines are tighter. Decided by room,
  not by window size, so it is right at sizes nobody measured. A rack the player has grown
  (R4: Add, Duplicate) never folds - its list scrolls instead, the open module scrolled
  into view - since the fold was there to keep the tab from scrolling, and a grown rack's
  list may; the fold is kept for the rack nobody grew because with every effect on it is what
  fits today's seven unscrolled at 1200x680 and under (the design had `fitRack` go whole;
  the cost of keeping it is two behaviours, by whether the rack was grown).
  The switch is a view over values, not a field: off takes the Mix (the
  Plane's shaping and turn) to rest and keeps what it
  had, on puts it back (`switchFx`, `fxKept`), so a setup, a host knob or a
  code that moves a Mix switches the module with it, and a module saved off
  comes back off with nothing to put back. With nothing kept, on is the
  module's start: its Mix (`FX_MIX`) or the Plane's Twist of 15
  (`PLANE_START`, chosen by measuring three,
  `web/docs/listening/plane-start/`, held to no heading: 17 Nov, the
  presets, below); `core/tests/pieces/starts.py` holds what it is. **The
  Plane has a Type** since 1 Dec (the owner's, after the Plane prototypes'
  three rounds, `web/docs/listening/plane-prototypes/` on
  `claude/plane-prototypes`): one at a time, over one engine
  (`scope/analytic.h`: the Hilbert pair, six sections, a double phasor, DC
  blockers), its switch first on the line driving the hidden `#pl1-type` (`#planeType` until R2).
  **Spin** (`scope/spin.h`) is a frequency shifter on each Poly voice at its
  own pitch (or on the pair, in hertz or in Mono and Dyad), Mix and Rate on
  the line, Rate in, Hand (Clean to Raw) and Low keep in the rest; it adds
  no latency, and the governor counts it (`kSpinCost`) with nothing to step
  down. **Crush** is today's Snap alone, Soft and where it acts with it.
  **Custom** is an older setup's bends - Mirror, Radial, the Twist knob,
  Snap beside them, Each note - played as they were; it shows only while it
  is the type (its place in the switch kept) and nothing new makes it. A
  version-16 pass in the core's `migrateSetup` names an older code's type,
  and the setup's default is Spin at a Mix of nought. The Twist's slot is
  every type's, for an older setup's routing on it: it acts before the type
  in all of them and only the knob is Custom's. The Picture's Memory pushed
  it on every sound with a Picture amount until 2 Dec, when the owner took
  that push out of `kStageBundles` (Memory pushes nothing on the Plane), so
  a Breathing sound no longer runs the twist stage or its 31 samples of
  latency; `pieces/memoryplane.py` holds it.
  The switch is the type's main amount (`planeShaping`, `planeStart`): Spin
  at a Mix of 50, Crush 6 bits, Custom a Twist of 15. The host's `twist`
  knob is **Plane amount**, the hidden `pl1-amount` slider (`planeAmount` until R2), the type's main
  amount (`planeAmountTo`: in Custom the old Twist on the old law).
  **Orbit** (`scope/orbit.h`, the second batch) is a direction-aware
  resonator on each Poly voice, following its note, read at the voice's
  full quarter turn whatever the Width (the owner's). **Two knobs** on the
  line since the same day (the owner, on testing: silent on a sine at
  every setting maxed, crackling, and six controls that often did
  nothing): **Ring**, how much and how long, from off (the dry to the bit)
  to round 3's strong bank at 4 s, and **Colour**, where it rings - the
  bank's weight moving up the harmonics, a lean between the two ways that
  never reaches one side, a split near the top - each a path through the
  old six (`orbitFrom`, page and core) on which every 5 per cent changes a
  sine, a saw, a pad and a piano. Nothing else on the face: the rest has
  the spiral, drawn from both knobs, and a line of what it does, which on a
  pure tone is only a swell and a tail. Stored as `orbitRing` and
  `orbitColour` (B twins under `linksSettle`); the six it had that
  morning are read by nothing, so such a code loads with Orbit at Ring
  nought (it never reached main). The voice, dry and ring, is trimmed by
  how much the Colour rings, so loudness stays within about 5 dB of the dry
  (round 3 was heard matched). A ring let go rings out in a hand's tails
  (`OrbitTails`, a fixed array), which the governor counts and lets go
  first. Its start a Ring of 60; the host's Plane amount is the Ring; the
  governor's step down the bank's upper four, faded out before a copy or a
  voice. **Mallet**, a third knob after Colour since 2 Dec (the owner's,
  after two blind rounds, `web/docs/listening/orbit-excite/` on
  `claude/orbit-excite-study`: noise in every form out, round 2's v60
  in): a burst of the note's own first eight harmonics, Schroeder's
  phases, turned as the voice turns, fed into the modes and never the
  dry (`orbitStrike`), a 2 ms rise and a fixed 60 ms fall, by velocity
  squared, following the voice's level and amp envelope so a pad that
  swells in is barely struck; the knob is its level, linear, 0.114 at
  full (louder only), and the trim counts it (`kOrbitMalletTrim`), so a
  phrase stays within 0.2 dB of Orbit without it. Two things round 2 did
  not try, found on a sine triad: each Poly voice struck in the same
  sample as others starts its pattern a golden angle on from the one
  before (`kOrbitMalletTurn`, a time shift, the same spectrum; a lone
  note unshifted; counted by the bursts not yet sounded, since a chord
  from MIDI arrives a note per call), so a chord's bursts never peak in
  one sample;
  and the burst's ring is held to Ring 55's at every Ring
  (`malletScale`, the Amount divided out), so Ring is how much each note
  rings and the Mallet how hard it is struck - a lone note at Ring 55 is v60 to the bit,
  and the onset stays within 2 dB at any Ring and Colour. Poly strikes a voice at
  its birth; Mono and Dyad at each start of the amp envelope's attack
  (`Mseg::starts`), at the lower note's own phase as Poly's follows the
  voice's, whatever the Phase, so a legato note is not struck unless Retrigger
  strikes the envelopes again. At nought it is today's Orbit to the bit.
  Stored as `orbitMallet` (`pl1.orbitMallet`, a B twin under
  `linksSettle`), additive, the first instance field after version 17,
  so in the face's map beside the frozen one (`RACK_BINDINGS_SINCE`,
  `kRackFaceSince`), never in the 16 -> 17 pass's; neither a destination, as Ring and Colour
  are not, nor a host parameter, as Colour is not (the host's Plane
  amount stays the Ring); the morph walks it. `orbitmallet.py` (the
  core's pieces) holds it. The rest draws the type (`paintPlaneFigure`): Spin's rose,
  Orbit's spiral, Crush's grid magnified. `orbitknobs.py` and
  `planetypes.py` (the core's pieces) and `racktest.py` hold it.
  The Plane's line has **Chord · Each note** first (30 Nov, the owner's, after
  the Plane and Space study, `web/docs/listening/plane-space/`): where the
  bending stages act, on the sum as they always did (Chord, the default, the
  old Plane to the bit) or on each Poly voice's heard pair before it, drawn
  as heard and level-matched to Chord as it plays (`eachMatch`); a switch
  driving the hidden `#pl1-mode` menu (`#planeMode` until R2), faint in Dyad and Mono, which have no
  sum. The governor counts it a voice and steps it to the base rate, latency
  kept, before a copy or a note goes, and the line says so. **Soft**, in the
  rest, rounds Mirror's, Fold's and Snap's corners. Both are each hand's own
  with the Plane (`planeMode`, `planeSoft`, `bPlaneMode`, `bPlaneSoft`;
  additive), outside the switch's view (off keeps them), and the morph walks
  Soft and leaves the mode, as it leaves every menu. The bend is a stage of
  its own (`scope/bend.h`), per instance, for the free rack.
  `planemodetest.py` and the core's `pieces/planemodes.py` hold it.
  **Space** (30 Nov, the owner's, the same study) is the second module,
  after the Plane's bend and before the EQ, on the drawn and the heard pair
  alike, so the picture shows where the sound is and Scan reads it: Width (0
  to 150 per cent, mid/side, the mono sum kept), Turn (within 45 degrees, a
  constant-power pan, mono-safe; a destination, `gen.spaceTurn`, slot 40),
  Swing (a smooth swing within 45 degrees at a rate or in bars, `spaceSync`;
  *all the way round* behind a switch that says it is not mono-safe) and
  Offset (the right up to 20 ms late, a comb in mono, which the line says).
  Each is linear and adds no partial. A stage per instance (`scope/space.h`);
  each hand's own by `timeOwn`'s bit 32, its link a section of its own
  (`kHandSpace`). Its switch is a view over the four with a start of Width
  130 (`SPACE_START`, measured over the bank, `web/docs/listening/space-start/`).
  The Plane's line lost its Turn, and its rest Scale X and Y and Shear: an
  older setup's are kept where they always acted - the matrix before the
  bend, the screen's rotation, the upper hand's own turn - shown under *From
  an older setup* in the Plane's rest only while away from rest, and nothing
  new writes them. No conversion of them into Space keeps a sound (the
  matrix after the bend moves a bent sound; a screen turn into Space's would
  turn what is heard), so there is no decode pass and the fields stay
  additive. A Swing can take a Settled preset under Breathing, accepted under
  the owner's rule of 17 Nov; `honestytest.py` reads both lanes' powers
  added since then, which a turn leaves alone. `spacetest.py` and the core's
  `pieces/space.py` hold it. **The
  EQ's switch is the exception, a field** (`eqOn`, and `bEqOn` per hand;
  17 Nov, the owner's): a flat EQ that is on means something - ready to
  shape - and one switched off keeps its curve, neither of which a view
  over three gains can say. Off, the core runs no band, the same to the
  bit as no EQ; on from a curve never shaped is flat (no start; `EQ_START`
  went) and opens the editor; a point or a gain moved by a hand while off
  switches it on (`eqHand`, trusted events on the EQ's line, editor or a
  menu over them - a setup, the morph or a host moving a gain leaves it
  off). A code from before the field (version 11) is on where any gain was
  off nought: a version-12 decode pass in the core's `migrateSetup`, not a
  default read two ways, since a code leaves an off switch out. The EQ is
  drawn as its response (17 Nov, the owner's mockup, `web/docs/mockups/eq/`):
  its line has the curve with three points in place of its gain knobs, a
  button, smaller on a folded line, flat and grey while off, both hands'
  when they differ; the curve, its arrow or its switch on open its editor
  over the tabs where a card's editor opens (`openEqEditor`), each point on
  the drawn total curve at its band's frequency, its seven knobs moved in
  under it as the values the points write (`setControl`, a knob's path), and
  the Spect view's analysis faint behind it, smoothed, only while open
  (`eqSpectrumStep`, about 0.2 ms a frame). `eqeditortest.py` holds it. **The Delay and the Chorus have a second way
  each** (1 Dec, the owner's, after the Plane prototypes' rounds 2 and 3;
  `scope/drift.h`, on `analytic.h`'s engine, once a pair on the mix, never
  a voice). In the Delay's rest, *Shift* (`delayShift`, tenths of a hertz
  either way, nought off) turns each repeat before it is heard and fed back,
  band-limited at 24 dB an octave so nothing wraps past the top or through
  nought, and *Even · Phosphor* (`delayFade`, a switch over a hidden menu):
  Phosphor divides each pass's Feedback by one plus twenty times the
  returning level, a fixed law with no Kinetics knob, so loud and soft
  trails end level. The Chorus's rest begins with *Chorus · Drift*
  (`chorusMode`): Drift is three to six shifted copies sharing the Chorus's
  Mix, Rate and Time (labelled Delay), with Copies and Wander in the rest and
  its Width (`driftWidth`, round 3's rescaled law, 50 about the Chorus's
  width) on the line where Depth is, so choosing a mode moves nothing on the
  line; each mode's switch and knobs are one row across the rest
  (`.fx-knobs-row`), so the rest is one height in either mode, and the
  Delay's five knobs are one row so the tab fits at 960x600. The line says
  *not mono-safe* from Drift's Width 75. Additive with B twins, Even and
  the Chorus today's sound to the bit; none is a modulation destination (a
  shift a source could sweep through nought, and Drift's Width under a
  source would swing the mono loss). `delaymodestest.py` and the core's
  `pieces/delaymodes.py` hold it. Lines and switches are read off the values a
  few times a second (`paintRack`). It replaced the Display, Plane and
  "Delay, chorus and phaser" sections; the Numbers read switch went to
  Scope & measure's Measure. **The order is the setup's `rack`** (the free
  rack's R1, a list of instances, `web/docs/free-rack.md`), one order for
  both hands, and since R3 (2 Dec) any module goes anywhere but above a
  Plane: **Planes are pinned at the top** (decision 9), have no handle, and
  a code or a hand naming one lower is read with it pinned back (the
  `["rack"]` rule, `rackEntries` and `rackEntriesOf`). Everything else is
  free, the Reverb included: today's order - Space, the EQ, the phaser,
  chorus and delay, the Reverb last - is where a module starts and where
  Add puts one (`rackAddAt`, page and core), not a rule. A module
  after the Reverb works on its cloud, and its line begins *after the
  reverb: shapes its cloud* (`fxAfterReverb`), information, as the reverb's
  *keeps a held chord moving* is. From F5b to R2 the order was a menu of six
  of the phaser, chorus and delay (`fxOrder`); `kFxOrders` stays only for
  the version-17 pass, the recorded runs and an old project's hand on that
  menu, which still reorders the three where they stand. The Reverb
  is two identical networks, one per channel with nothing crossing, so at
  Spread nought the channels are the same to the bit and the figure survives
  its own tail; Spread reads the second channel from other taps of the same
  network (the owner's call over a Width that mixes the channels). A loud reverb keeps a
  Settled sound moving, as the Delay at full does, and that is accepted
  rather than defended (9 Nov, the owner's call: a defence would make Scan's
  knob lie): its switch gives a Mix of 0.15, chosen (9 Nov) because it left
  the Settled presets settled, though since 17 Nov nothing requires that; its
  line says *keeps a held chord moving* past a fifth, which is information,
  not a rule; and the full setting is bounded, not forbidden (`honestytest.py`,
  no more than 0.10 late). A handle drags a module
  or the arrow keys move it, through the hidden `#rack` text box (R3), so the
  plugin's core hears it as any text box (`rackMove`), takes only an order
  of the instances it holds (which there are is Add's, Duplicate's and Delete's), and keeps its hand as
  the rack it made; the modules themselves move, which the
  morph survives because `MORPH_IDS` takes the rack's sliders from its
  instances in the order they were made, never from where a module stands.
  Since R2 (2 Dec, `web/docs/free-rack.md`) each type's markup is a
  `<template>` and each instance's module is made from it as the script
  starts (`makeRackModule`), its ids the instance's - `dl1` the module,
  `dl1-mix` its Mix, `dl1-mixValue` its reading - so a control is reached as
  `fxControl("delay", "mix")`, the first-made of its type, and no old name
  answers beside it; the core's panel names them so (`panel_controls.h`'s
  per-type tables), and a plugin project's hands kept by the old names are
  read through a frozen map (`kRackControlRenames`). `racktest.py`,
  `rackmadetest.py` and `fittest.py` hold it, and the core's tests the six
  orders, `pieces/rackids.py` the old hands and `pieces/rackorder.py` every
  order the decisions allow (720, each the stages chained) and the pin.
  **Add, Duplicate and Delete** (R4, 3 Dec): *+ Add* at the rack's head opens a menu
  of the eight types (the Rotary the eighth since 8 Dec), each a line; a module's dots (`.fx-menu`) Duplicate, Delete
  and Move up or down. A rack holds up to sixteen (`kRackCap`), though the ceiling below stops one at about eleven to thirteen, more than one of a type, and up to
  four Planes (R5, below). A module new to
  the rack arrives at its start, on, where `rackAddAt` puts it, and opened; a
  duplicate stands straight after its original with its settings, hands and
  routings; a deletion takes its routings, and undo takes each as one step. The
  set changes through the `rackEdit` control (`ids|copy=orig ...`), never the
  `#rack` box, which still refuses another set; the instrument folds it into its
  setup. The first-made of each type - the lowest number the rack holds of it -
  answers to today's names (`delayMix`, `gen.echo`, `dl1-mix` on the face) and
  stands in its type's own engine slot, so the Picture's pushes and the host's
  knobs land on it and move to the next when it is deleted; every further one
  keeps its instance's names (`fx.dl2.mix`, `dl2.mix`), a slot after the eight (`rack_places.h`),
  and its number in its name while two of a kind stand ("Delay 2"). Each further
  module costs the governor its type's measured cost (`kRackCost`, `budget.py`),
  the first-made costed by its own tick and pair since 4 Dec (until then the first-made were one lump of 5.3 a pass), and the further ones may cost 132 at four passes
  (`kRackCeiling`; half the voice budget, 175, until 5 Dec): past it Add greys a type saying how
  many more of each fit, and a rack over it (a code) plays nothing of the
  further modules from the chain's end. Banks come from a store warmed off the
  audio thread (`warmRack`; the plugin on its message thread, `warmsItself`
  false), so an edit allocates nothing in a block (`block_alloc_cpp rackedit`).
  The morph walks the first-made's sliders only, and a further EQ shows its
  knobs on its line (the drawn editor is the first EQ's): both known limits.
  `racktest.py` (with the real mouse), `fittest.py` (the scroll) and the core's
  `pieces/rackedit.py` hold it.
  **Each note** (R5, 3 Dec): up to four Planes (`kRackPlanes`), stacked at the top
  in the order they were made - by number, so the first-made is always the first
  to act and no Plane has a Move - each acting as the first does: on each Poly
  voice before the sum, on the pair in Mono and Dyad, Crush keeping its Chord ·
  Each note. Every note-wise part runs before every chord-wise one, whatever the
  stack says, since a note cannot be shaped after it is summed; each Plane's line
  says where it acts. Decision 9's pin is the line: no line is drawn. A further
  Plane has no matrix and no turn (the first's by history) and takes no Picture
  push (decision 4). Its state is the rack's unit (`PlaneUnit`, the first's unit 0
  field for field) and, on each voice, a set (`NoteState`) from spares made with
  the generator (`spareNotes`), so a voice born, stolen or let go allocates
  nothing; a Plane moved by a deletion takes its state with it (`planesFollow`,
  run as the order is set, never at a block's start). The governor costs each
  further Plane on each voice as it costs the first's; the cap of four bounds
  them, with no ceiling of their own. A lone further Orbit rings the voice at
  its full quarter turn as the first does, so it sounds the same in any place.
  The latency a host is told is the bends' sum. Space stays a chord module.
  The core's `pieces/noteplanes.py` and `racktest.py` hold it.
  *Since this was written (10 Dec review):* the **Rotary** (8 Dec, `web/docs/rotary-speaker.md`,
  `ro1`) is the eighth type. It is not in a rack nobody grew - a new sound's rack is today's seven
  (`kRackToday`) - and comes in with Add; it is not one of each by right, and is charged its further
  share (64 of the 132) wherever it stands, first-made or not (`rackByRight`, `rack_places.h`).
