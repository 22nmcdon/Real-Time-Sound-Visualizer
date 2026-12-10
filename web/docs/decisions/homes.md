# Every section has one home

`data-home`, and how to reach a control from code.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **Every section has one home.** `data-home` is `settings` (set once and left:
  MIDI, Audio, the inputs, the modulation fade, This window; two columns by
  `data-place` since F7b, notes behind each section's dots, the panel under
  the header on the window's right; in the plugin what the host owns is hidden there (22 Nov,
  `HOST_OWNS`, `data-host-owns`, by a rule on `html[data-plugin]` since
  `setView` shows every section it deals): the Audio section, the MIDI ports
  and their note and the on-screen keys, leaving the Chord window, the input
  into the generator and This window), `bench` (everything played or tuned),
  since G5a `routings` (the modulation fade, in Routings), or, since
  F1, `measure`, since F2 `picture` (the Picture section's Advanced, with the
  Beam since F7b) or since F3 `perform` (the header's Perform menu: the arpeggiator, the clock, the key and tempo, the morph) - `measure` is the oscilloscope's own tools: *Scope & measure*, a panel over
  the screen opened from the toolbar above it, which also holds run, mode,
  Autoset, the trigger, timebase and zoom and the readouts' switch; shut by
  default, the readouts off by default, and nothing in it scrolls down to the
  plugin's 960x600 - `benchtest.py`), and a
  section stays in its home; only the screen, its toolbar and the verdict move,
  into Enlarge and back. Settings and the Bench used to hold
  the same sections, which made neither a place for anything. To reach a
  control from code - a search result, a test - use `showControl(id)`; do not
  assume the Settings popover holds it.
