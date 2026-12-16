# Presets and the browser

The bank under Settled and Breathing, and how a preset is added.

These were in `CLAUDE.md` under *Layout decisions already made* until 10 Dec,
moved here whole so that every session no longer loads them. Do not re-argue them
without a reason: each replaced something that failed. Where the 10 Dec review measured
a decision not to hold, a dated line under it says so; the decision is still the owner's.

- **Presets are a small bank under two headings, by what the loop does with
  a held chord** (P8g and P8h, `making-it-one-instrument.md`): *Settled* (a
  note moves the sound as it strikes the screen, and it comes to rest while
  held) and *Breathing* (it moves while held and stops when let go, or goes
  on under the sustain pedal). The browser (F6) is three columns: the
  headings down the left, each with what it means in a line, Saved last;
  the heading's sounds, each with a thumbnail of its figure; and the chosen
  one, larger, with what to listen for and what to watch for (two short
  lines, the first also its card's), its whole description and *Load*, which loads it and
  leaves the browser open (choosing a card loads nothing). A section rail
  only when a heading has more than one section. No search. Its footer took
  Settings' Presets section: save (with the figure of what is sounding),
  delete, and the setup code with Copy and Paste. The thumbnails are the
  instrument's own figures, drawn into the page by
  `core/tests/tools/write_figures.py` with a hash of each preset, which
  `presettest.py` holds them to. The plain
  sound is not a preset: the page and the plugin open on the base
  (`BASE_SETUP`, a still sine) and *New* goes back to it. It replaced 268
  presets in three menus, which the owner liked none of, and then four
  headings, of which Wandering rested on a latch (cut: arpeggiated chords
  defeat any rule for when a latched chord gives way, and the pedal is told)
  and Open was the base dressed as a preset. `honestytest.py` measures every
  preset's sound, as shipped, against its heading and requires it to fail the
  other, and the base to be still. A preset answers to its heading as shipped
  and to nothing else (17 Nov, the owner's rule): a change it does not
  contain - a reverb, a Plane or an EQ switched on - may take it under the
  other heading, which is not a fault, so no check holds a preset to its
  heading under a change, and no setting elsewhere is chosen to fit a preset
  it is not on; `presettest.py` requires every field a preset names
  to come back out of the setup it makes, the bank's shape (a split under
  each heading, Settled at Picture nought, Breathing with the loop at work)
  and every preset to name the Picture amount. Add a preset under the
  heading it measures as, with its description and its two short lines,
  what to listen for and what to watch for (twelve to sixty characters each,
  which `presettest.py` holds), then write `presets.h` (and the base) out with
  `core/tests/tools/write_presets.py` and its thumbnail with
  `core/tests/tools/write_figures.py`. The old library is kept whole as a
  test corpus (`core/tests/scenarios/library-p8f.json`,
  `web/tests/corpus.py`): a suite that wants a known sound under a check
  opens it from there, and one testing the preset mechanism picks a bank
  preset by what it needs, never by name - the bank is meant to change by ear.
