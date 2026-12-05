# A free rack

A design, not built, for the owner to approve. Written 30 Nov on
`claude/free-rack-design`, from `testing` at 628ff6d. The mockup is
`web/docs/mockups/free-rack/index.html`.

> *"The goal eventually is to have it so the rack can be fully customizable, where you can
> add as many reverb, delay, plane, eq, etc. modules into it at any spot, so eventually it
> might get too large anyways. We should make it scrollable when that happens."*
> (the owner, 29 Nov)

## In plain words

Today Space & Memory has six modules, always the same six: the Plane, the EQ, the Phaser,
the Chorus, the Delay and the Reverb. You can switch each one on or off and swap the
middle three around, but you cannot have two delays, or move the reverb to the front.

After this work the rack is a list you make. **Add** puts a module in at any place;
each module's menu can **Duplicate** or **Delete** it; its handle drags it anywhere. Two
delays in a row, a Plane after the reverb to fold its cloud, an EQ at each end: all
allowed. When the list is taller than the tab, **the rack scrolls inside itself**, and
the tabs, the screen, the cards and the Picture strip stay where they are.

Two new kinds of module are coming from a study on another branch: the Plane with a
**Chord** and an **Each note** mode, and **Space**, which places the sound in the
stereo field. A module that acts on each note runs before the notes are added
together, so the rack has a line across it: **Each note** above it, **The chord**
below. The Plane's mode is simply which side of the line it sits on.

Nothing about the sound changes until you change the rack. The first stage of the
work turns today's six into the new list underneath, with not a sample of difference,
before any button for adding a module appears.

## The decisions, as taken

The owner took every recommendation on 1 December, with two brought up to date by what
landed after this design was written: Space (30 Nov), which took the screen's Turn, and the
rebuilt Plane (1 Dec), whose Spin and Orbit always act on each note and whose Crush alone
chooses. Where a section below still argues the older form, this table is the later word.

| # | Question | Decided |
|---|---|---|
| 1 | What does a new sound start with? | **Today's modules, off** (seven since Space: Plane, Space, EQ, Phaser, Chorus, Delay, Reverb), so the face and the host's knobs stay; revisit once Add exists |
| 2 | Which order rules stay? | **Planes at the top (decision 9); everything else free.** Space after the Plane, the EQ second and the Reverb last become where *Add* puts things and what a line says (*repeats the reverb's cloud*), not rules |
| 3 | Two of a kind: which one does the host's knob move? | **The first made of that kind** (by its number, so reordering never moves automation), plus **eight assignable Rack knobs** in a later stage if missed |
| 4 | Two of a kind: which one does the Picture push? | **The first made**, the same one, until the planned picture matrix chooses. This included the Picture's Memory push onto the Plane's Twist slot, which acted in every Plane type (found 1 Dec; `kStageBundles`) until the owner took it out on 2 Dec |
| 5 | Duplicate: does the copy take the original's modulation? | **Yes**, so it sounds the same until you change it |
| 6 | The two hands | **One rack for both hands**, each module linked (*Same in both*) or the hand's own, as each module is today |
| 7 | How big can it get? | **16 modules**, and a **CPU ceiling** of half the voice budget for the rack; Add greys a type that will not fit and says why |
| 8 | The screen's Turn | **Settled by Space** (30 Nov): Turn is Space's; older setups keep theirs where it always acted |
| 9 | Where the note-by-note modules go | **Changed from the line.** With the rebuilt Plane, Spin and Orbit always act on each note and Crush alone has *Chord · Each note*. So there is no line to drag across: **Planes are pinned at the top of the rack**, as many as you like stacked there, and everything under them is free. A Plane dragged under a reverb could not act on each note anyway; the pin makes that true on the face, with nothing to explain |
| 10 | Open modules | **One open at a time, as now**, scrolled into view; folding to fit (`fitRack`) goes once the rack may scroll |
| 11 | The rule "No Bench tab may scroll" | **Reworded** (the wording is under *The face*): no tab scrolls, the rack's list may; a rack nobody grew (the base, every preset, today's modules with every effect on) still fits unscrolled at every `fittest.py` window |

---

## 1. What a setup stores

### Today

