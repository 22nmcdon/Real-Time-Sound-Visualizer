# The screen: Enlarge, and Trace · Paint

One face and Enlarge; the painting and its own Persistence.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **One face, and Enlarge** (G4, 10 Nov). The Scope / Bench views went; the
  Bench is the face (`setView` still lays it out and ignores its argument,
  since thirty suites call it). Enlarge, at the end of the screen's toolbar,
  fills the window with the screen (`setEnlarged`, `#screenFrame`); Esc or the
  button again comes back, Esc closing a panel first. Picture only, on there
  by default, hides everything over the trace, the graticule included; Which
  hands (Both · Lower · Upper, or A · B layered, while each hand draws a figure) and the Trail (As heard
  · Half · Short, the owner's choice over a knob) are only the look. None of
  it is in a setup, a step in undo or remembered, and none reaches what Scan
  reads: the grid fades by the Persistence and is kept across Enlarge's
  resize, and a hidden hand is drawn at alpha nought. The panes show only
  here, with Picture only off (the owner's call over beside the screen on the
  face, which has no height to spare). `enlargetest.py` holds it.

- **Trace · Paint, and the painting's own Persistence** (painting, step 2, 18 Nov;
  `web/docs/painting-design.md`). The screen draws the trace or the painting the core keeps
  (`core/include/scope/paint.h`), a setup field (`screenDraws`), and Scan and the Picture
  amount read whichever is shown. Paint is the fourth place in the display switch (Y–T ·
  X–Y · Spect · Paint), each other view pressed the trace again: a switch of its own beside it
  cost the toolbar a row at every window. Switching moves nothing on the face (the owner's
  rule, 18 Nov; `painttest.py` measures it). The photocell and the score still read the
  trace's grid underneath.
  Persistence on the Picture section is the painting's own half-life in seconds while Paint
  is shown (`paintPersistence`, 16 to start), kept apart from the trace's - the owner's
  choice over one value meaning two things - and the instrument keeps a hand on it in Paint
  as a `paintPersistence` hand, so a hand in Trace does not replace it. The look is painted on
  the graphics card from the core's stamps and never reaches the sound; without WebGL 2 the
  face draws the core's map plain. *Which hands* is hidden in Paint. Each note reads the ring
  at its own pitch; Mono and Dyad read the lower note's. `painttest.py`, `paintcosttest.py`,
  `core/tests/pieces/painting.py` and the plugin's shell test hold it.
