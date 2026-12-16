# The hands

The links between the two hands, and what is each hand's own.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **The hands** (G6, 10 Nov). With two hands, a link on the Generator, Amp
  envelope, Voice filter, Oscillator, Shaping, each rack module and the
  Picture's Amount, Scan and Strike (and since 11 Nov how the picture
  responds, which is each hand's picture's, not its sound's): *Same in both* or the hand's own (*Both*
  or the hand's name in the rack and the Picture). Linked writes both hands
  (`handSet`); unlinking copies the edited hand into the other; linking copies
  it back and drops the other hand's own routing depths there. A link is never
  stored: a section is linked while a setup has none of its B fields, and
  with any it is the hand's own only where a B value, as restore makes it,
  differs from A's or a routing on it has its own upper-hand depth
  (`linksSettle`, page and core), so a code from before G6 loads linked
  wherever the hands were one; links survive the layers going off. The Picture amount and Strike
  are per hand (`bPictureAmount`, `bScanStrike`); the rack's Together · A · B
  rows and B's Turn row went, each module's own state is a bit in `timeOwn`,
  and a module the hands share beside one that is B's own plays A's state, as
  Together did. Frequency, Phase, Glide, Interval and Tuning stay shared.
  Additive throughout, no version bump. `handstest.py` holds it, the core's tests the
  core.
