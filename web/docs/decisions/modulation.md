# Modulation's face

The four sources' cards, the editors, Routings, and the right-click menu.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **Four modulation sources, a card each, in a row across the window, and
  no drawer** (F4 of `web/docs/redesigning-the-face.md`, 7 Nov; the row and
  the knob G5 of `the-face-second-pass.md`, 10 Nov). LFO 1, LFO 2, the
  Envelope and the Photocell are cards in a row under the screen and the
  tabs, the window's width (`MOD_CARDS`, `offered`, `cardSources`), each
  drawing what its source is doing with a dot where it is now, and
  *Routings* with its count in the corner. Under 900 tall, and on the
  compact face, they are chips with a small drawing each (`CHIPS_H`): the
  cards are 87 px and the tabs had not the difference. The on-screen keys
  cover the row, as they cover the Picture section (the owner's call: hide
  them to patch). Drag a card onto a knob; press one to open its editor over
  the tabs, its source drawn large and *Where it goes* in a second column (the Envelope's under its drawing, since 18 Nov: the envelopes, below)
  scrolling inside itself past a dozen, and `fittest.py` requires a dozen to
  fit. The Photocell's card is there whether or not it is on, and patching
  from it switches it on. On a knob, the selected source (the card or editor
  row last pressed, if it is on the knob, else its first) is a ring from the
  hand's value to its reach, every other a tick at its reach, and a dot the
  control now; Alt-drag (Shift with it finer) or the ring's handle moves the
  selected depth, all through `setDepth`. *Routings* lists every routing by
  source or by destination, and since G6 which hand each moves (*Both*,
  *Lower*, *Upper*: a second depth per routing, `amountB`, stored as `modB`
  in `mod`'s grammar), with a switch per source that silences its
  routings and keeps them, stored as `modSilent` beside `mod` (additive,
  read by the page and the core; the instrument is told `kept|ids`), so a
  silence survives a preset, a code and a plugin project; and it holds the
  modulation fade (`data-home="routings"`). The control's own editor and the
  search offer the four cards' sources and no others. The rest of the twenty-eight are
  cut or parked. Cut in F4b, with a version-9 decode pass (the core's
  `migrateSetup`; stage 5 deleted the page's own decode and its migrations) that drops
  their routings (the page called its pattern `CUT_SOURCE`) and the `cc` field: the learned
  controllers (the wheel, the swell, the pedal and the panics still act),
  the keyboard's pedal, pressure and four readings of the notes, and the
  level, which is the output meter now. Parked: the hearing family is
  offered nowhere but still plays when a setup routes it, and keeps its ink
  on the knob it is on, so the owner can find out whether it is missed. The
  drawings (the harmonograph, the figures, the solids and the second
  generator) and their readings were parked here too, and went in G2 (10
  Nov, the owner did not miss them), with a version-10 decode pass that
  loads a drawing's code as the waveform and drops its fields and
  routings (`CUT_DRAWING`, as the page called it); the generator's slots they used stay unnumbered
  rather than renumbered (`GEN_SLOTS`).
  Velocity's FM is Expression's menu on Play, reading and writing the one
  routing it stands for rather than a field. The Envelope follows Play's amp
  envelope until it is edited (17 Nov; its own four times since 8 Nov, once
  a phrase or again on every note, `noteDown`, page and core): following,
  its knobs and drawing show the amp's four and take a hand, and the first
  edit copies them into its own and sets `menvOwn`, one step of undo
  (`menvAdopt`); Reset on any of them, or *Follow*, follows again. No switch,
  and nothing stored changed: the knobs hold the stored four, the amp's only
  shown on them (`knobShows`). Its controls
  are written once in the page, outside the editor, and moved
  into it while it is open, so their ids resolve from the start for the
  plugin's panel and the morph. Envelope's ink is sage since G5b, as drawn: on
  slate it was LFO 2's, and a ring and a tick in one ink cannot be told apart.
  An LFO's shape is drawn since 19 Nov (`web/docs/lfo-drawn.md`): its editor is
  one column, as the Envelope's - the seven starting shapes, what the shape is,
  the Grid and Hold a note; one cycle from -1 to +1 the editor's width at 2.4:1,
  shortened only as far as *Where it goes* needs for three routings and Add
  (`fitLfoEditor`); Rate on a log knob that turns through the note values in
  Tempo, Phase, *Rate in* and *Starts again*; and *Where it goes* with Silence
  and Add by tab. Today's five shapes still take the core's own `lfoStep` path,
  so an old setup plays to the bit; the first edit adopts the shape's drawn
  twin, writing the text (`lfoDrawn<i>`) before the shape menu says `drawn`.
  Storage is additive (`l<i>s` gains `drawn`; `l<i>m` the text, `l<i>p` Phase,
  `l<i>t` the start, each written only away from its default). The menus the
  instrument hears - Shape, Sync, Starts - are kept out of sight and driven by
  the switches; the cards draw the real shape and the face a random point where
  the core serves it (`Instrument::lfoLevels`). LFO 1's Rate is the last host
  parameter. `lfotest.py` and the core's `pieces/lfo_drawn.py` hold it.
  This replaced the drawer
  (*Advanced*, P3 to F3, which hid the routing matrix and every tab that was
  not the loop) and the Sources tab, which showed six families one at a time
  because forty chips at once read as a wall; F1 to F3 found each of the
  drawer's other tabs a place of its own. An unpatched control's hollow ring
  stays in its place, transparent until the control is pointed at (faint on
  a touch screen), so the face is quiet at rest and a control still says it
  can take a patch - until G5b, which took the hollow ring and the dots at
  the shoulder away for the right-click menu below. A tab remembered from
  before a rename lands where its sections went (`BENCH_TAB_RENAMED`).
  `layouttest.py`, `benchtest.py`, `patchtest.py`, `modrowtest.py` and
  `ringtest.py` hold it.
  *10 Dec review: measured not to hold; see the fix plan.* (A dozen routings must fit in the Envelope's editor: at 1200x680 it shows none.)

- **The right-click menu is the way to a control's modulation and value**
  (G5b, 10 Nov): right-click, Ctrl-click on a Mac, a long press, or Shift+F10
  with it focused. Its modulation first (each source on it opening the
  control's editor over the knob, the others to add, Clear), then Type a
  value, Reset (naming where it starts) and, on a section that is a hand's
  own, Copy to the other hand, then What is this?, the info line's card. Menus and switches have
  it without the modulation. The browser's own menu is never shown but over
  a text box, so Paste still works there. `ringtest.py` holds it, and the
  plugin's shell test right-clicks a knob in the real face under
  `xvfb-run -a`.
