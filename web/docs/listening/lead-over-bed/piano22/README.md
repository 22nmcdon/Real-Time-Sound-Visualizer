# The piano, round 22: the thump, and four ways to quiet C5 (9 Dec)

    python3 web/docs/listening/lead-over-bed/piano22/tone22.py "r22+-tone=t16"   # (c): the treble voicing without its -15 dB floor: tables/tone_t22.txt
    python3 web/docs/listening/lead-over-bed/piano22/voice22.py MODEL NAME       # the loudness voicings a22, c22, d22
    python3 web/docs/listening/lead-over-bed/piano22/study22.py                  # results22.json and audio/
    python3 web/docs/listening/lead-over-bed/piano22/page22.py                   # index.html

The base ("r22") is round 21's to the bit. New switches: `kkflat22` (every key's keybed knock C5's own: the null), `thumpsm22` (the thump's
level a cubic through every key's trim, not its neighbours' median) and `thumpdb22=dB`.

Found:

- **The per-key trims do not scale the keybed knock or the thump.** The knock takes one level for the keyboard (`kk=`) and its own per-key
  mass, shank, tick and keybed weights; the thump takes the median of the seven trims around the key (about -1 dB at C5, whose own is +7).
  C5's own trim lifts the rest of the voice, its attack included.
- **The keybed knock is negligible**: about 20 dB under the thump. The thump stands only a few dB under the note in C5's first 100 ms.
- **The isolated knock and thump do not single C5 out**: it stands 2 to 3 dB over its neighbours, F#5, C4 and C6 more; the null (every key's
  knock C5's own) changes nothing, so the thump's shape by key is the board's drive. The measure agrees on the part, not the key.
- **With everything stripped, C5's attack is level with its neighbours but its body 9.5 dB under them at the player.**
- **(c) did not do what it was meant to**: without its floor the treble fit cut C5 to the new limit (-40 dB) rather than freeing it of its trim,
  and its loudness fit left 4.7 dB at 40 (the base's 1.6). Offered as asked.
- A level-dependent stage in the board's path (the player's occlusion gain) makes the thump's isolated level fall less than 6 dB at C5 under -6 dB.
