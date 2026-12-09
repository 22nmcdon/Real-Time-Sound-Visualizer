# The piano, round 16: the pedal heard, the dampers quiet, a brightness control (9 Dec)

The listening page and numbers behind "Round 16 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page; `research.md` is
the round's research brief, its tags checked against Lehtonen's thesis and papers (aaltodoc) where the round fitted to them.

    python3 web/docs/listening/lead-over-bed/piano16/voice16.py MODEL NAME   # a loudness voicing: tables/vt_NAME.txt
    python3 web/docs/listening/lead-over-bed/piano16/tone16.py MODEL         # each key's treble voiced on round 16's model: tables/tone_t16.txt, tone16.json
    python3 web/docs/listening/lead-over-bed/piano16/chain16.py              # rung 4's voicing, the brightness anchored on it, rung 5's voicing: anchor16.json, chain16.json
    python3 web/docs/listening/lead-over-bed/piano16/knock16.py MODEL...     # the knock as the ear hears it, both measures
    python3 web/docs/listening/lead-over-bed/piano16/study16.py              # clips and measures: results16.json (about an hour and a half)
    python3 web/docs/listening/lead-over-bed/piano16/page16.py               # index.html

`piano16_render.cpp` is round 15's renderer with round 16's options: `damp t key` (one key's damper dropped while the pedal is down:
Lehtonen 2007's string group damped), `dxg=` (the duplex lengths' level, dB), `bankpair`, `bankc=` and `banksp=` (the bank's strings
as mistuned pairs, the widest mistuning, a coupling scatter: piano16.h's `Bank16`), the `keybottom` verb (the knock's own key-bottom
time), and the diagnostic tokens `noknock16`, `nolow16` and `trimnb16`. "r16" plays round 15's best to the bit; without the new tokens
every model does. `measures16.py` holds the pedal's measures (Lehtonen's residual by Bark band, his damped-group ratio, the release gap,
the bed's roughness) and the knock's (ISO 226, the Bark scale's masking, two ways), each with its nulls run on import. No recording,
excerpt or curve from one is in this folder or the model.

Found on the way:

- **The pedal had nothing to add because the model already had a pedal-up bed.** Round 7's duplex and aliquot lengths (160 resonators at
  unity peak gain, undamped, driven by the whole board) filled 300 Hz to 1.7 kHz between the partials as loudly as the pedal's own
  strings did: Lehtonen's residual rose 0 to 7 dB where he measured 5 to 30. Taken out, the bands fell 25 to 35 dB.
- **The duplex was not loudness-neutral**: 30 dB down, some keys' loudness moved 1.6 dB, so rung 2 needed its own voicing.
- **Under 300 Hz the pedal-up residual is two of the board's own modes** (66 and 79 Hz) ringing, which the pedal does not touch: the rise
  there stays under 5 dB. Lehtonen's text does not say the rise is largest at low frequencies (the brief's [M] did); it says it falls
  from 1.5 kHz to nought by 2.5 kHz.
- **A Hann window read a test tone's leakage as a bed** (its first sidelobe at -31 dB): the residual's spectrum is a four-term
  Blackman-Harris's, and the measure leaves out what lies under 20 Hz, where the renderer's denormal guards leave an offset.
- **Single bank strings made the pedal-down bed smoother than the pedal-up one**; pairs mistuned up to 3 cents bring it within about a
  decibel. A coupling scatter string to string (Zambon et al.) did nothing for it.
- **The knock measure did not name C5**, as designed nor as a second, cleaner measure; B's first run left the partials in its band 3
  (against its own definition) and read C5's fundamental as knock - fixed, run once more.
- **ISO 226's numbers in the brief were low**: by the standard's formula 24.4 dB at 100 Hz and 5.0 at 400 Hz at 40 phon, 12.5 at 80.
- **Text replacement cannot take a base token out of an "r16" model**: the bank and the voice limit live in the base, so `.replace("voices=64",
  ...)` changed nothing (the pedalled passage's 16 and 32 voices ran at 64) and the damped-group null kept its bank. Base tokens come out by
  `+-token`, and a value by naming it again (`+voices=16`).
- **A null of "nothing damped" passes at C6**, whose own note falls nearly 45 dB in 3 s: the damped-group check's null is the bank taken out.
- **The legato check as written cannot show the blur**: the bar's last 0.35 s is the note being played. It fails and is reported; a
  measure in the residual of the sounding note would be the fix.
