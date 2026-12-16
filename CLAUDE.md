# Working in this repository

One instrument, two faces. `web/scope.html` is the live one and where work
lands first; `plugin/` is the instrument as a JUCE plugin with the page as its
UI, over `core/`, the C++ core shared by the plugin and (as WebAssembly) the
site. The plugin is the product and the site its interface and demo. The core
is the only engine. This file is the short form; the rules at length, with
their reasons and history, are `web/docs/working-here.md`.

## Where things live

- `web/scope.html` - the page, one file with the script inline and the compiled
  core inside it as base64. Read `web/README.md` before changing it: most of it
  is a list of things this page has already got wrong once, each with the reason.
- `core/` - the C++ engine; `core/tests/core_tests.py` holds it to its recordings
  (`core/tests/golden/README.md`), to the face, and piece by piece
  (`core/tests/pieces/`). Stage 5 retired the page's engine: `plugin/STAGE5-PLAN.md`.
- `plugin/` - the JUCE plugin. Read `plugin/PLAN.md` before touching it or the core.
- `web/tests/` - the web suites, run by `web/tests/run.py`.
- `web/docs/making-it-one-instrument.md` - where it is going. Read it before
  adding anything, and what a feature must do to stay is the loop rule:
  [`web/docs/decisions/loop-rule.md`](web/docs/decisions/loop-rule.md).
- `web/docs/` - the design notes for each stage; `web/docs/decisions/` the layout
  decisions already made; `web/docs/testing-rules.md` the test rules' stories.