A setup is one flat object, each control a field (`SETUP_FIELDS`, the page's table, which
`core/tests/tools/write_schema.py` writes into the core's `schema.h`). The rack is
twenty-odd fixed fields per hand - `delayMix`, `reverbSize`, `eqLow`, `planeTwist` and the
rest, with B twins (`bDelayMix`, `["twin", "delayMix"]`) - and one ordering field,
`fxOrder`, a menu of six (`"pcd"` to `"dcp"`), which the engine is given as an index into
`kFxOrders` in `core/include/scope/plane.h` (the page's `FX_ORDER_STAGES` is the same
table). The engine runs, a sample at a time (`Plane::step` then `Plane::timeStep`): the
Plane's linear and non-linear stage (oversampled), B's turn, the EQ, the three in
`fxOrder`, then the reverb. The Plane first, the EQ second and the reverb last are
written into that function.

The code is the setup's difference from `DEFAULTS`, as JSON, base64 without padding
(`encodeSetup` in `core/include/scope/setup.h`), stamped `v: 15` (`kSetupVersion`, the
page's `SETUP_VERSION`). Structured fields already exist and set the pattern: `mod` is a
string, `"lfo1>gen.phase@0.500;…"`, because the setup is diffed with `!==` and "two arrays
are never equal however identical they are" (the page's `encodeRoutings`); the envelopes'
shapes are strings too.

### Proposed: a list of instances, and fields scoped by instance

One new field, `rack`, a string: the instances in the order they run, by id, separated by
spaces.

```
rack: "pl1 eq1 ph1 ch1 dl1 rv1"          // today's default order, written out
```

An **instance id** is a type code and a number: `pl` Plane, `eq` EQ, `ph` Phaser, `ch`
Chorus, `dl` Delay, `rv` Reverb, and `sp` Space when it lands. The number is the
instance's for life: a new instance of a type takes one more than the highest that type
has had in this setup (kept as the highest in `rack`, plus the ones a routing or a morph
end still names), so a number is never reused while anything could still mean the old
module, and reordering renumbers nothing.

Each instance's settings are **flat fields scoped by its id**, `dl2.mix`, `dl2.ms`,
`rv1.size`, and the upper hand's own, where it has one, with `.b` after: `dl2.mix.b`. A
flat key rather than a nested object, for the reason the setup is flat at all: three
things read it (the bank, a saved setup, a code) and a flat object merges, diffs and
encodes without any of them knowing its shape. A string per instance
(`"dl2": "mix35,ms250"`) was the alternative, and is a few characters shorter; it was
turned down because every reader of a field - restore's rules, the morph, undo,
`setupField`, `schematest.py` - would then need a second parser, and the morph and undo
compare fields one at a time.

The **switch stays what it is.** Off is a view over values (`switchFx`, `fxKept`, the
type's Mix at nought, the Plane's shaping at rest), except the EQ's, which is a field:
`eq1.on`. `fxKept` becomes keyed by instance id rather than type, per hand, and is
forgotten by restore as now.

**The upper hand's link is not stored**, as today (`timeOwn` and `planeOwn` are worked out
by `linksSettle`, never saved). `timeOwn`, a five-bit mask by type (1 phaser, 2 chorus, 4
delay, 8 reverb, 16 EQ), becomes a mask by the instance's place in the core's instance
table, which is never stored either.

### The table: how `SETUP_FIELDS` and `write_schema.py` express a list

`SETUP_FIELDS` keeps one row per field and gains:

- `rack: [RACK_DEFAULT, ["rack"]]` - a new rule: a string of ids, read entry by entry. An
  entry of an unknown type, a repeated id or a malformed one is dropped; past the caps
  (section 5) the rest are dropped; a per-note instance below a per-chord one is moved up
  to the line. So a hand-edited code still plays something, as a bad value in a `within`
  field falls back to its default today.
- A second table beside it, `RACK_TYPES`, one row per type: its code, its zone (`note`,
  `sum` or both) and its parameters, each `[default, rule]` in exactly today's grammar
  (`within`, `menu`, `flag`, `options`):

  ```js
  const RACK_TYPES = {
    delay: { code: "dl", zone: "sum", params: {
      mix: [0, ["within", 0, 100]], ms: [375, ["within", 1, 2000]], sync: [""],
      feedback: [35, ["within", 0, 90]], pingPong: [false, ["flag"]], tone: [100, …], … } },
    reverb: { code: "rv", zone: "sum", params: { mix: [0, …], size: [40, …], … } },
    …
  };
  ```

- An instance field `dl2.mix` has no row of its own; its rule is its type's row for `mix`,
  found by the code before the number. `dl2.mix.b` is read by the same rule and, missing
  or unusable, is A's - the `["twin", key]` rule generalised, so the twins' fifty rows go.

`write_schema.py` writes `RACK_TYPES` into `schema.h` as `kRackTypesPieces`, the way it
writes `kSetupFieldsPieces` today, and `core_tests.py` holds it to the page character for
character. `schematest.py` gains: every type's parameter held to its control in the type's
template (section 6), and `snapshot()` to the table both ways, instance fields included.

`encodeSetup` and the page's `snapshot` change in one place: the default an instance field
is compared with is its type's default, so a module at its defaults costs its id in
`rack` and nothing else.

### The migration: version 16

`kSetupVersion` and `SETUP_VERSION` go from 15 to 16 together (the core's tests already
hold the two equal). One pass in `migrateSetup`, after the 14 to 15 pass, for any code
with `!(v >= 16)`:

1. **The order.** `rack` is written from `fxOrder`'s letters: `pl1 eq1`, then `ph1 ch1
   dl1` in `fxOrder`'s order, then `rv1`. A code at the default order (`pcd`, or no
   `fxOrder`, or one restore would not take) writes no `rack`, since that is
   `RACK_DEFAULT`. `fxOrder` is erased.
2. **The settings.** Each of today's fields is renamed to its instance's: `delayMix` to
   `dl1.mix`, `reverbPre` to `rv1.pre`, `eqCutLowOn` to `eq1.cutLowOn`, `eqOn` to
   `eq1.on`, `planeTwist` to `pl1.twist`, and the B twins likewise (`bDelayMix` to
   `dl1.mix.b`; B's own turn, `bTurn`, to `pl1.turn.b`). A field missing stays missing,
   so its default is the type's, which is today's default for that field. A field of the
   wrong type is moved as it is, so restore reads it as it reads it today: a pass moves
   values, it does not judge them (the house rule since version 2).
3. **The routings.** Inside `mod` and `modB` (whose grammar, `src>dest@amount`, does not
   change), the ten destinations that are a module's become the instance's (section 2):
   `gen.echo` to `fx.dl1.mix`, `gen.reverbSize` to `fx.rv1.size` and so on.
   `modSilent` names sources and is untouched.
4. **The morph's ends.** `morphA` and `morphB` hold slider ids (`delayMix:35`) and are
   rewritten the same way, so a stored morph walks the same controls.

A pass, not a default read two ways: a v16 code with no `dl1.mix` means the delay at its
default, and a v15 code with no `delayMix` means the same, so there is nothing to tell
apart - but the field names change, and only a versioned pass can say which name a code
used.

**"Plays to the bit"** is held by three things (section 5, *Parity*): the goldens are not
rewritten; every setup in the scenarios and in `core/tests/scenarios/library-p8f.json` is
played through the core built from 628ff6d and through the new one, and must agree to the
bit; and every v15 code decoded, migrated, encoded and decoded again restores the same
brain.

### How codes stay short

- A setup whose rack is today's six in today's order writes no `rack` at all, so every
  code made before this, migrated, is the length it was less the old field names' length
  difference (`dl1.mix` is shorter than `delayMix`).
- Instance fields at their type's default are not written.
- A module added costs its id (four characters with its space) and only the fields moved:
  two delays where the second is at 250 ms with a Mix of 40 adds
  `"rack":"pl1 eq1 ph1 ch1 dl1 dl2 rv1","dl2.mix":40,"dl2.ms":250` - about 60 characters
  of JSON, 80 of code.
- A deleted module costs nothing but its absence from `rack`.

---

## 2. Modulation

### Destination ids

Routings name destinations by string id (`MOD_DESTS`, and the core's `genDests` in
`matrix.h`); the accumulator a destination writes into is a slot number
(`slot::Echo`, `slot::Reverb`), which the core keeps in step with the page's `GEN_DESTS`
by a `static_assert`, and which is never stored. Ten of the slots are a module's:

| Today | Becomes |
|---|---|
| `gen.radius`, `gen.twist` | `fx.pl1.radius`, `fx.pl1.twist` |
| `gen.turn` (B's own turn) | `fx.pl1.turn` |
| `gen.echo`, `gen.echoTime`, `gen.delayTone` | `fx.dl1.mix`, `fx.dl1.time`, `fx.dl1.tone` |
| `gen.phaser` | `fx.ph1.mix` |
| `gen.reverb`, `gen.reverbSize`, `gen.reverbTone` | `fx.rv1.mix`, `fx.rv1.size`, `fx.rv1.tone` |

The grammar is `fx.<instance>.<param>`, so a destination says which module it is on, and
the right-click menu, Routings and the search list each instance's by the module's name
and number ("Delay 2 · Mix"). Each type declares which of its parameters take a routing,
today's ten and no more to begin with; a new one is a row in `RACK_TYPES`.

In the core the accumulator gains a block of slots after `slot::Used` (40): a fixed
number per instance place (four covers every type), times the cap on instances. The
instance table maps an id to its place when the rack changes, never per sample. The old
slots go unnumbered rather than renumbered, as the drawings' did in G2.

**The picture's bundles** (`kStageBundles`: Motion onto `gen.echo`, Memory onto
`gen.twist` and `gen.phaser`) name a type rather than an instance: `fx.@delay.mix`,
resolved when the rack changes to the first-made delay (decision 4). With no delay, the
bundle reaches nothing, which is what Motion does today with the delay off except that
Motion can push an off delay's level up from nought (`tailSeconds` says why the core
counts that); with no delay at all there is no line to push.

### Migration of old routings

The version 16 pass above renames the ten inside `mod`, `modB` and the morph's ends. Every
old routing lands on the instance its module became, and `core_tests.py` gains a check
that a corpus with a routing on each of the ten restores the same matrix, routing for
routing, as before.

### When a module is deleted or duplicated

- **Deleted:** its routings go with it, in the same undo step, so Undo brings the module
  and its routings back together. A source left with no routings keeps its silence entry
  only if it has routings elsewhere (`modSilent` already drops an id with none). The
  Picture's bundles move to the next first-made of the type, if there is one.
- **Duplicated:** the copy takes the original's settings, both hands', and **a copy of
  each of its routings**, with the copy's destination id and the same depths, `amountB`
  included (decision 5). The reason: duplicate is for "the same again, then change it",
  and a copy that sounds different from the original because its LFO did not come with it
  is a surprise. The Picture's bundles do not copy: they stay on the first-made.
- **Moved:** nothing about its routings changes. Ids are not places.

---

## 3. Host parameters

The plugin's host knobs are a fixed list (`kKnobs`, eighteen, in
`plugin/src/PluginProcessor.h`; the page marks the same ones, `HOST_PARAMS`). Four are a
module's: `twist` (`planeTwist`), `echo` (shown as Delay mix, `delayMix`), `phaser`
(`phaserMix`) and `reverb` (`reverbMix`). Hosts bind automation by id (VST3 and AU here,
JUCE's default ids), and the house rule is that "none is removed until its replacement
exists, and saved automation maps across" (`making-it-one-instrument.md`, *Removing things
properly*).

### The options

**A. Each of the four is the first of its type.** "First" must not be first in the
chain, or dragging two delays past each other would move a project's automation from one
to the other mid-song. It is **the first made**: the lowest number of that type in the
rack. An old project's `delayMix` became `dl1`, so its `echo` automation drives `dl1.mix`
exactly as before. Cost: a second delay can never be automated. With no module of the
type, the knob moves nothing; its name cannot say so reliably (below).

**B. A fixed set of assignable slots.** Say eight parameters, *Rack 1* to *Rack 8*, each
bound to any rack control from its right-click menu (*Give to the host: Rack 3*). Cost:
the four old knobs would have to keep working anyway (old automation), so B alone is not
an option; the names a host shows are generic, because changing a parameter's name after
the plugin loads is not reliably seen:

- **Logic (AU):** takes the parameter list when the plugin is instantiated and does not
  reliably pick up a name changed later, so the slot would read *Rack 3* in Logic's
  automation menu whatever it drives. (To be confirmed by hand in R6; it is the reason to
  name the slots generically from the start.)
- **VST3 hosts** (Live, Bitwig, Cubase, Reaper, FL Studio): JUCE's
  `updateHostDisplay(… withParameterInfoChanged(true))` reaches them as the VST3 title
  change, which most redraw; how promptly differs by host and version, and the
  plugin's shell test cannot see a host's display, so this must be checked by hand in
  each host before it is relied on.
- **All hosts:** a slot bound to a control of a module the next preset does not have
  moves nothing. The binding has to live with the project, not the sound: stored beside
  the setup in the plugin's state, as `pluginOutput` and `pluginWindow` are, so a preset
  change keeps *Rack 3* meaning the same control where it can.

**C. Both:** the four kept as in A, and the eight slots appended as version 9
parameters after `lfo1rate`, so no index moves.

### Recommendation

**A now, and C's slots as a later stage (R6) only if the owner misses them.** A is what
keeps every old project's automation with no work in any host and no mapping table; it
costs one rule ("first made") and nothing on the face. The slots are real work across
hosts with uneven support, for a need (automating the second delay) nobody has had yet.
If they come, they are appended after the existing eighteen, generic in name, bound from
the right-click menu, and stored in the plugin's state.

The page's gold dot (`HOST_PARAMS`) goes on the first-made module of each of the four
types, and moves to the next first-made when that one is deleted. `headertest.py` reads
`kKnobs`' order and keeps holding it.

---

## 4. The morph, undo, presets, the hands and the plugin's state

### The morph

The morph walks every slider in `MORPH_IDS`, a list read once from the markup ("the
markup stays in the default order" for exactly that reason), and snaps the envelopes'
shapes at half-way where their points differ in number (`msegBlend`). With a free rack
both ends can have different racks.

- **What walks:** the union of the two ends' instances, matched by id. An instance in
  both ends walks each slider between its values, as today. An instance in one end only
  is, at the other end, **at rest**: its type's rest, the same rest its switch takes it
  to - the Mix at nought for the Delay, Chorus, Phaser and Reverb; the Plane's shaping
  controls at rest; the EQ off; Space at its identity. So a reverb only in end B fades in
  across the travel, which is what a morph means.
- **The order:** end A's, with B's own instances in their B places, until half-way;
  then end B's. A swap of order is a snap, as a shape with a different number of points
  is.
- **The EQ's switch**, a field, snaps at half-way, as a menu does.
- **Nothing is allocated while the fader moves:** the union is warmed (section 5) when an
  end is stored, so a host automating the morph never builds a module on the audio thread.
- `MORPH_IDS` stops being read from the markup and is worked out from the rack whenever
  it changes; it was read from the markup because the markup was the rack. The ends'
  stored ids are instance fields (`dl2.mix`), which the version 16 pass writes for old
  ends.

### Undo

Undo records the setup (`snapshot`) once a change has held still for 400 ms after a
trusted event. The rack is in the setup, so add, delete, duplicate and move are each a
step, and Undo puts a deleted module back with its routings. `fxKept`, which undo's steps
already carry, becomes keyed by instance.

### Presets

The bank is written into the core as setups (`core/include/scope/presets.h`, by
`core/tests/tools/write_presets.py`). In the first stage it is rewritten through the
version 16 pass, the figures' hashes (`write_figures.py`, held by `presettest.py`) must not
change, and `honestytest.py` must give the same verdicts unchanged, since nothing heard
changed. `presettest.py`'s rule that every field a preset names comes back out of the
setup it makes extends to instance fields. A preset may later have a rack of its own (two
delays, say); it is then measured under its heading as shipped, as any preset is.

### The two hands, "Same in both" and `linksSettle`

Today each module has a link on its line (*Same in both* or the hand's own, G6), and B's
own modules are bits of `timeOwn`; the rack's order is one for both hands ("the rack is
one column and can show only one", the page's comment by `FX_ORDERS`).

**One rack for both hands, a link per instance** (decision 6):

- Both hands have the same instances in the same order. Add, delete, duplicate and move
  act on both.
- Each instance is linked (*Same in both*: one set of settings, both hands' chains read
  it, and a shared module beside one that is B's own plays A's state, as `timeShare` does
  today) or the hand's own (its `.b` fields are B's settings).
- "A module only one hand has" is an instance that is the hand's own with the other
  hand's at rest. No new concept, and the line already says it.
- `linksSettle` (page and `core/include/scope/restore.h`) works per instance: an instance
  with `.b` fields is the hand's own only where a B value, as restore makes it, differs
  from A's, or a routing on one of its destinations has its own upper-hand depth; else it
  loads linked. `handsEqual`'s rack branches (`kHandPlane`, `kHandDelay` … `kHandEq`)
  become one branch over the type's parameter list. Linking copies the edited hand into
  the other and drops the other hand's own depths on that instance's routings, as
  `setLink` does now.

Per-hand racks (each hand its own list) were considered and turned down: the rack is one
column and can show only one list, two lists double every rule here, and a module only
one hand has is already expressible.

### The Picture's per-hand settings

The Picture amount, Strike and how the picture responds are each hand's (`bPictureAmount`
and its kin) and are not the rack's. What they reach in the rack is the bundles above, on
the first-made module of each type, for whichever hand's chain it is in. The module's
*Picture ·* tag (`fxPictureTag`) shows on that instance only; a second delay shows the
empty tag, which is true.

### The plugin's state

The state is the setup code (`getStateInformation`), plus what the plugin keeps beside it
(`pluginWindow`, `pluginOutput`, `pluginWidth`, `pluginProgram`). An old project's code is
v15 and is migrated on load; its automation on the four module knobs lands on the
first-made instances, which are the migrated ones. If the slots (R6) come, their bindings
are `pluginRackKnobs` beside the setup. The instrument never reads the plugin's own
fields, as now.

---

## 5. The engine

### Two kinds of module

- **On the chord** (`sum`): runs on each hand's summed pair, once per pass. Today's six
  are all of this kind. A *pass* is one pair through the chain: the lower hand's picture,
  the upper hand's, and since 16 Nov again for what is heard of each (`planeH_`, the
  second `Plane` in `generator.h`, used while the Width is not on what is drawn), so up
  to four passes.
- **On each note** (`note`): runs inside the voice, on the voice's pair after it is made
  (in `sound()` in `core/include/scope/voices.h`, after the envelope and the quarter turn
  have made `left` and `a`, and before `c.mix` sums them), once per sounding voice. The
  Plane's *Each note* mode is the first. Space may run either way.

The rack has a line across it: per-note instances above, per-chord below. That is the
one rule nobody can choose otherwise: a note cannot be shaped after it has been added to
the others. A type that runs both ways is on whichever side it is placed (decision 9):
dragging a Plane across the line changes its mode, and the line on its module says which
it is. In Dyad and Mono a hand's pair is the voices already, so "each note" and "the
chord" differ only in Poly; how the Plane study defines *Each note* in those modes is its
call, and this design follows it.

**Not every type may run per note.** A per-note delay keeps two seconds of line per
voice per pass, the reverb half a second per channel; with sixteen voices that is tens
of megabytes for an effect nobody would tell from one on the chord. Each type declares
its zones in `RACK_TYPES`: the Plane and Space both ways, the EQ perhaps later, the
delay, chorus, phaser and reverb on the chord only.

### The engine as a list

`Plane` today is one class doing everything in one fixed order. It becomes:

- a **module per type** (`PlaneShapeStage`, `EqStage`, `PhaserStage`, `ChorusStage`,
  `DelayStage`, `ReverbStage`, later `SpaceStage`), each the arithmetic of its branch of
  `Plane::step` / `timeStep` / `timeTick` moved as it is, with its own state per pass (the
  `TimeFx` fields it uses today) and its own fresh-start (`timeFresh`'s branch for it,
  keyed per instance rather than per bit);
- a **`Rack`** holding the instances in order, given once per block (`setup`) and stepped
  per sample: for each pass, `for each instance in order: stage.step(pass, x, y)`.

The per-sample arithmetic of each stage is unchanged, and the order of floating-point
operations along a pair is the order of the list, so today's six in today's order are
today's sum to the bit. That is the proof the first stage has to make.

The `effect()` path (S1, a live input through the plane) runs the same `Rack` on its one
pass.

### The order rules today, and what becomes of them

| Rule today | Why it was made | Under a free rack |
|---|---|---|
| The Plane first | "Its turn is the screen's rotation, which the trigger and the lanes see before anything copies it" (`kFxOrders`' comment) | The screen's rotation is not a stage at all: it is applied at capture, after the whole chain (`capture.h`, "the turn, before the trigger"). B's own turn and the shaping are a stage, and a Plane after a delay folds the echoes, which is a sound. **Free.** Add puts a new Plane at the top of the chord's zone |
| The EQ after the Plane | A choice (17 Nov), so the chorus and delay repeat the equalised pair | **Free.** An EQ at the end is the usual mastering place |
| The Reverb last | "A tail smeared over seconds is the end of the chain, and a delay or chorus after it would repeat the cloud rather than the figure" | **Free, warned.** Add puts a new module before the first reverb, and a time module after a reverb says on its line *repeats the reverb's cloud*. The reverb's own promise (two networks, nothing crossing, so at Spread nought a line stays a line) holds for the reverb itself whatever follows it |
| The three in one of six orders | The rack was fixed | Any order. `kFxOrders` stays only for the version 16 pass |

So decision 2: **one fixed rule, the line.** What used to be rules become defaults (where
Add inserts) and words (what a line says), which keeps a beginner's rack sensible without
forbidding anything.

**The screen's Turn** (`rotate`) is on the Plane's line today because the Plane was where
the picture is turned, and switching the Plane off takes the turn with it
(`PLANE_SHAPING` includes `rotate`). It cannot be per instance, since there is one
screen. It stays on the first-made Plane's line until Space lands, whose Turn turns what
is heard as well; whether the screen's Turn then joins Space or the screen's toolbar is
decision 8.

### What it costs, and the cap

The governor (`Generator::govern`) adds a fixed cost for the rack to the voices' costs and
thins unison, then voices, until the total is under `kVoiceBudget` (350 units, refitted
17 Nov, `web/docs/budget-on-the-core.md`). Today the rack's term is

```
fixed = passes * ((nonlinear ? planeCost : 0) + (timeOn ? 5.3 : 0))
planeCost = 3.3 at 1x, 30 at 2x, 60 at 4x
```

one number for all five time modules together. A full rack on two hands with both heard
passes is 4 × (30 + 5.3) = 141 units.

Under a free rack the term becomes a **sum over instances**, each type's cost per pass
measured as the plane's and the voices' were (`core/tests/pieces/budget.py` and
`budget_cpp`): `fixed = passes × Σ cost(type, its settings)` for the chord's instances,
and each per-note instance's cost added to `voiceCost` per voice, so the governor trades
it against notes and unison exactly as it trades the shaper. Nothing new about the
governor's rules; only its sum has more terms.

But the governor can only give up voices and unison. A rack of twelve reverbs on two
hands could cost more than the whole budget, and the governor would cut the chord to one
thin note and still be over. So the rack has a **ceiling of its own: the chord's rack
may cost at most half of `kVoiceBudget` at the worst number of passes** (two hands, the
heard pair apart), and the per-note modules at most a quarter of a voice's budget. Today's
full rack (141) is under the half (175) by construction, and a check holds that it stays
so. Where the ceiling bites:

- **On the face:** Add greys a type that would go over and says why (*The rack is full:
  room for one more Delay, or two Phasers*), worked out from the costs and the setup, not
  measured.
- **In a code that asks for more** (a hand-edited one, or one from a later version):
  instances past the ceiling, in chain order from the end, are passed through (they play
  nothing), and each says *over the rack's budget* on its line. The core decides it,
  once per rack change, so the page and the plugin agree.

And a **cap on numbers** for the instance table: **16 on the chord, 4 per note** (decision
7). The ceiling usually binds first; the cap bounds the accumulator's slots and the
instance table, which are fixed-size arrays.

### Real-time safety

A module's memory is large: at 48 kHz, per pass, the delay's two 2-second lines are about
0.77 MB and the reverb's lines, diffusers and pre-delay about 0.42 MB, so with four
passes a delay instance is about 3 MB and a reverb about 1.7 MB; at 192 kHz four times
that. Pre-allocating every type to the cap (16 of each, every pass) would be about 200 MB
at 192 kHz, and was turned down.

Instead, **a pool warmed off the audio thread**, on the pattern `warmCycles` already sets
(`cycles.h`: the drawn cycles' tables built on the message thread "here rather than as
the audio thread loads it", before a setup is handed over):

- `warmRack(setup)` runs where `warmCycles` runs - in `setStateInformation`,
  `setCurrentProgram` and the page's hand-over on the message thread - and makes sure the
  pool holds a built instance, buffers sized for the rate, for every instance the setup
  names that is not already playing. A face edit (Add, Duplicate, a morph end stored)
  warms before it sends.
- The audio thread, loading the rack, **takes** instances from the pool and never builds
  one. An instance the pool lacks (a code that arrived some other way) plays nothing for
  that block and is asked for; the message thread warms it and the next block has it.
  That costs a module switched in a block late in a case that should not happen, rather
  than a glitch in any case.
- A deleted instance goes back to the pool, emptied in place, and is reused or freed on
  the message thread, never the audio thread.
- `prepareToPlay` at a new rate rebuilds the pool there, as `Plane`'s constructor sizes
  its lines today.

Two costs stay as they are and are accepted: a module switched on empties its lines in
place on the audio thread (`timeFresh`, "about 0.7 MB at 48 kHz, once a switch-on"), and a
setup's load allocates small things there ("which allocates, as a preset's load does",
`processBlock`). In the page the core runs in the AudioWorklet and its messages arrive on
the worklet's thread, so the page warms in the message handler between blocks: the same
rule, without a second thread.

**The plugin's latency and tail** follow the list. Each Plane instance with its
non-linear stage on adds its oversampler's 31 samples (`nonlinearDelay`), so
`stageDelay` is the sum, and a Plane added or switched changes the latency reported to
the host (`setLatencySamples`; hosts differ in when they act on a change, some only
with the transport stopped, so a Plane added mid-playback may be heard a few samples out
of line until then - the same as switching today's Plane's shaping on). `tailSeconds`
adds each delay's repeats and each reverb's decay along the chain, at most a minute, as
now.

### Parity: how the tests hold a rack of instances

`core_tests.py` holds the core three ways, and each extends rather than changes:

1. **The recordings** (`core/tests/golden/`): what the page's JavaScript answered, and the
   one thing a stage that changes no sound must not touch. **The first stage runs with
   no `--write-golden`.** The scenarios' setups are old-format and are migrated on the
   way in, which is exactly the claim. `restore.json.gz` records the brain field by
   field, and the brain's rack fields change names; its reader gets a fixed map from the
   old names to the instance ones (`echo.mix` to `rack[dl1].mix`), written once and
   reviewed, so the recording is still the judge and nothing is re-recorded.
2. **The face to the core:** the page's controls against `panel_controls.h`, its schema
   against `schema.h`. Instance controls are made from templates (section 6), so
   `panel_controls.h` gains a table of each type's controls (`kRackRanges`, ids without
   the instance prefix), written by `restore_page.py --controls` from the templates, and
   the panel's `moveSlider("dl2.mix", …)` resolves the instance then the template.
3. **The pieces** (`core/tests/pieces/`): a new `rack.py`, each check with its null:
   - two delays in series equal one delay run twice by hand, sample for sample; null:
     the same with the second delay's time changed must differ;
   - each of the six old orders as a `rack` string equals `fxOrder`'s index on the old
     build, to the bit; null: one order against another must differ on an asymmetric
     fixture (a diagonal line through a phaser and a delay, not a circle, which no
     reordering of linear stages would show);
   - a deleted module is the same to the bit as never having had it; null: one left in
     at Mix 0.01 must differ;
   - the ceiling: a rack past it passes the excess through, and the face's arithmetic of
     what is left agrees with the core's;
   - real time: a rack built from the pool allocates nothing on the audio thread, checked
     as `core/tests/tools/block_alloc_cpp.cpp` checks a steady block (every operator new
     on the thread counted) - a new path that adds, deletes and duplicates modules from a
     warmed pool, and one that walks the morph between racks of different shapes beside
     `morph_alloc_cpp.cpp`'s - with the null those tools already carry: a path that builds
     an instance on the audio thread must read non-zero through the same counter.

And the **before-and-after proof** for the first stage: every setup in the scenarios and
the p8f corpus rendered by the core built from 628ff6d and by the new core, compared to
the bit, in a `render_cpp` run of its own (alone on the machine, as CLAUDE.md requires).

---

## 6. The face

### Adding, deleting, duplicating, moving

- **Add** sits at the head of the rack, outside the scroll, and opens a menu of the types
  with what each does in a line, and the ceiling's word where it binds. The new module
  goes in where Add puts it: the chord's zone before the first reverb (or at the end if
  there is none), a per-note type at the end of the per-note zone. It arrives **switched
  on at its start** (`FX_MIX`, `PLANE_START`; the EQ on and flat with its editor open, as
  its switch does now), since a module added off is a module you then have to find the
  switch of. It is opened and scrolled to.
- Each module's line gains a **menu** (its dots): *Duplicate*, *Delete*, *Move up*, *Move
  down*. Delete asks nothing; Undo is the safety, as everywhere else on the face.
- The **handle** drags a module anywhere, across the line as well (changing a two-way
  module's mode), and the arrow keys move it as today. Today the handle writes the hidden
  `#fxOrder` menu "so the plugin's core hears it as any menu"; that becomes a hidden text
  input `#rack`, as the envelopes' shapes are hidden text inputs (`#envShape`), which the
  core's panel hears as text and every edit to the rack goes through.
- The modules' names carry a number only when there are two of a kind (*Delay*, then
  *Delay 1* and *Delay 2*), so today's rack reads as it does.

