# Ink

Ink as a figure area: the Oscillator and Shaping drawings.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **Ink is a figure area** (19 Nov, `web/docs/ink-figures.md`, the owner's). No band and no
  settings row: the area takes the tab, its bar Play's (`.fig-bar`), with two subtabs, *Oscillator*
  and *Shaping*, each its name and a summary (`inkSummaries`); the sections are the views
  (`data-ink`), moved in as the tab is laid out, ids and markup order kept (`MORPH_IDS`). The
  Oscillator draws both channels over the voice's whole pattern - the left charcoal, the right
  slate, offset by Phase - with the plain shape dashed behind, the span as many of the note's
  cycles as it takes to repeat (at most 8); its eleven controls in one row under it, Warp at and
  Spread greyed while Warp and Unison are off, the sub's octave and shape behind the dots. *Wave ·
  Figure* in its header draws the X–Y figure instead, a square of the wave's height, centred: only
  the look, never in a setup, undo or the morph, kept by the browser (`scope.inkDraws`). Shaping draws
  the shaper's curve with Crush's steps beside two cycles before and after with Rate's holds,
  stacked (the cycle over the curve) by room where that gives the curve more and leaves the cycle
  120 px tall - 1660x1050 alone of the six (`fitInk`). **Ink draws the settings, still**: a drawing
  changes when a control does and at no other time, Unison frozen 4.33 of the note's cycles in
  (`INK_STILL_CYCLES`), and *Hold to watch it drift* runs it only while held, its place kept unseen
  while Unison is off. The drawings are the page's arithmetic over the hand's tone, the core's
  formulas line for line; `inkfigtest.py` holds them to the core itself built from `core/include`,
  the fit and nothing moving at six windows, the stillness with a clock as its null, and the
  choice kept across a reload; the plugin's shell test holds Ink in WebKit.
