# The owner's answers on round 32 (10 Dec)

Relayed by the orchestrating session. In the owner's own words:

> "The fix reduced the knock, its still there, but it also muted the sound so now it sounds more muffled then the surrounding notes, in
> the string only the knock is lowered by a large amount and it sounds much much closer to the surrounding ones. The A2 "fix" actually
> made it much worse and quieter then before when it was already too quiet. Honestly, the F#6 wasn't every really that noticable to me,
> maybe the fix is better, its hard to tell by ear. I don't think it was B6, I think I meant B5, because I don't hear a difference in B6
> in all honestly here, and there is a little difference for B5 but its not that bad."

## What each answer means

- **The C5 fix: part way, and at a cost.**
  - In the string solo the knock drops a lot and C5 sounds much closer to its neighbours.
  - In the whole sound the knock is still there, and C5 now sounds muffled beside its neighbours.
  - **Not accepted** into the base as it stands.
  - **Reading** (the orchestrator's, not measured): holding the first 15 ms at the smooth trim line (32=3) takes the attack's brightness
    with the knock, and round 28's fill may add to it. Before guessing, measure C5's and C#5's brightness over the first 50 ms against
    B4's and D5's.
- **The A2 fix: worse.** The owner hears A2 quieter than before, and it was already too quiet.
  - **Not accepted.**
  - **The ear and the measure disagree.** The round's numbers had A2's loudness re-solved to its neighbours (+11.7 dB) and its onset
    over its tail brought from -8.8 to +3.1 dB.
  - **Reading** (the orchestrator's, not measured): at the player a low note's loudness is carried mostly by its 2nd partial, and the fix
    cut the board's peak at exactly A2's 2nd (219.9 Hz). What the loudness measure weights, and over what window, needs checking: K
    weighting over 0.8 s, or over a short note for the trill.
- **F#6: barely audible to the owner,** and the fix (switch 29) is perhaps better, hard to tell by ear. Low priority. Neither treble
  setting is accepted or rejected.
- **B6 was the wrong key; the owner meant B5.**
  - B6 sounds no different with the moving room (switch 30), and B5 sounds a little different, "not that bad".
  - **Consequences:**
    - Round 30's diagnosis of B6, its fundamental in a notch of the room's tail, was made on a key the ear never flagged.
    - The sweep's thresholds were lowered until four keys flagged, B6 among them, so they were partly fitted to it.
    - B5, which the handover calls the sweep's one known false alarm, is the real one, if mild.
  - **The moving room** is not accepted: on the key it was for, the owner heard nothing.
## The blind

Relayed separately, in the owner's own words:

> "For the first blind test, they all sound identical, I can hear the edge in all of them very easily. For the second blind test, I
> notice the knock in all three for C5, and it makes it very telling which note is C5, but it is the worst in A. In the 3rd one, I still
> hear the edge, but I also notice that the 1st and third note have more of a knock than the second note, so the second note stands out
> there, don't know what the notes are though. This also shows in the player one I just wasn't listening for that so I didn't notice it
> as much."

**Decoded** with `blind32.json`'s key, and the notes from `piano31/blind31.py`'s `edge()`, whose phrase begins 84, 86, 87. The
orchestrator's decode was checked against both and agrees.

- **The edge at the player** (A and C the old base, B the 1.5 s taper): all three sound identical, and the edge is easy to hear in each.
  - On short notes the taper does nothing audible, and the edge is not fixed.
  - The owner had chosen 1.5 s on the playable page, holding notes. The taper stays in the base. Nothing in this answer asks for it out,
    and it is the owner's choice.
- **Around C5 at the player** (A the base; B and C the C5 fix): the knock is in all three and gives C5 away, worst in A, the base.
  - The fix helps but does not remove it.
  - This agrees with the switch answer above: lower, still there.
- **The edge at the audience** (A and C the taper, B the old base): the edge is still heard, but the answer is about the notes.
  - The phrase begins C6, D6, D#6. The owner hears more knock on C6 and D#6 than on D6, so D6 stands out.
  - The same shows at the player, once listened for.
  - This is new. It is a knock among the keys switch 24 (round 29's hammer from C6) touches, so that switch is the first place to look.
- **Around C5 at the audience:** not mentioned. Treated as no difference heard, unless the owner says otherwise.

## The reviewer's "listen for" list

The owner's answers to the independent review's list of things to listen for. The review itself is still to come to this session.

1. **The bass hardly decays, with no two-stage drop** (C2, C3 and G3, held four seconds each).
   - The owner: "yeah I definitely hear that now, I didnt really notice that before."
   - **Confirmed by ear.**
2. **A low hum after short low notes.**
   - The owner: "I don't have the ability to play a C1, or anything below a C2 as far as I can tell so I can't test that low, but I also
     can't hear it on C2, maybe its too quiet and low to be heard through the headphones I am using?"
   - **Not heard on C2.** Below it, untested.
3. **The lowest octave's hammer, A0 to B1.**
   - The owner: "I can't play that low."
   - **Untested.**
4. **The pedal's ring changing with the listening point.**
   - The owner: "it doesn't let the sound continue if I switch from player to audience, it cuts off so I cant test that."
   - **Untested.**

### Two fixes to the page for round 33 (the interface, not the sound)

- **The whole keyboard, A0 to C8, must be playable.**
  - **Why it can't be now:** the on-screen keys run G3 to C7 (`piano26/index.html`, `LO = 55`, `HI = 96`). The computer keys' octave
    stops at C2 (`base` held to 36 to 84), so nothing under C2 can be reached.
  - MIDI is blocked inside the artifact viewer, so the on-screen and computer keys have to reach every key.
- **Changing the listening point, or any switch, must not cut the sound,** so the owner can compare live.
  - **Why it does now:** the microphone is part of the model string (`mic=playerR` or `audR`). A new point therefore posts a new engine
    (`type:"engine"`), which drops every sounding note and blocks the audio thread while it is set up (`worklet.js`). The voice count
    does the same.
  - **The other switches** are set on the running engine (`setSwitch`), from the next block or the next note-on, and do not cut it. The
    page's line for the point says so ("sounding notes stop").
  - **Ways round it, to be weighed in round 33:**
    - both listeners inside one engine, swapped or crossfaded;
    - two engines crossfaded, which doubles the cost on the same thread, and the cost checks already fail at 8 and 16 voices here and
      the piano is meant for a Pi 5;
    - for a switch that acts from the next note, saying so where it is offered.

## Carried into round 33

The orchestrator adds that the cost checks fail on a quiet machine (`../HANDOVER.md` called the machine slowed), and that the piano is
to run on a Raspberry Pi 5 later, so its cost is part of round 33.

Round 33 is not started. Its brief waits for an independent review of the model.
