# The piano, round 26: a playable study piano (9 Dec)

The owner could no longer choose between versions by listening to clips: "it's getting very hard to choose when I can't actually play it
myself." This round makes round 25's piano playable in the browser. Every part the knock study took apart is on a switch, so the knock
can be found by ear while playing.

    python3 web/docs/listening/lead-over-bed/piano26/build.py                         # make_engine.py, then piano.wasm, and the native build
    CHROME=/opt/pw-browsers/chromium python3 web/docs/listening/lead-over-bed/piano26/test26.py   # test26.json

Then serve this folder and open `index.html`. A worklet needs http, so a file opened from disk will not play.

## What it is

- **`engine.cpp`** is round 25's renderer (`piano25/piano25_render.cpp`) made into a block engine by `make_engine.py`. Each change is an
  exact replacement asserted to match once, and marked "Round 26".
  - The renderer's `main()` becomes a C++20 coroutine. Its few hundred locals live on in the coroutine's frame, and its sample loop
    yields after each block instead of running to the end.
  - The notes and pedals come from queues the caller fills while it plays.
  - The tables are compiled in (`tables.inc`), since a worklet has no files.
  - The switches are read where each acts.
- **`api.cpp`** is the block API around it:

      init(sampleRate, voices)
      noteOn(key, velocity, offset)
      noteOff(key, offset)
      pedal(value, offset)
      unaCorda(on, offset)
      setSwitch(id, value)
      process(frames)

  plus `addNote` and `addPedal`, which take a scripted sequence in seconds, for the tests.
- **`piano.wasm`** (about 960 KB) is built with clang's wasm32 target against WASI's libc, as `core/wasm/build.py` builds the core.
- **`worklet.js`** runs it in an AudioWorklet. The module's bytes come in `processorOptions`, because a worklet cannot fetch.
- **`index.html`** is the page:
  - the keys G3 to C7 on screen, louder nearer their front;
  - the computer keyboard: two rows, minus and equals for the octave, space for the sustain pedal, and a velocity slider;
  - Web MIDI where the browser allows it (note on and off, velocity, CC64 sustain, CC67 soft), and the computer keyboard when it does not;
  - the switches, reset to the base, and a line of the active switches to copy into chat.

**One change outside this folder.** `piano2/piano2.h` gains `Voice::fitCache`, off by default. The dispersion fit was about 2 ms of
every voice's start, and a pure function of five numbers, so the engine keeps its answers. It warms all 88 keys as it starts, which is
most of its 0.2 s of set-up natively. With the cache off, every earlier round runs as it did: round 25's renderer gives the same output
to the bit before and after.

## Round 27's switches

Four switches act on C5 and C#5 at the next note: their trims, their voicing or their hammer from the neighbours (on the line from
B4's to D5's), and the proposed fix, their trim moved onto the fundamental. They are one engine value, switch 16, a bit each.
`piano27/README.md` has why. `test26.py` holds each to move the sound. It also holds the thud to stand out as built and to sit level
with the proposed fix, with its null.

## When each switch acts

| At once | At the next note | Restarts the instrument (sounding notes stop) |
|---|---|---|
| thump (old / new / off) and the new thump's level, the keybed knock's level, the sympathetic ring, the room and its early reflections and tail, the duplex, every onset, the solos, the sustain pedal | the knock's timing, the loudness trims, the treble voicing, the hammer's felt and mass, brightness, una corda (it moves the hammers, so it changes the strikes that follow) | the listening point, the voice limit |

The trims, the voicing, the hammer and brightness are set as a voice starts in the renderer, so they cannot change a note already
sounding. The listening point's microphone weights, lid and room are built with the engine. A new engine is quick, about 5 ms natively,
because the dispersion fits are kept between engines.

## The tests (`test26.py`, 71 checks since round 27, each with its null)

