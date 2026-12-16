# The knobs

What a control looks like, and why it is a knob over a range input.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **A control's appearance must not depend on how many modulation sources are on
  it.** Two designs failed here. `patchtest.py` measures the knob's cell - its
  box, and where its face and reading sit - with nought, one, two and three
  sources and requires all four identical; the ring, its ticks and its dot
  are drawn outside the face's box, out of the flow, and the way in is the
  control's right-click menu (G5b).

- **The Bench's controls are knobs over their range inputs** (P8c, from the
  owner's Headroom). The input stays the value, the keyboard and what every
  test and host knob writes; the face follows it through a setter on the
  input, so a value written from code turns the face with no event. Knobs
  that come together are cells read down - setting, knob, name - and a knob
  alone among menu rows is one line, since as a cell it stood taller than the
  slider it replaced (Wave's header, since 19 Nov the Generator, has the name,
  a small knob and its reading on one line, as tall as the menus beside it). The drawbars (upright, under Play's Wave), the setup morph's crossfader, the strip
  under the screen, the editor's depths and the screen's Zoom stay sliders (Zoom since 23 Nov,
  the owner's, with its name and reading: on the toolbar after Clear where the row has the room,
  else laid over the slack under the screen, `placeZoom`, by room; `zoomtest.py`). `knobtest.py` holds it.