### The markup

Today the six modules are written once in the page (`#planeGroup`, `#eqModule` … in
default order), and "the modules themselves move, which the morph survives only because
`MORPH_IDS` is read once from the markup". Under instances each type's markup is a
`<template>`, and an instance's module is made from it with ids prefixed by the instance
(`dl2-mix`). Made, not copied: the controls are the instance's own and nothing else has
them, so the rule "controls are moved, never copied" holds (two elements with one id is
what it guards against).

The first stage changes no markup: the six static modules are the instances `pl1` to
`rv1`, and a table binds each static control to its instance field (`delayMix` to
`dl1.mix`). The second stage moves to templates; the cost is that about two dozen suites
name the rack's controls by id (`delayMix`, `reverbSize`, `planeTwist` …, about a thousand
references across the web and core tests), which a helper (`fxControl("delay", "mix")`,
the first-made delay's control) and a mechanical rename take care of. A legacy id kept on
the first-made instance's controls would have spared the rename and was turned down: it
would be a control answering to two names, which is the field-with-two-answers this house
already learned to widen rather than patch.

### Scrolling, and the rule it changes

The rack scrolls inside itself when it is taller than the tab: the Space & Memory tab's
body keeps its height, the tabs' cards, the screen, the modulation cards and the Picture
strip stay put, and only the list of modules moves. Its head (the tab's title line and
Add) stays at the top, and the line between the zones is sticky while the per-note zone
is in view, so you always know which side you are on.

That changes a rule the owner set, by the owner's word. **The new wording for CLAUDE.md**,
replacing the first sentences of "No Bench tab may scroll":

> - **No Bench tab may scroll; the rack's list may** (30 Nov, the owner's, for the free
>   rack: `web/docs/free-rack.md`). The Bench is three tabs along the loop - Play, Ink,
>   Space & Memory - and one tab at a time must fit: nothing in Play or Ink, and nothing
>   in Space & Memory but its list of modules, may ever scroll or be cut. The rack's list
>   scrolls inside itself once the player has added more modules than the tab holds; its
>   head and Add do not scroll, and nothing else on the face moves when it does. A rack
>   the player has not grown - the base, every preset as shipped, today's six with every
>   effect on - must still fit without scrolling at every window `fittest.py` measures,
>   so the scroll is something you cause, never something you open the instrument to.
>   A section that would crowd a tab still goes to another one; scrolling is not a
>   licence for any other section to grow.

