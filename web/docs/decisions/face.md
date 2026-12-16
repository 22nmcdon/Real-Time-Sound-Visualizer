# The face's layout and the no-scroll rule

How the Bench is built and what may never scroll. Read before changing the layout, a tab, or where a control lives.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **The bench body uses real column elements, not CSS `columns`.** Multi-column
  re-balances the whole flow when any section's height changes, which moved a
  control out from under the pointer mid-drag.

- **No Bench tab may scroll; the rack's list may** (30 Nov, the owner's, for the free
  rack: `web/docs/free-rack.md`; built in R4, 3 Dec). The Bench is three tabs along the loop - Play,
  Ink, Space & Memory, in the order the sound goes round it (the Picture tab
  went in F2: its knobs are the Picture section along the bottom; the
  drawer's Sources went in F4) - and one tab at a time must fit: nothing in Play or Ink, and nothing
  in Space & Memory but its list of modules (`#rackList`), may ever scroll or be cut. The rack's list
  scrolls inside itself once the player has added more modules than the tab holds; its
  head and Add do not scroll, and nothing else on the face moves when it does. A rack
  the player has not grown - the base, every preset as shipped, today's seven (the Plane and six effects) with every
  effect on - must still fit without scrolling at every window `fittest.py` measures,
  so the scroll is something you cause, never something you open the instrument to.
  A section that would crowd a tab still goes to another one; scrolling is not a
  licence for any other section to grow. `patchtest.py` measures every tab across every shape;
  `fittest.py` does it in every combination of shape, tone or band
  split, keyboard and Photocell, and the modulation editor with a source on a dozen controls,
  at six windows: 1660x1050 (since 18 Nov, the largest Play's figures were measured at),
  1400x900, 1100x860, 1200x680, 1100x680 and the plugin's
  960x600 at Auto's 90 per cent (see the minimum window, below). Play is not
  dealt since 18 Nov (Play, below): it is a column, the figures take the
  height there is, and its drawings are held to 1.5:1 to 7:1 and 120 px tall.
  Ink was two sections in two columns from then (a tab is never dealt into
  more columns than it has sections, `wantColumns`, since a third left empty
  folded away after the deal and its sections stood shorter than measured)
  until 19 Nov, when it became a figure area (Ink, below), not dealt either.
  The body's lines pack at its top (`align-content: flex-start`): a wrapping
  row with `normal` stretched them, and the band had half the spare height
  under it (124 px at 1660x1050).
  This replaced "every section on show at once, and neither panel scrolls",
  which held for the tone and never for a rack of six (cut in P5), and then
  five tabs by task (Play, Picture, Shape, Effects, Measure), which existed
  because Shape overflowed into Effects; after P5's cuts and the drawer they
  were a third full in places, so P8 (`making-it-one-instrument.md`) put them
  back in the loop's order. A section that would crowd a tab still goes to
  another one. The Picture section along the bottom of the window (F2) holds
  the Amount, Scan, Strike, Softness, the one Persistence and the three reads,
  on every tab (Enlarge covers it); what Scan reads, how the picture responds
  (11 Nov: Responds to, Rise and Fall, Swell, each hand's own on the Picture's
  link), the photocell and the
  score are behind its *Advanced*, with the loop overlay and the choice of
  panes, which only change the look (home `picture`); the panes themselves
  show only in Enlarge. The display, Clear, Scope & measure and Enlarge are
  above the screen. Since F3 the screen is on the left, the largest square the window
  allows less the three columns the tabs need, and the tabs are cards along
  the top of the right column, each with one line of what its stage is doing
  (`TAB_LINES`, read from the values a few times a second, never from the
  readings beside them, which only an input event writes). The cards took
  78 px of the tabs' height at 1400x900, so the fit has less slack than it had.

- **Controls are moved, never copied.** Between a tab and the hidden store,
  into a section's detail overlay and back, and the screen, its toolbar and
  the dock into Enlarge's frame and back. Two elements with one id is how the
  dock's readout line silently stopped displaying for weeks.