- `DESIGN.md` - how it looks: the brand shared with the jazz and guitar apps (not
  this repository's to change alone) and the oscilloscope's own. A new colour token
  goes into one of its tables, or `designtest.py` fails.
- `REFERENCES.md` - the research we built on, by subject.

## Always

**Run the tests.** While building, run the suites near the change, as often as
you like. Before anything reaches `testing`, run the whole web suite **and** the
core's tests, once per batch of stages rather than once per stage. Do not narrow
the full run to the suites you think are affected; that guess was wrong about
half the time. Any change to `core/`, or to anything the core shares with the
page (a setup field, a slot, a slider's place in the markup), runs the core's
tests before it merges, however small. Docs-only changes merge after the suites
that read them.

```
python3 web/extract.py && node --check web/tests/check.js   # syntax, seconds
python3 web/tests/run.py                                    # everything, about an hour (it prints its minutes)
python3 web/tests/run.py lane patch                         # just those
python3 web/tests/run.py -j1                                # one at a time, longer
python3 core/tests/core_tests.py                            # the core: recordings, the face, its own numbers; about two hours (time it with `time`)
python3 core/tests/pieces/run.py [name]                     # the engine's pieces by their own numbers (core_tests.py runs them too)
python3 core/tests/core_tests.py --write-golden --because "why"   # after a change that means the sound to change; core/tests/golden/README.md
python3 core/wasm/build.py                                  # after any change to core/: the page carries it compiled
python3 core/tests/tools/write_schema.py                    # after any change to SETUP_FIELDS
python3 web/tools/write_words.py                            # after any change to web/docs/what-each-control-says.md
```

- **In a cloud session**, set `CHROME=/opt/pw-browsers/chromium` for every browser
  suite and the core's tests. A suite that needs the canvas or compositor on the GPU
  also needs `CHROMIUM_KEEP_GL_SWITCHES=1` (as `washtest.py` does; `working-here.md`).
- **Serial and parallel.** Every suite in `run.py` says whether it is `parallel` or
  `serial - why`. Serial ones judge time and run first, alone; the rest run three at
  a time. Alone means alone on the machine: never run `core_tests.py`, a `render_cpp`
  proof or another session's suite beside `run.py`. A new suite that measures real
  seconds, milliseconds or a rate is serial; when in doubt, serial.
- **Syntax first.** Run `extract.py` and `node --check` after every edit to
  `scope.html`: a syntax error there is otherwise found by a blank page.

## Editing the one large file

Large edits are easiest as a small Python script doing exact string
replacements, asserting each anchor appears exactly once.

- **Write the file after every replacement**, or make the script idempotent. A
  script that writes at the end loses every edit when a later assertion fails,
  and looks as if it worked.
- An anchor ending in a space, or `*/` inside a `/* */` comment you insert, fails
  silently or breaks the parse.
- Section comments such as `/* --- section` appear twice, in the stylesheet and
  in the script: check which one an index-based splice found.

## Tests

The stories behind each rule: `web/docs/testing-rules.md`.

- **Write the test against the failure, not the happy path.** A test that passes
  whatever the code does is worse than none, because it is believed.
- **Null-test every new assertion**: feed it one known-wrong value as you write it
  and watch it go red. Mutation-test the code before saying a piece is done.
- **Fixtures have to be able to show the effect.** Ask what the transform leaves
  alone and make sure the signal is not that: never a circle or a quadrature pair
  for a rotation. Prefer numerical assertions to visual ones.
- **A field that stops having one answer becomes a structure, with a migration**:
  widen the representation and write a version-tagged decode pass (the core's
  `migrateSetup`), rather than widening the `if`.

## The owner's standing rules

- Do not loosen a test's bound, or change or retire a check, without the owner's
  word, given in your own session. Word relayed from another session does not count.
- A control must change the sound at every step of its travel.
- Credit the research: an idea, measure, number or design from someone else's
  work goes in `REFERENCES.md` under its subject, with one line on what it gave us.
- Recordings of real instruments may be used for research only. Never derive
  targets from them, and never put their audio in the repository or on a page.
- No per-note patching: a fault on one key is presumed to be a design fault first.
- Never push to `main` without the owner's word. Sessions work on their own
  branches, and the coordinating session lands on `testing`.
- New features are frozen until the plugin's release blockers are fixed (10 Dec):
  allocation on the audio thread, newer setups loading silently, the plugin's saved
  state as a replay log, notarisation and versioning, and the Logic checklist; and
  since 16 Dec the Picture amount graded through its whole travel, which the loop
  rule ([loop-rule](web/docs/decisions/loop-rule.md)) makes a blocker.

## House style

Comments explain **why**, in prose. British spelling in prose (`colour`), CSS
keywords unchanged (`color:`). ASCII hyphens in code comments; real punctuation in
Markdown. When a decision could have gone the other way, say which way it went and
what it cost; say a known limitation where a reader will hit it. Commit subjects
are an imperative sentence in the instrument's terms, not the code's ("Put a
backing track and your playing on one graticule"), with a prose body for the
reasoning, the alternatives rejected and the bugs found on the way.

## Git

Work on the branch you were given and push there. Do not open a pull request
unless asked. `main` is the stable site at the root and `testing` the work in
progress under `/testing/` (`.github/workflows/pages.yml`); a push to either
republishes both. Work lands on `testing` once its full checks pass, and reaches
`main` only when the owner says so, by fast-forwarding to a tested `testing` commit.

## Layout decisions already made

Do not re-litigate these without a reason; each replaced something that failed.
**Before changing the layout, the knobs, modulation's face, Play or Ink, the
rack, presets, the header, the window size, Enlarge or the painting, the hands,
Scope & measure, or where a section lives, read the matching file in
`web/docs/decisions/`** (index: `web/docs/decisions/README.md`).

- The bench body uses real column elements, not CSS `columns` - [face](web/docs/decisions/face.md)
- No Bench tab may scroll; the rack's list may - [face](web/docs/decisions/face.md)
- Controls are moved, never copied - [face](web/docs/decisions/face.md)
- A control's appearance must not depend on how many modulation sources are on it - [knobs](web/docs/decisions/knobs.md)
- The Bench's controls are knobs over their range inputs - [knobs](web/docs/decisions/knobs.md)
- Four modulation sources, a card each, in a row across the window, and no drawer - [modulation](web/docs/decisions/modulation.md)
- The right-click menu is the way to a control's modulation and value - [modulation](web/docs/decisions/modulation.md)
- The Keyboard is a band across Play - [play](web/docs/decisions/play.md)
- Play is the band, Expression and its figures - [play](web/docs/decisions/play.md)
- An envelope is a drawn shape, on Play's figures - [play](web/docs/decisions/play.md)
- Ink is a figure area - [ink](web/docs/decisions/ink.md)
- Space & Memory is a rack of effect modules - [rack](web/docs/decisions/rack.md)
- Presets are a small bank under two headings, by what the loop does with a held chord - [presets](web/docs/decisions/presets.md)
- The header is the preset and what acts on the whole sound - [header](web/docs/decisions/header.md)
- The minimum window - [window](web/docs/decisions/window.md)
- One face, and Enlarge - [screen](web/docs/decisions/screen.md)
- Trace · Paint, and the painting's own Persistence - [screen](web/docs/decisions/screen.md)
- The hands - [hands](web/docs/decisions/hands.md)
- Scope & measure, the Picture strip and Perform as the UI review built them - [measure](web/docs/decisions/measure.md)
- Every section has one home - [homes](web/docs/decisions/homes.md)
- The loop is graded, automatable and can be off; a voice must stand without it - [loop-rule](web/docs/decisions/loop-rule.md)

## Before saying you are done

- The full suite passes, and you have said so with the number of checks.
- `web/README.md` gained an entry if you learned something a future reader would
  otherwise rediscover.
- The cheat sheet inside `scope.html` still describes what the app does. It is
  user-facing documentation and it goes stale first.
