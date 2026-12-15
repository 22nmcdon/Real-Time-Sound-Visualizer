# Working in this repository, at length

`CLAUDE.md` until 10 Dec, less its test rules (`testing-rules.md`) and its layout
decisions (`decisions/`): the rules with their reasons and their history. `CLAUDE.md`
states them short; read this when a rule there seems not to fit.

One instrument, two faces. `web/scope.html` is the live one and where work
lands first; `plugin/` is the instrument as a JUCE plugin with the page as its
UI, over `core/`, the C++ core shared by the plugin and (as WebAssembly) the
site - read `plugin/PLAN.md` before touching either. The plugin is the
product and the site its interface and demo. Where it is going is
`web/docs/making-it-one-instrument.md`: read that before adding anything,
because its first rule is that a feature has to act on the loop it describes.
(A native Python/PyQt6 build, `oscilloscope-poc/`, was retired in that plan's
P0; it is in the history.) The core is the only engine: it began as a port of
the page's own JavaScript, which stage 5 retired (`plugin/STAGE5-PLAN.md`), and
it is held by `core/tests/core_tests.py` three ways - to what that JavaScript
answered for every scenario, recorded while it ran (`core/tests/golden/`); the
face to the core, control for control and run for run through the module the
page carries; and each piece of the engine by its own numbers
(`core/tests/pieces/`), each check with its null. A change that means the sound
to change rewrites the recordings with `--write-golden --because "why"`, which
refuses without a reason and logs it (`core/tests/golden/README.md`). How it looks is `DESIGN.md`: which parts are the brand it shares with the
jazz and guitar learning apps (not this repository's to change alone) and which
are the oscilloscope's own. A new colour token goes into one of its tables, or
`designtest.py` fails. Read `web/README.md` before changing the web build — most of it is a list
of things this page has already got wrong once, each with the reason, and it
will save you rediscovering them.

## Always

**Run the tests.** While building, run the suites near the change, as often as
you like. Before anything reaches `testing` - a push there publishes the testing site
(see Git, below) - run the whole web suite **and** the core's tests, once per batch of stages rather
than once per stage (the owner's call, 10 Nov: a batch costs one wait, and the
cost is that a failure has more candidates). Changes that cannot alter behaviour
- docs, design notes, the info line's words, whose own suite checks them - merge
after the suites that read them. Any change to `core/`, or to anything the core
shares with the page (a setup field, a slot, a slider's place in the markup),
runs the core's tests before it merges, however small: twice in one day the web
suite was green while parity (as `core_tests.py` was called then) was not,
because the web suite runs the page whole and the page agrees with itself. And do not narrow the full run to the suites you think
are affected: on this one-file page that guess was wrong about half the time on
9 Nov (a layout change broke the plugin's checks; a glide change exposed a
harness the wash fix had broken a day earlier).

```
python3 web/extract.py && node --check web/tests/check.js   # syntax, seconds
python3 web/tests/run.py                                    # everything, about an hour (run.py prints its minutes)
python3 web/tests/run.py lane patch                         # just those
python3 web/tests/run.py -j1                                # one at a time, longer
python3 core/tests/core_tests.py                            # the core: against its recordings, the face, and its own numbers, about two hours (time it with `time`)
python3 core/tests/pieces/run.py [name]                     # the engine's pieces by their own numbers, about an hour and a half here (89 min on 15 Dec), CHROME set for eq.py (core_tests.py runs them too)
python3 core/tests/core_tests.py --write-golden --because "why"   # after a change that means the sound to change: rewrite the recordings from the core, the reason logged; core/tests/golden/README.md
python3 core/wasm/build.py                                  # after any change to core/: the page carries it compiled
python3 core/tests/tools/write_schema.py                    # after any change to SETUP_FIELDS: the core reads setups by it
python3 web/tools/write_words.py                            # after any change to web/docs/what-each-control-says.md: the info line's words
```

In a cloud session, set `CHROME=/opt/pw-browsers/chromium` for every browser
suite and the core's tests: the path the suites default to does not exist there, and a
run without it fails in a minute and a half. The container's Chromium also drops
`--use-gl=angle` and `--use-angle=swiftshader` unless `CHROMIUM_KEEP_GL_SWITCHES=1`
is in its environment, which leaves the 2D canvas software whatever else is asked;
`washtest.py` sets it on its one accelerated browser and checks `chrome://gpu`, and a
new suite that needs the canvas or the compositor on the GPU must do the same (the
paint suites need only WebGL, which they get without it - web/README.md, 20 Nov). The cloud environment's setup
script installs the plugin's WebKit and GTK headers and the compiled core's
wasm32 toolchain, and clones JUCE at the plugin's tag into `/opt/juce-<tag>`,
which `plugin/CMakeLists.txt` uses when no `SCOPE_JUCE_DIR` is given - so a
plugin build in a new session needs no fetch.

Every suite in `run.py` says whether it is `parallel` or `serial - why`. The
serial ones judge time and run first, alone; the rest run three at a time
after. Alone means alone on the machine: never run `core_tests.py`, a
`render_cpp` proof or another session's suite beside `run.py`, which cannot see
them - some of the serial suites' flakes until 20 Nov were exactly that. A new suite that measures anything over real seconds, a cost in
milliseconds or a rate is serial; when in doubt, serial.

`web/scope.html` is one file with the script inline. `extract.py` lifts the
script out so `node --check` can parse it; do that after every edit, because a
syntax error in a single-file app of several megabytes (about half of it the compiled core, as
base64) is otherwise found by a blank page.

## Editing the one large file

Large edits are usually easiest as a small Python script doing exact string
replacements with an assertion that each anchor appears exactly once.

**If you write one, write the file after every replacement, or make the script
idempotent.** A script that does ten replacements and writes at the end loses
all ten when the seventh assertion fails — which looks exactly like the edit
having been applied, because the earlier ones printed "ok". That happened three
times in one session and shipped a bug: the edit that made `trig.position`
actually move the window was lost this way and nobody noticed for two releases,
because the test only asserted the offset was *written*.

Watch for two more:

- An anchor string ending in a space, or containing `*/` inside a `/* */`
  comment you are inserting. Both fail silently or break the parse.
- Index-based splices computed from `s.index("/* --- section")` when that
  comment appears twice — once in the stylesheet and once in the script. Check
  which one you found.

## House style

**A control must change the sound at every step of its travel** (the owner, 1
Dec, after Orbit's six controls left it silent at many of their settings). An
effect that can do nothing at some settings gets fewer, combined controls, each
a path through the parameters on which every step changes something, and a
check that measures every step on the sounds it is for, a sine included.

Comments explain **why**, not what, and are written in prose. British spelling
in prose (`colour`), CSS keywords unchanged (`color:`). ASCII hyphens rather
than em-dashes inside code comments; real punctuation in Markdown.

When a decision could reasonably have gone the other way, say which way it went
and what it cost. When something is a known limitation, say so where a reader
will hit it rather than in a changelog.

Commit subjects are a sentence in the imperative, no prefix or ticket, naming
the change in the instrument's own terms rather than the code's — "Put a backing
track and your playing on one graticule", not "feat: add rack live lane". The
body is prose, and it is the right place for the reasoning, the alternatives
rejected and the bugs found on the way.

**Credit the research.** When an idea, a measure, a number or a design comes
from someone else's paper, product, patent or post, add it to `REFERENCES.md`
under its subject, with one line on what it gave us (the owner's, 30 Nov), so
that anyone following an idea starts where we did.

## Git

Work on the branch you were given and push there. Do not open a pull request
unless asked.

The site is published twice (12 Nov, `.github/workflows/pages.yml`): **`main`**
is the stable page at the root, for anyone the owner sends the link to, and
**`testing`** is the work in progress under `/testing/`, for the owner to try.
Work lands on `testing` once its full checks pass (the paragraph on running the
tests, above); it reaches `main` only when the owner says so, by fast-forwarding
`main` to a `testing` commit that has passed them. A push to either branch
republishes both. Never push to `main` without the owner's word. The testing page
keeps its browser storage under a prefix of its own (the top of the page's
script), so the two never read each other's settings or saved sounds.

## Before saying you are done

- The full suite passes, and you have said so with the number of checks.
- `web/README.md` gained an entry if you learned something a future reader would
  otherwise rediscover.
- The cheat sheet inside `scope.html` still describes what the app does. It is
  user-facing documentation and it goes stale first.
