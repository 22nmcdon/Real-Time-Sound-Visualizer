# The piano, round 15: brightness halfway, the knock even, the pedal (8 Dec)

The listening page and numbers behind "Round 15 of the piano" in `web/docs/lead-over-bed.md`. `index.html` is the page; the
pedal's research is round 6's `research.md`.

    python3 web/docs/listening/lead-over-bed/piano15/extend15.py    # the lighter hammer carried C6 to C8, contacts held: tables/hr_lt15.txt
    python3 web/docs/listening/lead-over-bed/piano15/tone15.py      # each key's treble voiced to a cubic target: tables/tone_t15.txt
    python3 web/docs/listening/lead-over-bed/piano15/anchor15.py    # the brightness anchors (halfway, round 13's, round 14's): anchor15.json
    python3 web/docs/listening/lead-over-bed/piano15/study15.py     # voicings, clips, measures: results15.json (about two hours)
    python3 web/docs/listening/lead-over-bed/piano15/page15.py      # index.html (its words in words15.py)

`piano15_render.cpp` is round 14's renderer with round 15's options: pedal events (`pedal|soft|sost t value`), `ped15` (the
continuous dampers, una corda, sostenuto), `bank15=`, `bankl=`, `bankfc=` (the shared sympathetic bank), `voices=` (the limit
and stealing), `bucz=` and `land=` (the damper's buzz and landing), `lowmean` (the thump's Linkwitz-Riley split), `rmdec=2` (the
room's tail at half rate), `bright=` and `warm=` (the anchor's shelves), `audg=` (the audience's high band), `atilt=` and `ptilt=`
(3 kHz tilts on each point's high band and the halo). `piano15.h` holds `SmoothDrive15`, `Room15`, `Damper` and `Bank15`.
`r15+vt=b15` plays round 14's best to the bit. `voice15.py` is the loudness fit in damped passes (each taking 0.7 of the error,
capped at 6 dB, four passes). No recording, excerpt or curve from one is in this folder or the model: BiVib (CC BY-NC-SA) is only
the numbers in `bivib14.json`, copied from round 14.

Found on the way:

- **The knock was even; C5's loudness trim was not.** Its +7.8 dB lifted the attack thump with the note. Three splits failed
  first: two one-poles at 0.8 f0 leaked the fundamental (evenness steps of 5 to 10 dB), a four-pole at 0.6 f0 left half the
  thump in the rest, and a low pass subtracted from the sound left the thump in the rest by its phase. A Linkwitz-Riley pair works.
- **The knock measured solo still had the room in it**, which is fed the voice's own mono: measured without the room.
- **The undamped strings carry nearly all of the phrase's treble** (65 of round 13's 66 dB over 2 kHz at the player), so a tilt on
  the voices alone barely moved 4 kHz: the halo goes through each point's tilt.
- **A first-order shelf moves the share over 2 kHz by about 0.4 dB a dB**; the anchor is an RBJ shelf. After the split the
  centroid moved on its own, so the anchor is two shelves found together.
- **A token named `audhb=` contains `hb=`**, which the strip of tags took for the high band and removed (NaN): renamed `audg=`.
- **A one-shot loudness fit no longer converges under the split** (A3 ended 10 dB under its neighbours), since a key's thump now
  follows its neighbours' trims: damped passes converge to 0.6 dB.
- **Re-voicing took the pedal's middle gain with it** (A4 +0.3 s): the bank at +2 dB and a 550 Hz corner put it back in
  Lehtonen's range without moving the ends.
- **The anchor drifts with the voicing it was found on**: found on a trial voicing, the best's own fit left it 0.6 dB bright and
  the player's centroid 5 per cent over. A port would anchor last, on the final voicing.
- **The sostenuto check's first window caught a staccato note still sounding**; the fixture now plays the staccato after.
