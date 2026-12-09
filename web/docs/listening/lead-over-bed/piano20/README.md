# The piano, round 20: the knock, by ablation (9 Dec)

**Round 19's C5 measure was wrong, and so was its conclusion.** It found C5's and C#5's first 10 ms standing out and blamed their voicing; the
owner's answers contradict it where it matters (moved up a semitone, C#5 measured loudest and knocks least; B4, A#4 and D4 measured little
and knock). The measure agreed on where to look, not on what the sound is: **a check that agrees on where is not proof of what**, the same
lesson as round 17's squeak.

    python3 web/docs/listening/lead-over-bed/piano20/study20.py    # the ablations, the measure search, the damper pair: results20.json
    python3 web/docs/listening/lead-over-bed/piano20/page20.py     # index.html

The base ("r20") is round 19's to the bit. `knock20.py` holds the owner's labels (knock, weaker, none, for the note named in each of round
19's clips) and the features tried against them.

Found:

- **No measure ranks the clips as the owner did.** Seven onset features at the named note, by Spearman's rank correlation with the labels:
  the best about 0.5, no better than round 19's first-10-ms measure (the null). The onset jumps are swamped by notes that start after silence.
  With eleven labels a wider search would find one by luck, so it stopped; the ears decide.
- **Eleven parts taken out one at a time** on three knocking clips and a control, at both points (the page). The sympathetic bank is not
  among them: unpedalled its strings are damped, so it changes nothing. Round 14's hammer table is the base to the byte in the mid figures
  (it differs only from C6 up).
- **No candidate fix**: none is offered until one part, by ear, takes the knock out of the three and leaves the control.
