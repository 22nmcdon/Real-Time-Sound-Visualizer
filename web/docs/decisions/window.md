# The window and the compact face

The minimum window, Size, and when the face goes compact.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **The minimum window** (F8, 8 Nov). The plugin opens at 1200x680, will not
  go under 960x600, and remembers its size (`pluginWindow`, which the
  instrument never sees). The page has a *Size* in Settings' This window -
  Auto, 90, 100 or 125 per cent, a CSS zoom on the page, remembered by the
  browser (`scope.size`). Auto, the default and the owner's choice over a
  larger minimum, is 90 under 1100 wide or 680 tall and 100 otherwise, so
  960x600 fits every case unasked and 1200x680 stays at 100. Below 1100 by
  860 in the page's own pixels (so the zoom counts) the face is compact
  (`setCompact`, `body[data-compact]`): the header one row without the line
  of what is playing (Browse stays since 22 Nov: in the plugin, which opens
  compact, nobody found the browser by its preset's name), the tabs without their lines, the cards as
  chips, narrower columns (`BENCH_COL_COMPACT`) with labels beside their
  menus, smaller knobs and the keys shorter; the modulation cards are chips
  there and on any window under 900 tall. The verdict and readouts are a
  line in the screen's column, between the screen and the cards, and a line
  under the screen in Enlarge, where Picture only hides them. `windowtest.py` and
  `fittest.py` hold it.