### What folding becomes, and one open at a time

`fitRack` folds the other modules to their lines while one is open "only if the tab would
scroll with their knobs showing", decided by room. With a scrolling list there is room
for everything, so **`fitRack` goes**; its reason was a rule that no longer holds for the
list. **One module open at a time stays** (decision 10): it is what keeps a long rack
readable, and opening one scrolls it into view (nearest edge, so the list moves as little
as it can). The folded line - icon, name, switch, what it is doing, main knobs - stays as
it is in the unfolded state; the tight fold (`data-tight`) goes with `fitRack`.

### How `fittest.py` should measure a rack that scrolls

`fittest.py` measures every tab across every shape at six windows (1660x1050, 1400x900,
1100x860, 1200x680, 1100x680 and 960x600 at 90 per cent). For the rack it gains, each
with its null:

- **The tab never scrolls:** with sixteen modules, the bench body's `scrollHeight` equals
  its `clientHeight`, and the rack's list is the only element in the tab whose
  `scrollHeight` exceeds its `clientHeight`. Null: the same rack with the list's
  `overflow` set to visible must fail the first half.
- **Nothing else moves:** the tabs' cards, the screen, the cards row and the Picture strip
  measured to half a pixel with six modules, with sixteen, and with sixteen scrolled to
  the end, all identical (the `patchtest.py` way). Null: a rack that grows the tab by a
  pixel fails.
