"""The loop study's words: what each section says, some of it read off results.json."""

def P(*ps): return "".join("<p>%s</p>" % p for p in ps)
def UL(*items): return "<ul>%s</ul>" % "".join("<li>%s</li>" % i for i in items)

def words(R):
    M = R["memory"]
    def avg(key, cand, field):
        vals = [M[s][cand][field] for s in key]
        return sum(vals) / len(vals)
    BR = ["fifths", "harmonic", "tidal", "crossed", "slowpad", "basspad"]
    T = {(r["sound"], r["mode"], r["fx"]): r for r in R["touch"]}
    CO = R["cost"]
    LAD = R["ladder"]
    def ladder_worst(name):
        rows = LAD[name]["rows"]
        return max(r["diff"] for r in rows), min(r["colour"] for r in rows)
    w = {}

    w["intro"] = P(
        "The instrument is a loop: the sound is drawn, the screen remembers, and Scan and the Picture "
        "play the picture back into the sound. This round asks four questions about that last step, each "
        "heard in the whole instrument - the voices, the screen, Scan, the picture stage - through a "
        "patched copy of the core, never a model of it. Four are tried well rather than everything thinly: "
        "<b>what Memory pushes</b> (a decision the owner has to make, and it moves every Breathing sound), "
        "<b>Kinetics</b> on the screen's own fade (the research's phosphor law, in the one place it changes "
        "the whole loop), <b>Scan String</b> (the research's scanned-synthesis idea, which fits Scan exactly), "
        "and <b>Beam</b> and <b>Gravity</b> from the Touch family, tried in every mode as the owner asked. "
        "The rest, with what round 2 would need for each, is at the end.",
        "Every clip is matched in loudness (-20 dB RMS over its phrase), so nothing wins by being louder. "
        "Headphones help with the Memory clips: one candidate moves the sound across the stereo field.")

    w["blind_intro"] = P(
        "Six sets, each one sound and phrase under three to five candidates, in a shuffled order. Listen "
        "before reading on, and note which letters you would keep. The answers are under the last set.")
    w["reveal_note"] = P(
        "In sets 1 to 3, <i>nothing</i> and <i>the type's own amount</i> are the same to the bit: every preset "
        "in the bank has the Plane at Spin with a Mix of nought, so the type's amount has nothing to act on. "
        "If those two letters sounded different to you, that is the size of the difference a blind round "
        "invents on its own; it is a fair null for the other letters in the same set.")

    w["mem_intro"] = P(
        "Memory is the picture stage's third read: how long the picture has been repeating itself, rising "
        "over several seconds of a held chord or a repeated phrase and falling when something new is "
        "played. Since P3 it pushes three things on every sound with a Picture amount: the oscillator's "
        "phase, the phaser's mix, and the old Plane <i>Twist</i> (weight 0.3 of the Picture amount, held to "
        "a reach of 0.3). When the Plane was rebuilt on 1 December the Twist knob became Custom's alone, "
        "but its slot was kept in every type so that no sound changed (<code>matrix.h</code>, "
        "<code>kStageBundles</code>). So today every Breathing preset runs the twist stage - a bend, "
        "oversampled - for this push alone. This question is only about that one push; the phase and "
        "phaser pushes are the same under every candidate.",
        "The candidates: <b>keep</b> it (today); push <b>nothing</b>; push <b>the type's own amount</b> (Spin's rate, "
        "Orbit's Ring, Crush's bits, each only where the type is on); or push <b>Space's Swing</b>. A push on "
        "the Swing's own knob, which is a rate, would snap the angle back when Memory fell to nought and "
        "turn the full 45 degrees at the smallest push, so the prototype pushes the swing's depth instead, "
        "at a fixed 0.2 Hz: up to 45 degrees at full Memory and full Picture. Memory needs time: "
        "the clips hold a chord for eleven seconds, and Memory's peak is in the table.")

    w["mem_numbers"] = P(
        "<i>Stage delay</i> is how late the oversampled stages put the sound, in samples at 48 kHz, which the "
        "plugin reports to its host. <i>Difference, latency out</i> is the candidate against today's after "
        "sliding it by the lag that makes them closest (always the twist stage's 31 samples): what is left "
        "is what the twist was doing, and how far the loop then went its own way. <i>Power moved</i> is how much "
        "of the sound's power changed third-octave band between the two, in dB of the whole (each render "
        "against its own total, so a level change alone moves nothing; -20 dB is a hundredth of it): "
        "phase-blind, so a loop that differs in detail but not in colour reads low. Its floor, "
        "from the ladders' <i>the loop alone</i> rows, is about %s dB." % _floor(R))

    w["memtype_intro"] = P(
        "On the bank the type's amount is <i>nothing</i>, to the bit (the table under <i>How this was made</i>). "
        "So it was tried with each type on, on Turning fifths: Spin at a Mix of 50 (Memory adding up to "
        "a quarter to its rate), Orbit at Ring 60 (adding up to 40 to the Ring) and Crush at 6 bits "
        "(taking up to three bits away). Each is against today's push on the same sound.")
    w["memsettled_intro"] = P(
        "Settled presets have the Picture at nought, so no candidate changes them at all (to the bit, "
        "below). Turned up to the slider's start of 60, this is what a player would hear from each.")

    w["kin_intro"] = P(
        "Today each cell of the screen's memory is multiplied by the same factor every frame, so it "
        "halves in the same time whatever its brightness. A real phosphor does not: bright light fades "
        "fast and dim light lingers, because its light comes from recombination, which slows as there is "
        "less left to recombine (second-order kinetics). <b>Kinetics</b> blends the two laws: at 100 a cell "
        "halves from full in the same time as today, but a tenth of full takes ten times as long. The "
        "screen keeps a longer, fainter history; Scan reads it, and the picture stage's Glow sees more "
        "lit. It acts only where Scan or the Picture amount is on, so every Settled preset with Scan "
        "would move too.")
    w["kin_ladder_intro"] = P(
        "Six steps of the knob, on the base sine with Scan at 60 and the Picture at 50 (the base sine alone "
        "has neither, and Kinetics cannot change it). The table is every twentieth against the one "
        "before, on three sounds, and a null: the same knob stopped at 50, whose steps past it must read "
        "nothing. <i>The loop alone</i> is the same two measures when the knob moves by a ten-thousandth, "
        "which is all the loop's own divergence: a step is real when it stands clear of that row.")

    w["str_intro"] = P(
        "Scan reads 256 points round a circle on the screen 60 times a second and plays them as the "
        "voice's wave. <b>Scan String</b> (Verplank, Mathews and Shaw's scanned synthesis) puts a ring of 256 "
        "masses between the reading and the wave: each is pulled towards its point and joined to its "
        "neighbours, and the wave is the ring. The ring moves at a few hertz, so the timbre lags, "
        "overshoots and sloshes after the picture changes while the pitch stays where it is; a note's "
        "Strike, which lights an arc where Scan reads, becomes a hammer on it. The knob loosens the ring, "
        "from a pull of 10 Hz that follows a frame behind to 1 Hz that sloshes for a couple of seconds.")

    w["touch_intro"] = P(
        "Two of the research's physical ideas, built to answer the owner's question for them - which "
        "modes they work in - by testing rather than by rule. Each acts on the drawn and heard pair as a "
        "point in the plane, where the Plane bends: on the pair in Mono and Dyad, on the chord's sum in Poly "
        "at <i>Chord</i>, or on each voice before the sum at <i>Each note</i>.",
        "<b>Beam</b> is the beam's speed limit: the drawn point cannot travel faster than a speed, so a "
        "circle drawn too fast is drawn smaller and stays round, and a line is slewed into a triangle. "
        "It acts on what is loud and high: speed is level times pitch. The knob lowers the limit from "
        "where a lone A at a middling velocity just touches it.",
        "<b>Gravity</b> is a well at the centre of the screen pulling a beam that has mass, tethered to the "
        "sound by a spring; what is heard is the sound plus what the well does to that beam. Near the "
        "centre the well is stiff, far out it is weak, so it acts on what is <i>soft</i>: quiet notes and "
        "the moments a figure passes the centre are pulled and ring, loud ones swing past. "
        "Both run four times a sample, a crude oversampler; a real one would cost more.")
    w["touch_key"] = P(
        "<i>On the soft chord</i> and <i>on the hard chord</i>: the effect's power against the chord's own (an A "
        "minor at velocity 40, then at 120), dB; nought would mean it replaced the sound. <i>Between the "
        "notes</i>: how much the share of each chord's power lying on no harmonic of its notes rises, dB, "
        "soft chord then hard - the grit a bend of a sum puts between notes. <i>By the numbers</i> is a rule, "
        "not an ear: it reacts when soft and hard differ by 6 dB or more, and has grit when either chord's "
        "between-notes share rises by more than 8 dB to above -40 dB of the chord. Mono plays the highest key and Dyad the two "
        "highest, read off the renders. Each note's dry is the same as Chord's.")
    w["touch_ladder_intro"] = P(
        "On a lone A at velocity 90, the knob at 0, 20, 40, 60, 80 and 100, and in the table every twentieth "
        "on the lone A, an A minor chord and the felt piano's chord. The Beam's null is the knob stopped "
        "at 50.")

    w["round2"] = UL(
        "<b>Glow Gravity and the Phosphor Loop</b> (the research's most original idea): the beam pulled into its "
        "own trails. Round 1's Gravity is the same arithmetic with the well fixed at the centre; round 2 "
        "would read the well from the blurred screen (its gradient, 64 by 64, bilinear, a few reads a "
        "sample), which needs the screen's grid on the audio thread at audio rate rather than 60 times a "
        "second, a cap on the loop's gain and a way to clear it.",
        "<b>A small spin inside the Scan loop</b> (Schroeder's public-address trick): a few hertz of "
        "frequency shift between what is drawn and what Scan reads, so the Picture can be pushed harder "
        "before it runs away. Needs the hold's runaway measure (the stage's <code>hold</code>) as its "
        "measure of success, and Spin's engine on the drawn pair only.",
        "<b>Afterglow as a module, and a two-phosphor tail</b>: the Delay's Phosphor fade (1 Dec) is "
        "already half of it. Round 2 would tie its feedback to the screen's Persistence and add the "
        "second, slower phosphor. If Kinetics is chosen, the two should share one law.",
        "<b>Scan at a pitch of its own</b> (a chord's figure read as one tone) and <b>the Scan-feedback "
        "resonator</b>: need a choice of whose pitch, and a way to say it on the face.",
        "<b>Slewing the read head</b> (the Beam's limit on Scan's reading rather than on the sound): "
        "cheap, a variant of Scan String; worth trying beside it if Scan String is kept.",
        "<b>Tension and Inertia</b>: the research puts both on a resonator, not as a type: Orbit's modes "
        "stiffening as they swing (gong-like pitch falls) and sagging under load. Needs Orbit's own "
        "settings to take them, and round 1's Each-note answers to say where.",
        "<b>Touch</b> (pointing at the figure to replay when the beam passed there): a performance feature, not "
        "a render. It needs the beam's recent path kept (a second or so), a search answering in about "
        "10 ms, and a gesture to test with; the page and the plugin both, since their latencies differ. "
        "Round 2 can render scripted gestures to hear the grains, but whether it feels playable is the "
        "owner's hand, not a page.",
        "<b>Gravity tuned by the note</b>: round 1's tether is one pitch for every voice. On each note it "
        "could follow the voice's pitch, so a soft note rings at a harmonic of itself; measured only "
        "after the owner has heard round 1's.")

    w["method"] = P(
        "<code>build.py</code> copies <code>core/include</code> and patches five headers to call "
        "<code>proto.h</code>; <code>study.py</code> renders every clip through it with "
        "<code>render_cpp</code> (the instrument offline, from a setup code and MIDI) and today's through the "
        "core as it is; <code>page.py</code> writes this page. The patched copy, with no prototype on, is "
        "the core to the bit on every sound below, and the shipped core is untouched: the core's pieces "
        "nearest what was patched (%s) pass on this branch." % R.get("pieces", "run separately"),
        "Measures and their limits: the colour distance is blind to phase and to stereo; a swing that "
        "only moves the sound across the field reads as no colour change unless the loop turns it into "
        "one. The Touch table's verdicts are a rule over numbers; the ear decides.")
    w.update(_judgements(R, M, BR, T, CO, LAD))
    return w

