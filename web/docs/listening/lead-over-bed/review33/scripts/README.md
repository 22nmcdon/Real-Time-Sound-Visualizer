# Scripts behind REVIEW.md

The scripts hold the scratchpad path `/tmp/claude-0/s/881650502438/scratchpad/review33` as `S`; edit it before running elsewhere. `model.txt` there holds `common25.full("r25")`.

1. Build the native CLI, from `lead-over-bed/`. Use a scratch copy, because `make_engine.py` writes into the tree.

   ```
   g++ -std=c++20 -O2 -I piano26 -I . -I piano25 -I piano15 ... -I piano2 piano26/api.cpp -o $S/api
   ```

   The include list is the same as in `build.py`.
2. Build the voice-dump CLI (`apidump`). Insert one line after `double yv0 = l.v->step();` in a copy of `engine.cpp`:

   ```
   { static FILE* vd = std::getenv("VOICEDUMP") ? std::fopen(std::getenv("VOICEDUMP"), "wb") : nullptr;
     if (vd && &l == &live[0]) { float q[3] = { (float)yv0, (float)l.v->hammerF, (float)l.g }; std::fwrite(q, 4, 3, vd); } }
   ```

   Compile `api.cpp` against that copy as `apidump`.

| Script | What it does | Run as |
|---|---|---|
| `render_keys.sh` | Every key at v40, 80 and 115 | `./render_keys.sh playerR` (or `audR`), writing `keys/` |
| `measure.py` | Peak, levels, centroid, decay and release slopes, thump share, onset per key | `python3 measure.py playerR` |
| `partials.py` | Partial levels re p1 at the ear | `python3 partials.py playerR 80 0.02 0.12 72 100` |
| `vd1.sh` | One key's voice dump (bridge force, hammer force, trim) | `./vd1.sh KEY VEL [SWITCHES] [TAG]`, writing `vd/` |
| `vbal.py` | Voice partials, contact, peak force, trim, p1 decay | `python3 vbal.py 80 21 108` |
| `decay2.py` | Early (0.05–0.4 s) against late (1.2–2.0 s) decay of the voice | `python3 decay2.py 80` |
| `voicebal.py` | The ear's partials split into path and voice | `python3 voicebal.py playerR 80 60 96` |
| `knock.sh` | The string solo (15=1) of a key, with extra switches | `./knock.sh KEY TAG ",9=1"` |

Impulse paths: use the engine's switch 22=1 with the base switches, for example:

```
./api "$M" 48000 1.0 note.txt imp/p_KEY.f32 128 "24=2,28=2,22=1"
```

The analysis is inline Python in the session: H(f0), and the 220, 245 and 258 Hz cluster over the median of 100–600 Hz.