- **Every module is reachable:** scrolled through, each module's line comes fully into
  the list's box at some scroll position, and the open one is fully in view after it is
  opened. Null: a list cut short by a pixel at the bottom fails the last module.
- **The default does not scroll:** the base, every preset, and today's six with every
  effect on and each in turn open (`rackOpened` today), at every window: the list's
  `scrollHeight` is its `clientHeight`. This is the old guarantee, kept for the rack nobody
  grew. Null: a seventh module must make it fail at 960x600.
- **Head and line stay:** Add and the tab's title keep their boxes while the list scrolls,
  and the zones' line is in view whenever any per-note module is.

`racktest.py` holds the editing (add, delete, duplicate, move, across the line, undo of
each, the ceiling's word), with real mouse and keys where a dispatched event would not be
a trusted edit.

---

## 7. The picture

**Where the screen and Scan tap the chain does not change.** The screen captures each
hand's picture pair after the whole chain (`outL`/`outR` and `outBL`/`outBR` out of
`Generator::block`); the screen's Turn is applied at capture, before the trigger
(`capture.h`); the phosphor and the painting are built from what is captured, and Scan,
the picture stage's readings, the photocell and the score read the phosphor. What is
heard is the heard pairs through their own pass of the same rack (`planeH_`). So the
screen always draws the end of the chain, whatever the chain is.