def _floor(R):
    f = [R["ladder"][k]["floor"]["colour"] for k in ("kin sine", "kin fifths", "kin tidal", "str sine", "str fifths")]
    return "%.0f to %.0f on the Breathing sounds (and %.0f on the calm felt piano)" % (
        max(f), min(f), R["ladder"]["kin felt"]["floor"]["colour"])

def _judgements(R, M, BR, T, CO, LAD):
    w = {}
    rng = lambda vals: "%s to %s" % (_f(min(vals)), _f(max(vals)))
    aligned = [M[s]["nothing"]["aligned"] for s in BR]
    moved = [M[s]["nothing"]["colour_late"] for s in BR]
    calm = [s for s in BR if M[s]["nothing"]["aligned"] < -12]
    wild = [s for s in BR if s not in calm]
    names = lambda ss: ", ".join(R["sounds"][s][0] for s in ss)
    hk, hc = M["harmonic"]["nothing"]["bands_keep"], M["harmonic"]["nothing"]["bands_cand"]
    low = max(range(3), key=lambda i: hk[i] - hc[i])
    edges = [100 * 2 ** (i / 3) for i in range(21)]
    sw = [M[s]["swing"]["place"] for s in BR]
    kp = [M[s]["keep"]["place"] for s in BR]
    spin = M["fifths-spin"]["type"]
    w["mem_judge"] = P(
        "<b>What today's push does.</b> Taken away, every Breathing preset moves: by %s dB of difference once "
        "the latency is taken out, and %s dB of its power moves between bands in the held chord's second "
        "half, when Memory is up. Most of that is the bend's grit leaving: on Harmonic tone, for example, the "
        "%d to %d Hz band falls from %s to %s dB of the whole, a difference tone under the chord that the "
        "twist was making. %s go further (%s dB) because their loops then wander their own way: "
        "Crossed hands reads each hand's picture into the other's Scan, and Bass under the pad is two "
        "hands. Settled presets do not move at all (Picture nought, to the bit); turned up to 60 they move "
        "by about %s dB."
        % (rng(aligned), rng(moved), round(edges[low]), round(edges[low + 1]), _f(hk[low]), _f(hc[low]),
           names(wild) if wild else "None", rng([M[s]["nothing"]["aligned"] for s in wild]) if wild else "-",
           _f(M["felt60"]["nothing"]["aligned"])),
        "<b>What it costs.</b> The twist stage is oversampled, so today every sound with a Picture amount "
        "is 31 samples (0.65 ms at 48 kHz) later than it need be, and the plugin tells its host so. "
        "Without the push the stage delay falls from 62 to 31 samples on every Breathing preset "
        "(Crush keeps its own bend, so a Crush sound stays at 62).",
        "<b>The type's own amount</b> is nothing on the bank, to the bit, because every preset's Plane is "
        "Spin at a Mix of nought. With a type on it is three different things: on Spin it moves the shift "
        "itself, so a held chord's partials slide apart as Memory rises (the largest change on the page, "
        "%s dB of power moved); on Orbit a little more ring as the chord is held (%s dB); on Crush a bit or "
        "so coarser (%s dB). One push meaning three unrelated things is the field-with-two-answers "
        "problem again, and on the bank it would do nothing until a player chose a type."
        % (_f(spin["colour_late"]), _f(M["fifths-orbit"]["type"]["colour_late"]), _f(M["fifths-crush"]["type"]["colour_late"])),
        "<b>Space's Swing</b> sounds like nothing in colour (it is a rotation, which keeps every band's "
        "power) but moves the sound's place: over the held chord's second half the left-right angle "
        "ranges over %s degrees with the swing against %s today (45 is the middle). It is the only "
        "candidate that adds a movement; whether a held chord drifting slowly across the field is what "
        "<i>Breathing</i> should mean is for the ear."
        % (_span(sw), _span(kp)))

    kf = LAD["kin felt"]
    kin_breath = [LAD[k]["whole"]["colour"] for k in ("kin sine", "kin fifths", "kin tidal")]
    kin_floor = [LAD[k]["floor"]["colour"] for k in ("kin sine", "kin fifths", "kin tidal")]
    felt_steps = [r["colour"] for r in kf["rows"]]
    w["kin_judge"] = P(
        "<b>On the Breathing sounds Kinetics is lost in the loop.</b> The whole travel, nought to 100, moves "
        "%s dB of the power between bands; a ten-thousandth of a step at 50 moves %s dB. These loops are "
        "chaotic - any disturbance at all sends them on their own way - so Kinetics changes them no more "
        "than a nudge does. Each twentieth of the ladder lies at that floor: the ladder cannot show steps "
        "here, and that is true of any control acting through the loop on these sounds, not of Kinetics alone."
        % (rng(kin_breath), rng(kin_floor)),
        "<b>Where the loop is calm it is real but quiet.</b> On the felt piano (Scan 22, Picture nought) the "
        "whole travel moves %s dB and each twentieth %s dB, against a floor of %s: every step changes the "
        "sound, a little. And it would move every preset with Scan, Settled ones included, unless it "
        "started at nought."
        % (_f(kf["whole"]["colour"]), rng(felt_steps), _f(kf["floor"]["colour"])),
        "So Kinetics is not worth a knob on the screen's fade. The law is right (it is the Delay's Phosphor "
        "fade already), and it is worth more where it is heard directly - the Afterglow module of round 2 - "
        "than where the loop hides it.")

    sf = LAD["str felt"]
    st_breath = [LAD[k]["whole"]["colour"] for k in ("str sine", "str fifths")]
    st_floor = [LAD[k]["floor"]["colour"] for k in ("str sine", "str fifths")]
    w["str_judge"] = P(
        "<b>Scan String passes its ladder where it can be measured.</b> On the felt piano each twentieth "
        "moves %s dB of the power, the whole travel %s dB, against a floor of %s dB: every step changes the "
        "sound, and the null (Harmonic tone, which has no Scan) is unchanged to the bit. On the Breathing "
        "sine with Scan the whole travel (%s dB) stands only a little clear of the loop's own wandering (%s dB)."
        % (rng([r["colour"] for r in sf["rows"]]), _f(sf["whole"]["colour"]), _f(sf["floor"]["colour"]), rng(st_breath), rng(st_floor)),
        "<b>What it is for.</b> It changes nothing while the picture is still; it is heard when the picture "
        "changes - a new chord, the pedal let up, a Strike - as the wave catching up late and overshooting. "
        "On these presets that is subtle: their Scan depths are 22 to 60, and their pictures change "
        "slowly. It costs nothing worth counting (%s against today on Tidal glass), adds no latency and "
        "would be a knob starting at nought, so no preset moves. Worth a second round on a sound made for it: "
        "Scan near full, a Strike as the hammer, a phrase that changes the picture."
        % _pct(CO["tidal"]["str"], CO["tidal"]["stock"]))

    def mode_word(fx, m):
        a, b = T[("sine", m, fx)], T[("felt", m, fx)]
        return a, b
    beam_each, grav_each = T[("felt", "each", "beam")], T[("felt", "each", "gravity")]
    bl = LAD["beam sine"]["rows"]
    w["touch_judge"] = P(
        "<b>Both work on one note at a time and grit a chord.</b> In Mono and on each note (Poly at Each "
        "note) neither puts anything between the notes, and each reacts to how hard you play, in opposite "
        "directions: the Beam touches only what is loud and high (the soft chord is untouched in Mono and "
        "barely touched on each note; the hard one is pulled in), and Gravity acts most on what is soft "
        "(on each of the sine's notes the soft chord by %s dB, the hard one by %s; on the felt piano's, whose "
        "notes are richer, the gap is only %s dB, which the rule below calls the same at any strength). In Dyad and at Chord the "
        "same arithmetic acts on several notes in one pair, and both put a grit between the notes - "
        "the Beam on hard playing (the sine's hard chord at Chord: %s dB more of its power off the notes' "
        "harmonics), Gravity on soft (%s dB on the sine's soft chord). That is what the research expected, "
        "now measured: Dyad is a chord in one pair, so it behaves like Chord."
        % (_f(T[("sine", "each", "gravity")]["soft"]), _f(T[("sine", "each", "gravity")]["hard"]),
           _f(grav_each["soft"] - grav_each["hard"]), _f(T[("sine", "chord", "beam")]["between_hard"]),
           _f(T[("sine", "chord", "gravity")]["between_soft"])),
        "<b>The ladders.</b> Gravity changes the sound at every step on the sine, the chord and the felt piano, "
        "smoothly from the first twentieth. The Beam does not, on a lone sine: its first step moves %s dB "
        "(nothing) and its second %s dB, because a speed limit does nothing until the sound is faster than "
        "it, while the top of its travel replaces the sound (%s dB). A Beam worth keeping would have a "
        "shorter travel that starts where a sine is touched - or a limit that follows the note, which "
        "would make it level alone rather than level and pitch."
        % (_f(bl[0]["colour"]), _f(bl[1]["colour"]), _f(LAD["beam sine"]["whole"]["diff"])),
        "<b>By ear, still.</b> The Beam's hard notes come out duller and squarer (a sine slewed is a "
        "triangle); Gravity's soft notes gain a buzz of upper partials that fades as they grow louder (a "
        "lone A at velocity 40 has %s dB of its power above the fundamental with Gravity, against %s dry). "
        "Whether either is a sound the instrument wants is the blind round's question, not the table's."
        % (_f(T[("sine", "each", "gravity")]["lone"][0]), _f(T[("sine", "each", "gravity")]["lone"][1])))

    w["moves"] = P(
        "<b>Old setups.</b> Every candidate is bit-exact when off. Memory's candidates are not a knob: "
        "choosing any but today's moves every sound with a Picture amount - all six Breathing presets, by "
        "the amounts in section 1 - and would rewrite the core's recordings with a reason "
        "(<code>--write-golden --because</code>); Settled presets, at Picture nought, do not move. Kinetics, "
        "Scan String, Beam and Gravity would be new controls starting at nought, so nothing stored moves; "
        "Kinetics as a fixed law rather than a knob would move every preset with Scan.",
        "CPU differences under about 5 per cent are within this machine's noise (today's core against "
        "the idle copy: %s). The Beam and Gravity figures are for a crude four-times oversampler; a real one, "
        "like the bend's, would add latency (31 samples) and cost more, and on each note the governor would "
        "count it as it counts Each note's bend."
        % _pct(CO["tidal"]["idle"], CO["tidal"]["stock"]))

    w["recommend"] = P(
        "<b>1. Memory: push nothing on the Plane.</b> Today's push makes every Breathing sound 0.65 ms "
        "later and runs a bend to add a faint grit most people would not miss - but listen to the blind "
        "round first, because it is the one change here that moves sounds people already have. If the "
        "grit was part of what you liked, keep it. If you liked the slow drift across the field, Space's "
        "Swing is the alternative, as cheap, and the only candidate that adds something. Not the type's "
        "amount: it does nothing on the bank and three unrelated things elsewhere.",
        "<b>2. Kinetics: no knob.</b> On the sounds the loop is for, it cannot be told from the loop's own "
        "wandering. Keep the phosphor law for Afterglow, where it is heard directly.",
        "<b>3. Scan String: a second round.</b> It works and costs nothing, but these presets barely show it. "
        "Round 2 would make it a sound designed to: Scan near full, a Strike, chords that change.",
        "<b>4. Beam and Gravity: per note, not per chord.</b> Both react to playing as the research hoped, "
        "and both grit chords and dyads. If either goes further it belongs on each Poly voice and in Mono, "
        "with Dyad and Chord either left out or offered knowing they grit (they are the same thing for this). "
        "Gravity's ladder already passes; the Beam's travel needs shortening first. Choose by the blind "
        "round's set 6, which has both at Chord and at Each note on the felt piano.")
    return w

def _f(v): return ("%.1f" % v).replace("-", "&minus;")
def _pct(a, b): return "%+.0f%%" % (100 * (a / b - 1))
def _span(places):
    lo = min(p[0] for p in places); hi = max(p[1] for p in places)
    widest = max(p[1] - p[0] for p in places)
    return "up to %.0f (%.0f to %.0f across the six)" % (widest, lo, hi)
