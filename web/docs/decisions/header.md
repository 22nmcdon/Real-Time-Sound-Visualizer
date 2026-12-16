# The header and undo

The preset, the hands' mutes, undo, and the host's parameters.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **The header is the preset and what acts on the whole sound** (F7a, 8
  Nov): the title over the line of what is playing; the preset between
  arrows that step the bank in the browser's order, its heading above its
  name; Browse; Save; with two hands, *Editing: Lower · Upper* (A · B
  layered, G6), each in its figure's ink with a speaker after its name that mutes it
  (23 Nov; Alt for a hand alone; never stored, the instrument told `handMute` and the
  hand dropped before its plane, so a muted hand is neither heard nor drawn - `mutetest.py`,
  the core's `pieces/mute.py`); undo and redo; then the run status, Perform, help and
  Settings, one row above a phone's width with the line under the title or
  without it (G4). Undo records the setup (`snapshot`) once a
  change has held still for 400 ms with no pointer down, and only after a
  trusted event - a host's automation and the plugin's own state moving the
  base, not making steps - a hundred deep, and puts a step back as a preset
  is loaded (`putBack`). One history (`undoHistory`); the versions A and B
  went in G4, since undo, saved presets and the morph's two ends already
  compare.
  The transport row under the header is hidden: it only carries the
  persistence menu the core's panel names. The host's parameters (F7c) are
  marked where they are, a gold dot before the name (`HOST_PARAMS`, in the
  order of the plugin's `kKnobs`, which `headertest.py` reads): eighteen of them: the Picture
  section's six (the master Output last, since G7), the master Width after it (12 Nov), Level, cutoff, warp, the
  Plane amount (the twist until 1 Dec, `pl1-amount`), the delay's, phaser's and reverb's mix, the morph,
  the amp's Attack and Release (18 Nov) and LFO 1's Rate (19 Nov). The Output is how loud
  you hear and nothing else - the picture is the same to the bit at any
  setting - and no setup's: the browser keeps it (`scope.output`), the
  plugin's state beside the setup (`pluginOutput`), and no preset, code,
  undo step or morph moves it (`outputtest.py`, the core's tests). `headertest.py` holds it, with real mouse and keys, since a
  dispatched event is rightly no step.