**What changes is what the end of the chain can be.** Today it is always the reverb, and
the reverb was built so a figure survives its tail (two networks, nothing crossing, so at
Spread nought the channels are equal to the bit and a line stays a line). After this a
module can follow the reverb: a Plane after it folds the cloud, a delay repeats it, a
Space widens it. Each is a picture as well as a sound - which is the instrument's point -
and none of it breaks a rule, because the rules are about the loop, not the look: Scan
reads whatever the screen holds, and the loop's bounds (`LOOP_TOTAL`, the reach, the
limiter last) are on destinations and are untouched. Three things to keep honest:

- A module after a reverb gets a word on its line (*after the reverb: shapes its
  cloud*), information, not a rule, as the reverb's *keeps a held chord moving* is.
- `honestytest.py` measures presets as shipped (the owner's rule of 17 Nov), so a
  player's rack never has to keep a heading; nothing changes there.
- Per-note modules act before the hands' pictures are summed into a lane, so the picture
  of an *Each note* Plane is each note folded and then drawn together, which looks
  different from a folded chord; that is the Plane study's to show, and the screen needs
  nothing new for it.

---

## 8. Stages

Each lands on `testing` whole, behind the full web suite and the core's tests, as
CLAUDE.md requires. Sizes are rough, in lines changed including tests.

| Stage | What | Sound or face change | Size |
|---|---|---|---|
| **R1. Instances underneath** | The `rack` field, `RACK_TYPES`, the `["rack"]` rule, `write_schema.py`; the version 16 pass (order, fields, routings, morph ends); the core's `Plane` split into stage classes and a `Rack`; per-instance accumulator slots and `fx.<inst>.<param>` destinations; `timeOwn` by instance; `linksSettle`, `handsEqual`, `tailSeconds`, the off-means-off gate and the governor's term over the list (costs as today: one lump for the time modules, so the governor asks the same); the page's snapshot and restore through a binding table onto today's static markup; `presets.h` rewritten through the pass; `pieces/rack.py`; the before-and-after `render_cpp` proof. | **None.** Goldens untouched; figures' hashes and honesty verdicts unchanged | Large: ~3,000 lines, about half in the core; two batches (core, then page) |
| **R2. Modules from templates** | Each type's markup a `<template>`; instance ids; `MORPH_IDS` from the rack; `panel_controls.h`'s type tables; the suites' rename through `fxControl`. | **None**, measured: `patchtest.py`'s boxes identical before and after at six windows | Medium-large: ~1,500, most of it mechanical rename |
| **R3. Any order** (built 2 Dec; below) | The handle and arrow keys move any module anywhere in the chord's zone; `#fxOrder` becomes `#rack`; Add's defaults and the after-the-reverb words; `kFxOrders` kept only for the pass. | Only when the player reorders | Small-medium: ~500 |
| **R4. Add, delete, duplicate, and the scroll** | Add's menu, the module menu, routings deleted and copied with modules; per-type costs measured (`budget.py`) and the governor's sum by type; the ceiling and its words; the cap; the warmed pool (`warmRack`) and the real-time check; the rack's list scrolling; `fitRack` removed; the CLAUDE.md rule reworded; `fittest.py`'s scroll checks; `racktest.py`'s editing checks; the cheat sheet. | Yes: the feature | Large: ~2,500 |
| **R5. Each note** | The zones and the line; per-note instances in the voice (`sound()`), their pool per voice on the `spareShapers` pattern, their cost in `voiceCost`; the Plane's *Each note* mode as its zone, and Space as a type - both from the study on the other branch, landed here as rack types. | Yes | Medium-large: ~2,000, depending on the study |
| **R6. The host's Rack knobs** (only if wanted) | Eight assignable parameters appended as version 9; *Give to the host* in the right-click menu; `pluginRackKnobs` in the state; a hand check in Logic, Live, Bitwig and Reaper. | Host only | Medium: ~800 |

### R3, as built (2 Dec)

- **The box.** `#rack` is a hidden text box holding the rack (`"pl1 sp1 eq1 ph1 ch1 dl1 rv1"`),
  which the handles and the arrow keys write and the core's panel hears as text
  (`restore.h`'s `rackMove`). It takes only **an order of the instances the rack already holds**:
  which instances there are is R4's Add and Delete, which must tell the matrix too, so a text
  naming another set is refused, page and core alike, and the rack stays. A Plane named lower is
  read pinned back, as a hand-edited code is. The instrument keeps its hand on the box as the
  rack it made, so a project reopens in the order that played.
- **The face reads the rack as it is.** `faceSetupOf` (page and core) no longer turns today's
  seven into `fxOrder`; the face's table has `rack` where `fxOrder` stood, so the setup's fields
  are unchanged and `schema.h` with them. `kFxOrders` stays only for the version-17 pass, the
  recorded runs' old order call, and a hand an old plugin project keeps on the order menu, which
  still reorders the phaser, chorus and delay where they stand (`rackReorder`, `hostHand`).
- **Add's places are written down** as `rackAddAt` (setup.h, and the page's twin): each type
  where today's order would put it - before the first module today's order puts after it, else
  at the end. Until R4 it only places on the face a module a code left out of the rack.
- **After the Reverb** a module's line begins *after the reverb: shapes its cloud* while it is
  on. Section 5's *repeats the reverb's cloud* became this one phrase for every type, since a
  Space or an EQ after the reverb does not repeat anything.
- **The morph leaves the order**, as it leaves every menu; nothing in this design asked
  otherwise, and the morph still walks sliders only. Undo makes a move one step.

### R4, as built (3 Dec)

- **Add and the dots.** *+ Add* at the head of the rack, outside its list, opens a menu of
  the seven types, each a line of what it is; a module's dots (`.fx-menu`, every module, the
  Plane included) open Duplicate, Delete, Move up and Move down. A greyed item says why in its
  title and under its name. A module added arrives **on, at its start** (`switchFx` with
  nothing kept), where `rackAddAt` puts it, opened (the EQ's editor excepted) and scrolled to.
  A **duplicate stands straight after its original** (the design left where; next to it is
  where you look), with its settings, both hands, its link and its routings, each routing
  copied onto the copy's own destination.
- **One Plane in R4.** A second Plane is the per-note zone (R5's pool and study), so Add and
  Duplicate grey the Plane while the rack has one, saying so, and a code naming two keeps the
  first. The rack's cap of sixteen counts the Plane.
- **The first-made answers to today's names.** Each type's first-made instance - the lowest
  number the rack holds of it - is the one `delayMix`, `gen.echo`, `dl1-mix` on the face, the
  host's knobs and the Picture's pushes reach (decisions 3 and 4), and it stands in its type's
  own engine slot (`rack_places.h`: seven places then fifteen further slots), so a rack of one
  of each is R3's to the bit. Every further instance keeps its instance's names everywhere
  (`dl2.mix`, `fx.dl2.mix`, `dl2-mix`) and a further slot. Delete the first-made and the next
  lowest takes its place: its state moves into the type's own, its bank and time move with it
  by identity in the engine, its routings take today's names, and the push follows
  (`pieces/rackedit.py`, with a mutant whose push stays on dl1 as its null). Inside the core's
  brain and the page, `dl1-...` means the first-made whatever its number (`rackCanonical`,
  `rackRealId`; the page's `el` aliases), so no caller had to learn which is first.
- **Names carry the number while two of a kind stand** ("Delay 2"); a new module takes one
  more than the highest number the rack or any routing names, so a routing left naming a
  deleted instance never lands on a new one.
- **The set changes through `rackEdit`**, a control whose text is the new rack and the copies
  (`"pl1 ... dl1 dl2 rv1|dl2=dl1"`), never the `#rack` box, which still refuses another set.
  The page changes the routings itself and sends them as it always does; the instrument folds
  the edit into its setup (the copies' fields written, a deleted instance's fields and hands
  erased, the box's hand dropped), so a project saved after an edit reopens it.
- **Costs and the ceiling.** `budget.py` timed each type's module in its plain mode against the
  Plane's own pass at 2x (30 units), eleven rounds natively: medians space 13, EQ 11, phaser 19,
  chorus 12, delay 13, reverb 20, and `kRackCost` was the dear end, {14, 12, 20, 13, 14, 21}.
  The first-made of each type stayed the governor's lump of 5.3, so every older sound gave up
  what it gave up before. The same measure said one of each costs about 90 a pass, a refit for
  the owner to hear rather than a stage's to make. It was made on 4 Dec (below). Each further
  module on added its type's cost (`rackExtraCost`). The ceiling counts the further modules
  only - one of each type is every rack's by right - at four passes (two hands and the heard
  pair) against half the voice budget, 175. With R4's costs two more reverbs fitted and a third
  did not, and three more delays fitted (3 x 14 x 4 = 168) and a fourth did not; since 5 Dec, with
  the costs measured and the ceiling at 132 (below), it is one more reverb and three more delays. Past it Add greys a type and says how many of each still
  fit, and a code over it plays nothing of the further modules from the chain's end (`rackOver`,
  page and core).
- **The pool.** Each type's banks come from a store keyed by rate, warmed off the audio thread
  (`warmRack`): the plugin on its message thread before handing over a setup, an edit, a
  program or a state (`warmsItself` false), the site's core in `load` and the edit itself. The
  audio thread only try-locks the store; a missing bank plays the module through and says it
  is wanting. `block_alloc_cpp rackedit` edits the rack every eighth block with nothing
  allocated in a block, and its null `rackeditcold` reads the banks made when nothing was
  warmed. The matrix is compiled in the edit, not at the next block, which allocates as a
  setup load does.
- **The scroll, and the fold kept for a rack nobody grew.** The rack's list (`#rackList`)
  scrolls inside itself, its head and Add fixed and nothing else on the face moving
  (`fittest.py`: sixteen modules, every one reachable, the default unscrolled, each with its
  null). **`fitRack` did not go whole**, against section 6: in a rack of at most one of a type
  it still folds the closed modules when the tab would otherwise need to scroll, because with
  every effect on that fold is what fits today's seven unscrolled at 1200x680 and under, which
  decision 11 requires. A grown rack never folds; its list scrolls. The cost is two behaviours,
  by whether the rack was grown.
- **Undo takes an add, a delete or a duplicate as one step each**, routings and all, since the
  rack and the routings are both in the setup it records.
- **Known limits.** The morph walks the first-made's sliders only (`MORPH_IDS` is fixed); a
  further module's knobs stay put across it. A further EQ shows its seven knobs on its line;
  the drawn editor is the first EQ's. The governor costed the first-made by the lump until 4 Dec.

### The governor costs the rack by type (4 Dec)

The owner's call after a heavy rack dropped out in Logic: the governor believed there was room
it did not have. Re-measured before anything changed (`core/tests/pieces/budget.py`'s rack case,
natively, eleven rounds alone on the machine), and the lump replaced by what was measured.
`rack_places.h` holds the numbers and how each was taken.

- **What the measure found.** The rack's costs do not add: each type alone summed to 95 a pass,
  all six on were 48.8. There is a running cost, paid once while any module but a Plane runs, and
  the singles and the six agree on it exactly: about 9 a pass, the types' shares 4.9 (Space), 3.3
  (EQ), 10.5 (phaser), 3.9 (chorus), 4.7 (delay) and 12.5 (reverb). Two hands are not twice one: a
  module does part of its work once per rack per sample (its sweep and coefficients) and part once
  per pair, and two hands double only the pairs. A further module is dearer than its type's share,
  and a further reverb in two hands is about four times its first's pair work. The modes on top
  (Drift, the shift, Phosphor) hold as measured on 1 Dec.
- **What the governor asks.** A running cost of 6 per rack and 4 per pass; each first-made module's
  tick per rack and step per pass, {3, 1, 9, 0, 1, 0} and {2, 3, 2, 5, 5, 14}; each further module
  its own, {6, 3, 9, 4, 6, 0} and {1, 3, 6, 4, 3, 28}. The ticks are asked once per hand while the
  upper hand has any of the rack as its own, since every module then ticks twice. In whole units at the
  dear end, so every case measured asks at least its median and no more than 1.15 times it: one of
  each 55 a pass (measured 48.8), in two hands 90 (79.6). The lump asked 5.3 for both.
- **What changes for the player.** Nothing in the bank gives anything up at any chord up to twelve
  notes a hand, in one hand or two, at blocks of 128, 512 or 1024 (the block size changes nothing).
  Of the old library's 268 setups, 8 give up more than before, all two-handed with eight to twelve
  notes a hand: one unison copy more, from a note or two a hand sooner (Supersaw and Choir at eight
  a hand, keeping six copies of seven where they kept seven), or Piano and strings giving up its
  pad's third copy at twelve a hand. No setup gives anything up at four notes in one hand. The other
  way: every effect on, a second delay and a second reverb, a three-copy saw with twelve notes a
  hand in two hands asked the old governor 321, so it kept every note (a copy given up), and measured
  513 of the 350 (the median of eleven rounds). The new governor asks 348, gives up the unison and 17
  of the 24 notes, and measures 363 (rounds 230 to 503): the rack alone is about 305 of the 350 there,
  which leaves room for seven plain notes. In one hand the same rack asked 210, measured 320, and now
  asks 314: under the budget either way, so nothing is given up.
- **The ceiling, lowered to 132 (5 Dec, the owner's call).** It still counts the further modules only,
  each at a further module's share (`kRackCost`, which keeps its meaning), and one of each type is still
  every rack's by right. But at the worst passes - two hands, each with its rack its own, so every module
  ticks twice - one of each asks the governor 208 (read off it, and within the measure's noise), and the
  old ceiling of half the budget, 175, on top asked 383 of the 350 before a voice played, which the
  governor cannot bring under since it never lets the last voice go. The ceiling is now what leaves a
  plain note in each hand room after one of each: 350 - 208 - 2 x 4.5 = 133, set at 132, 33 a pass.
  What it cost: one further reverb fits (112), as on 4 Dec; three further delays where four did on 4 Dec
  (three in R4); four Spaces, five EQs, two phasers, four choruses. `rackedit.py` holds the sum, with
  175 as its null, and the page's `RACK_CEILING` to the core's.
- **The owner's own setup** (24 Nov, `unisoncuttest.py`), three notes a hand in two hands, keeps one copy of
  seven in each hand where it kept two and three. Timed natively with the governor kept out of the way,
  two and three copies cost 382 of the 350 (the governor's sum 375) and one in each 328 (its sum 343), so
  two and three ran over, as the owner heard ("almost cuts out"), and one in each is what fits. The owner
  asked on 5 Dec for the two-hand costing to be refined first; measured, it needed nothing for this setup:
  its sums track the measure within the noise at one, two and three copies, and a cheaper two-hand term
  would have let in the two and three that run over. (A reading of 276 for one in each, reported on 4 Dec
  as an over-ask, was one noisy run; three later runs read 328 to 337.)
- **Known limits.** All six on in two hands, linked, asks 180 and measured 157 to 168, so the governor
  is about a tenth dear there. The Plane bending beside the rack shares
  about 5 of its running cost, which is still asked.

### R5, as built (3 Dec)

- **What a further Plane is.** Up to four Planes (`kRackPlanes`, decision 7's four on each note),
  each acting exactly as the first does: on each Poly voice before the sum, and on the pair in
  Mono and Dyad (where a hand's pair is its notes); Spin and Orbit always so, Crush by its own
  *Chord · Each note*. A second Plane set to a type plays what the first set to it plays, to the
  bit (`pieces/noteplanes.py`, type by type). Only the first has the matrix and the turn from an
  older setup, and only the first takes the Picture's Memory push (decision 4).
- **No line is drawn** (decision 9, the later word over this table's "the zones and the line").
  The Planes are the per-note zone: pinned at the top, and each Plane's line says where it acts.
  Every note-wise part acts before every chord-wise one whatever the stack says - a note cannot
  be shaped after it is summed - so a Crush on the chord above a Spin on each note acts after it.
  The cost: the stack's order is not always the order heard, which the lines have to say.
- **The Planes stand in the order they were made, and have no Move.** By number: the first-made
  is always the first to act, which keeps its state where the engine and the face keep it (unit
  0, `plane`) and the Picture's push on the top Plane. A code naming them otherwise is read in
  that order, a fifth dropped. The cost: to put an Orbit before a Spin you delete and add again.
  Reordering the Planes among themselves is a small change if it is missed; the engine runs them
  in any order already.
- **No ceiling of their own.** Section 5 asked the per-note modules to cost "at most a quarter of
  a voice's budget". A ceiling is a property of the rack alone (R4's rule), so it would have to
  count a Plane at its dearest type, Orbit's bank at 40 a voice: two further Planes would fit
  under 87.5 and the four of decision 7 never could. So the cap of four bounds them, and the
  governor costs each on each voice as it costs the first's (its bend, Spin and bank, a level
  match a hand, its rings let go), stepping the bends and the banks down with the first's before a
  copy or a voice goes. A rack of four Orbits on a big chord keeps fewer notes; that is the
  governor's job, and the owner's to hear.
- **The pool per voice.** Each further Plane's state on a voice is a set (`NoteState`: the bend's
  oversampler, Spin's and Orbit's instances, the Mallet) taken from spares made with the
  generator (`VoiceContext::spareNotes`, sixty-four, as many as the other spares) when a voice is
  born into a rack with one, and given back when it goes: the spareShapers pattern, prefilled,
  so a voice born, stolen or let go allocates nothing (`block_alloc_cpp noteplanes`). A voice past
  the sixty-four plays its further Planes as nothing rather than make a set; the governor never
  lets that many play with a further Plane's cost on each.
- **A Plane moved keeps its state.** The first deleted with another left, the next takes its
  place - its fades, its rings, its voices' sets moved into the first's - as a module's bank goes
  with it in R4 (`Rack::setUnits`, `Generator::planesFollow`, run as the order is set).
- **A lone further Orbit rings the voice at its full quarter turn**, as the first does, so it
  sounds the same whichever Plane it is; after another Plane on the note it rings the pair that
  Plane made, at the Width it is heard at, as the first's Orbit on a Dyad's pair does.
- **Each bend is as late as its oversampler**, so the latency a host is told is the sum along the
  stack (two Crush bends at 2x, 62 samples).
- **Space stays a chord module.** It landed as a rack type in R1 (decision 1's seven), and with
  decision 9 only Planes are pinned per note; a Space on each note would spread a chord's notes
  across the field, which is a new effect for the owner to ask for, not this stage's to add.
- **Known limits.** The morph walks the first Plane's sliders only, as R4's further modules; the
  oversampling is one for every Plane, each Plane's buttons writing it; the Plane amount, the
  host's knob, is the first's.

R1 is the one that proves the migration and must ship alone, with nothing to see. R2
could fold into R1 if R1's page batch is small enough, but separating them means a
failure in R1 is a sound or a code and a failure in R2 is a box or an id, never both.
R3 is independent of R4 and is where the owner first hears anything. R5 waits for the
study.

---

## 9. Open questions for the owner

1. **What does a new sound start with: today's six modules, off, or an empty rack with
   Add?** *Recommended: the six*, at least until R4 is in use. The first stage must keep
   them anyway, the four host knobs have something to drive, and every preset was made
   with them. An empty rack is tidier and makes Add the first thing you touch; it can be
   tried after R4 by changing `RACK_DEFAULT`, which is a version bump with a pass that
   writes the six into older codes, so nothing old loses a module.

2. **Which order rules stay?** *Recommended: only the line between each note and the
   chord.* The Plane first, the EQ second and the Reverb last become where Add puts
   things and what a line says. The cost: a player can put a delay after the reverb and
   get a smeared repeat; that is a sound some people want.

3. **The host's knobs with two of a kind.** *Recommended: the first made of each type
   (lowest number), and the assignable Rack slots only if missed.* The cost: a second
   delay cannot be automated from the host until R6.

4. **What the Picture pushes with two of a kind.** *Recommended: the first made*, the
   same instance as the host's knob, so there is one rule for "the delay" when there are
   several. Pushing all of them was the alternative; with three delays Motion would push
   three times as hard. The planned picture matrix will let you choose; until then the
   *Picture ·* tag says which one.

5. **Duplicate and modulation.** *Recommended: the copy takes copies of the original's
   routings.* The alternative, a bare copy, is one more step to undo when you wanted the
   same again.

6. **The hands.** *Recommended: one rack for both, each module linked or the hand's own.*
   Per-hand racks would let the lower hand have a delay where the upper has a reverb, at
   the cost of a second column or a switch on the rack; a module the other hand has at
   rest already does most of that.

7. **The limits.** *Recommended: 16 modules on the chord, 4 on each note, and a CPU
   ceiling of half the voice budget for the chord's rack.* Today's full rack is under it.
   Higher limits mean fewer notes when the rack is full; the ceiling is one number to
   change after listening.

8. **The screen's Turn.** It is the screen's rotation, not an effect, and is on the
   Plane's line by history. *Recommended: leave it on the first Plane's line until Space
   lands, then decide* between Space's Turn (which turns what is heard too) and the
   screen's toolbar.

9. **The Plane's mode as its place.** *Recommended: the Plane's Chord or Each note is
   which side of the line it sits on*, so there is one control for it, the handle. This
   needs the Plane study to agree; if it wants a switch on the module, the switch moves
   the module across the line.

10. **Open modules.** *Recommended: one open at a time, as now*, scrolled into view;
    folding to fit goes. Several open at once is the alternative, and with a list that
    scrolls it is possible; it makes a long rack a wall of knobs.

11. **The rule's new wording** (section 6, *Scrolling*): approve or amend it before R4
    puts it in CLAUDE.md.