- **Parity.** Three sequences (the mid figure, the top figure and a pedalled chord), at both points.
  - The native engine, in 128-frame blocks, matches round 25's offline renderer to the bit, at every sequence and point. Null: the ring
    switched off differs by 0.087.
  - The worklet in Chromium (an OfflineAudioContext) matches the native engine to between 2e-13 and 9e-10. It is held within one float32
    step at the clip's peak, about 5e-8. It is not exact because WASI's maths library and glibc's differ in the last place. Null: the
    ring off on the worklet's side, 0.087, fails it.
  - A bound of 1e-9 was chosen first and was met by 9.3e-10: too near to mean anything, so the bound is the format's own step.
- **Every switch moves the sound.** All 32 options, the listening point included, each against the base: from +3.9 dB (the flat trims)
  to -43 dB (the duplex). A difference under -100 dB fails. Null: a switch number the engine does not have reads -6000 dB, as moving
  nothing.
- **The solos sum to the whole.** At the audience the string, the thump and the knock alone, plus the ring and the room alone, add to
  the whole within -149 dB, with either thump. Null: leaving the ring out misses by -12.9 dB. At the player the sum is -70 dB (old
  thump) and -89 dB (new). That is reported, not held, because the player's occlusion stage follows the level.
- **The cost** in headless Chromium, the keys struck again and again under the pedal for 30 s, and the underruns counted by Chrome's own
  `AudioContext.playbackStats` (behind the `AudioContextPlaybackStats` flag).
  - Load (the time in `process()` over the audio's time) across the four runs:

    | | Load |
    |---|---|
    | Idle | 25-30% |
    | 8 voices | 27-41% |
    | 16 voices | 36-52% |
    | 32 voices | 49-73% |

  - In Node, with a fine clock: the median block takes 1.1 ms of its 2.9. Blocks with note-ons take up to 2.4 ms, since at most four
    voices start in a block.
  - Null: five blocks made 60 ms late on purpose are counted (35 to 38 underruns).

## Voices: 16 by default

The default limit is 16 because it is the most that played without an underrun in every run after the worklet's fixes, base and heaviest
switches alike. 32 underran in three runs of four (up to 568 underruns).

Not every run was clean. In the last full run, 8 voices had one isolated underrun in 30 s, at 35% load, while 16 had none in the same
run. The engine's own worst block, measured in Node, is under 2.5 ms in steady state. So that underrun is this virtual machine's
scheduling (4 shared CPUs, whose load figures moved by 10 points between runs), not the engine. That check failed in that run, and its
bound was not loosened. A faster machine should take more voices; the page offers 8, 16, 24 and 32.

Two fixes found on the way:
- The worklet made a new view of the output every block, which fed the garbage collector. It is kept now.
- A chord's note-ons all started in one block. At most four now start in a block, so a chord of 16 rolls over 8.7 ms.

## What does not work, or works differently

- **Starting is not instant.** The engine is made on the audio thread, about 0.35 s in wasm, so the first moment after Start is silent
  (Chrome counts underruns there).
- **Notes start within a block.** Notes and switches from the keyboard apply at the next 128-frame block, within 2.9 ms. Chords of more
  than four notes spread as above. Scripted sequences, in the tests, are exact to the sample.
- **Other sample rates.** The page asks for 44.1 kHz. A browser that refuses gets its own rate: the engine runs there, but the model was
  voiced at 44.1 kHz and the status line says so.
- **MIDI** depends on the browser. Chrome and Edge have it; others may refuse, and then the computer keyboard plays.
- **Velocity is the slider for the computer keys** (not by row). On the screen it is where the key is pressed.
- **The "ring" solo is all the sympathetic strings,** the top's undamped ones and, pedal down, the pedal's, since both are the one
  sympathetic path. The ring switch turns off only the undamped top strings (round 4's halo), as the brief names it.
- **The solos' side channel at the player** follows the level, as above.

No external recordings were used anywhere in this round. No check or bound in `core/`, `web/` or earlier rounds changed.
