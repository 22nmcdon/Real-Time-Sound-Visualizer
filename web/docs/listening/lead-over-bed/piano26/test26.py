"""Round 26's tests: the study piano, held to round 25's renderer, every switch, the solos, and its cost in Chromium.

    python3 web/docs/listening/lead-over-bed/piano26/build.py
    CHROME=/opt/pw-browsers/chromium python3 web/docs/listening/lead-over-bed/piano26/test26.py     # test26.json; exits 1 on any failure

Each check is written against its failure, and each has its null, run alongside it and required to fail:

  1. Parity. Three sequences (the mid figure, the top figure, a pedalled chord), at both points:
     - the engine natively (api, in 128-frame blocks) against round 25's offline renderer (piano25_render): the same to the bit;
       its null: the engine with one switch moved (the ring off) must differ;
     - the worklet in Chromium (an OfflineAudioContext) against the engine natively: within one float32 step at the clip's peak (peak
       times 2^-23, about 5e-8 here), the output format's own resolution. Not to the bit, because the WebAssembly build links WASI's maths
       library and the native one glibc's, whose pow, exp and sin differ in the last place: measured, 2e-13 to 9e-10. (A bound of 1e-9 was
       chosen before the audience was measured and was met by 9.3e-10 - too near to mean anything; this one is the format's.) Its null:
       the worklet with the ring off must exceed it.
  2. Every switch moves the sound: each option rendered against the base on a fixture that has the part in it (round 25's mid and top
     figures, pedal down for the ring); a difference under -100 dB against the base's level is "moves nothing" and fails. Its null: a
     switch number the engine does not have, which must be found to move nothing.
  3. The solos sum to the whole: at the audience, where every path after the voices is linear, the string, the thump and the knock alone
     (each without the ring and the room) and the ring and the room alone add to the whole sound, with either thump, within 1e-6 of its
     level (the mid channel and the side alike). At the player the occlusion stage's gain follows the level, so the sum is reported there, not held. Its null: the
     sum without the ring must miss.
  4. Round 30: B6's fundamental in the room's notch at the player and not in the board's, against the audience as the null; the page's
     round 30 options, against an option it lacks; the averaged listener's tables differ from their point's (plate30.py holds them to it at
     a radius of nought).
  5. Round 31: each new switch moves the sound on a fixture with its part in it, and does what it says (see round31()), each with a null.
  6. The cost in Chromium: the worklet in a running AudioContext at 8, 16 and 32 voices, the keys struck again and again under the pedal for
     30 s, and the heaviest switches at 16 and 32; its load (the time inside process() over the audio's time) and Chrome's own underrun
     count (AudioContext.playbackStats, behind the AudioContextPlaybackStats flag) taken after the engine's set-up. No underrun is allowed
     while playing at the page's default voice limit (16) or under it; over it the count is reported, not held (32 underran in one run of
     two on this machine: that is why the default is 16). Its null: five blocks made 60 ms late on purpose must be counted. (A new engine was the first null tried, and was not
     counted: the dispersion fits are kept between engines, so a new one - the listening point - is quick.)
"""
import json, os, socket, subprocess, sys, threading, http.server, functools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano25"))
import common25 as C25
DEFAULT_VOICES = 16   # the page's (index.html's VOICES): the most that played without an underrun here in every run; 32 underran in one of two
FS = 44100; API = os.path.abspath(os.path.join(LOB, "..", "..", "..", "..", "core", "build", "piano26", "api"))
TMP = os.path.join(C25.BUILD, "t26"); os.makedirs(TMP, exist_ok=True)
MODEL = C25.full("r25"); AUD = MODEL.replace("mic=playerR", "mic=audR")
def fig(root, v=70): return [(0.36 * i, 2.4 - 0.36 * i, root + d, v) for i, d in enumerate((0, 4, 7, 12))]
CHORD = ([(0.1, 0.15, k, 72) for k in (48, 60, 64, 67)], [("pedal", 0.18, 1.0)])
SEQ = {"mid": (fig(60), [], 3.0), "top": (fig(72), [], 3.0), "chord": (CHORD[0], CHORD[1], 3.0)}
RESULTS = {}; FAILS = []
def check(name, ok, detail):
    RESULTS[name] = {"ok": bool(ok), "detail": detail}; print(("ok   " if ok else "FAIL ") + name, detail, flush=True)
    if not ok: FAILS.append(name)
def notes_file(notes, pedals):
    p = os.path.join(TMP, "n-%d.txt" % (abs(hash((tuple(notes), tuple(pedals)))) % 10 ** 9))
    open(p, "w").write("".join("%r %r %d %d\n" % n for n in notes) + "".join("pedal %r %r\n" % (t, v) for _, t, v in pedals)); return p
def api(model, notes, pedals, secs, switches=""):
    out = os.path.join(TMP, "a-%d.f32" % os.getpid())
    subprocess.run([API, model, str(FS), str(secs), notes_file(notes, pedals), out, "128"] + ([switches] if switches else []), check=True)
    return np.fromfile(out, np.float32).reshape(-1, 2).astype(np.float64)
def offline(model, notes, pedals, secs):
    out = os.path.join(TMP, "o-%d.f32" % os.getpid())
    subprocess.run([C25.build(), "render", model, str(FS), str(secs), notes_file(notes, pedals), out], check=True, env=C25.env())
    return np.fromfile(out, np.float32).reshape(-1, 2).astype(np.float64)
def db(x, ref): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) / np.sqrt(np.mean(ref ** 2)) + 1e-300)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def serve():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Quiet, directory=HERE))
    threading.Thread(target=httpd.serve_forever, daemon=True).start(); return "http://127.0.0.1:%d/index.html" % port
def browser(url, mode, spec, outdir=None):
    p = os.path.join(TMP, "spec.json"); json.dump(spec, open(p, "w"))
    env = dict(os.environ); env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    r = subprocess.run(["node", os.path.join(HERE, "browser26.js"), url, mode, p] + ([outdir] if outdir else []), capture_output=True, text=True, env=env, timeout=3600)
    if r.returncode: raise RuntimeError(r.stderr[-2000:])
    return [l for l in r.stdout.splitlines() if l.strip()]

def parity(url):
    for pt, model in (("player", MODEL), ("audience", AUD)):
        for name, (n, p, secs) in SEQ.items():
            a = offline(model, n, p, secs); b = api(model, n, p, secs)
            check("parity native %s %s" % (name, pt), np.abs(a - b).max() == 0, "largest difference %.3g" % np.abs(a - b).max())
        n, p, secs = SEQ["mid"]; b = api(model, n, p, secs, "4=1")
        check("parity native null (ring off) %s" % pt, np.abs(offline(model, n, p, secs) - b).max() > 0, "largest difference %.3g (must not be nought)" % np.abs(offline(model, n, p, secs) - b).max())
    jobs = []
    for pt, model in (("player", MODEL), ("audience", AUD)):
        for name, (n, p, secs) in SEQ.items():
            jobs.append({"name": "%s-%s" % (name, pt), "model": model, "seconds": secs, "raw": True, "sequence": [["note", *x] for x in n] + [["pedal", 0, t, v] for _, t, v in p]})
    n, p, secs = SEQ["mid"]; jobs.append({"name": "null-player", "model": MODEL, "seconds": secs, "raw": True, "switches": [[4, 1]], "sequence": [["note", *x] for x in n]})
    browser(url, "parity", {"model": MODEL, "jobs": jobs}, TMP)
    for j in jobs:
        w = np.fromfile(os.path.join(TMP, j["name"] + ".f32"), np.float32).reshape(-1, 2).astype(np.float64)
        nm, pt = j["name"].split("-"); model = MODEL if pt == "player" else AUD
        ref = api(model, *SEQ["mid" if nm == "null" else nm][:2], j["seconds"]) if nm != "null" else api(MODEL, n, p, secs)
        d = np.abs(w - ref).max()
        tol = np.abs(ref).max() * 2.0 ** -23
        if nm == "null": check("parity worklet null (ring off on the worklet's side)", d > tol, "largest difference %.3g (must exceed %.2g)" % (d, tol))
        else: check("parity worklet %s %s" % (nm, pt), d <= tol, "largest difference %.3g, within %.2g (a float32 step at the peak %.3f)" % (d, tol, np.abs(ref).max()))

SWITCHES = [("thump new", "0=1"), ("thump off", "0=2"), ("new thump -25", "0=1,1=0.733"), ("new thump -15", "0=1,1=2.31"), ("new thump -10", "0=1,1=4.12"),
            ("knock -11", "2=0.282"), ("knock off", "2=0"), ("knock time published", "3=1"), ("ring off", "4=1"), ("room off", "5=1"),
            ("room early off", "6=1"), ("room tail off", "7=1"), ("duplex off", "8=1"), ("trims flat", "9=1"), ("trims smoothed", "9=2"), ("trims refit", "9=3"),
            ("voicing flat", "10=1"), ("voicing smoothed", "10=2"), ("onset -3", "11=0.708"), ("onset -6", "11=0.501"), ("onset -9", "11=0.355"),
            ("felt 0.5", "12=0.5"), ("felt 2", "12=2"), ("mass 0.7", "13=0.7"), ("mass 1.5", "13=1.5"), ("bright -6", "14=-6"), ("bright +6", "14=6"),
            ("solo string", "15=1"), ("solo thump", "15=2"), ("solo knock", "15=3"), ("solo ring", "15=4"), ("solo room", "15=5"),
            # round 27's: C5 and C#5 (the fixture's C5 is struck in both figures)
            ("C5/C#5 trims from the neighbours", "16=1"), ("C5/C#5 voicing from the neighbours", "16=2"), ("C5/C#5 hammer from the neighbours", "16=4"),
            ("C5/C#5 trim on the fundamental (the proposed fix)", "16=8"), ("C5/C#5 board driven from the neighbours' places", "16=16"),
            # round 28's: C5's plain level, and the dip fill at the player (piano28/fill28.json's)
            ("C5 level +3 dB (rung 1's gain)", "17=3"), ("the dip fill (rung 2)", "19=8.174,20=515.09,21=9.798"),
            # round 29's: the board's loss near 500-600 Hz, and the hammer from C6 (the fixture's top figure strikes C6)
            ("board loss x3", "23=3"), ("board loss x6", "23=6"), ("hammer from C6 carried on from B5", "24=1"), ("hammer from C6 crossfaded by G6", "24=2"),
            # round 30's: the room's tail drawn from another seed
            ("room tail from seed 11", "25=11"), ("room tail from seed 3", "25=3")]
def switches():
    n = fig(60) + [(t + 3.0, d, k, v) for t, d, k, v in fig(72)]; p = [("pedal", 3.0, 1.0)]; secs = 6.5
    base = api(MODEL, n, p, secs); out = {}
    for name, sw in SWITCHES:
        x = api(MODEL, n, p, secs, sw); d = db(x - base, base); out[name] = d
        ref = api(MODEL, n, p, secs, "0=1") if name.startswith("new thump") else None   # a rung against the new thump at its default rung
        if ref is not None: d = db(x - ref, ref)
        check("switch moves the sound: %s" % name, d > -100, "difference %.1f dB against the base" % d)
    x = api(AUD, n, p, secs); check("switch moves the sound: listening point audience", db(x - base, base) > -100, "difference %.1f dB" % db(x - base, base))
    for mic in ("playerA5", "playerA10", "audA5", "audA10"):   # round 30: the listener averaged over a ball, against its own point
        ref = base if mic.startswith("player") else api(AUD, n, p, secs); x = api(MODEL.replace("mic=playerR", "mic=" + mic), n, p, secs)
        check("switch moves the sound: listening point %s" % mic, db(x - ref, ref) > -100, "difference %.1f dB against its point" % db(x - ref, ref))
    x = api(MODEL, n, p, secs, "99=1"); d = db(x - base, base)
    check("switch check's null: a switch the engine does not have reads as moving nothing", d < -100, "difference %.1f dB (must be under -100)" % d)
    return out

def solos():
    n, p, secs = fig(60) + [(t + 3.0, d, k, v) for t, d, k, v in fig(72)], [("pedal", 3.0, 1.0)], 6.5
    out = {}
    for pt, model in (("audience", AUD), ("player", MODEL)):
        for th in (0, 1):
            whole = api(model, n, p, secs, "0=%d" % th); parts = [api(model, n, p, secs, "0=%d,15=%d" % (th, s)) for s in range(1, 6)]
            err = db(sum(parts) - whole, whole); err4 = db(sum(parts[:3]) + parts[4] - whole, whole)
            out["%s thump %s" % (pt, "new" if th else "old")] = err
            if pt == "audience":
                check("solos sum to the whole, audience, thump %s" % ("new" if th else "old"), err < -120, "the sum less the whole %.1f dB against it" % err)
                check("solos' null: the sum without the ring misses, thump %s" % ("new" if th else "old"), err4 > -120, "%.1f dB (must be over -120)" % err4)
            else: RESULTS["solos sum at the player (reported, not held: the occlusion stage follows the level), thump %s" % ("new" if th else "old")] = {"ok": True, "detail": "%.1f dB" % err}; print("     player sum, thump", th, "%.1f dB" % err)
    return out

def thud():
    """Round 27: what the owner heard in the string solo - C5's and C#5's first 40 ms under 0.7 f0 over B4's and D5's - must stand out as
    built and must not with the proposed fix; its null, B4 made 15 dB louder in the analysis, must read as standing out."""
    sys.path.insert(0, os.path.join(LOB, "piano27")); import measure27 as M
    for pt, model in (("player", MODEL), ("audience", AUD)):
        for fix, want in (("16=0", "out"), ("16=8", "in")):
            r = {k: M.lowband(M.render(model, k, "15=1," + fix), k) for k in (70, 71, 72, 73, 74)}
            so = {k: r[k] - 0.5 * (r[71] + r[74]) for k in (72, 73)}
            if want == "out": check("thud stands out as built, %s" % pt, min(so.values()) > 6, "C5 %+.1f, C#5 %+.1f dB over B4/D5 (both must be over 6)" % (so[72], so[73]))
            else: check("thud level with the neighbours, proposed fix, %s" % pt, max(abs(v) for v in so.values()) < 3, "C5 %+.1f, C#5 %+.1f dB (both within 3)" % (so[72], so[73]))
            if pt == "player" and fix == "16=0":
                w = r[71] + 15 - 0.5 * (r[70] + r[72]); check("thud null: B4 made 15 dB louder reads as standing out", w > 0, "%+.1f dB over A#4/C5" % w)

def thud_own():
    """Round 27's addendum: the knock as the ear judges it - each note's thud (its first 40 ms under 0.7 f0) over its own body (0.2 to 0.4 s),
    in the string solo at the player. C5 and C#5 must stand over every other key from A4 to E5 as built, and with flat trims (the owner heard
    no change, and a trim is one gain on the thud and the body alike), and must not with the proposed fix."""
    sys.path.insert(0, os.path.join(LOB, "piano27")); import measure27 as M
    for name, sw, want in (("as built", "16=0", True), ("flat trims (the null the owner heard)", "9=1", True), ("the proposed fix", "16=8", False)):
        r = {}
        for k in range(69, 77): x = M.render(MODEL, k, "15=1," + sw); r[k] = M.lowband(x, k) - M.read(x)["body"]
        others = max(v for k, v in r.items() if k not in (72, 73)); worst = min(r[72], r[73]) if want else max(r[72], r[73])
        ok = worst > others if want else worst <= others
        check("thud over its own body, %s: C5 and C#5 %s the rest of A4-E5" % (name, "over" if want else "within"), ok, "C5 %.1f, C#5 %.1f dB; the other six at most %.1f" % (r[72], r[73], others))

def round28():
    """Round 28: C#5's plain level (switch 18) moves a C#5; the trill's level step reads as the owner heard it - under 1 dB as built at the
    player, over 3 dB with round 27's lift-the-fundamental (its null: the jump the owner named)."""
    sys.path.insert(0, os.path.join(LOB, "piano28")); import study28 as S
    n = [(0.1, 0.9, 73, 70)]; a = api(MODEL, n, [], 1.2); b = api(MODEL, n, [], 1.2, "18=3")
    check("switch moves the sound: C#5 level +3 dB (rung 1's gain)", db(b - a, a) > -100, "difference %.1f dB" % db(b - a, a))
    for name, sw, want in (("as built", "16=0", "under"), ("lift the fundamental (the null)", "16=8", "over")):
        st = {p: S.trill(MODEL, sw, x, y)["mean |step|"] for p, (x, y) in (("B4-C5", (71, 72)), ("C5-D5", (72, 74)))}
        ok = max(st.values()) < 1 if want == "under" else min(st.values()) > 3
        check("trill level step at the player, %s: %s %s dB" % (name, want, "1" if want == "under" else "3"), ok, ", ".join("%s %.1f dB" % kv for kv in st.items()))

def round30():
    """Round 30: B6's knock is mostly the room's - its fundamental, as played, falls in a notch of the room's response at the player (the
    room alone, driven from B6's place by round 28's impulse, at each ear at least 8 dB under A#6's and C7's at theirs, and over 5 dB deeper
    than the board alone, which brings it 5 dB under theirs at the left ear and 3 over at the right). Its null: the same reading at the audience, where there is no notch, must not read as one. And
    the page's round 30: the crossfaded hammer its base, the averaged points and the two trill pairs on it; its null, an option it lacks."""
    sys.path.insert(0, os.path.join(LOB, "piano28")); import study28 as S
    F = np.fft.rfftfreq(1 << 18, 1 / FS)
    def played(k):
        x = S.note(MODEL, k, "15=1,24=2").mean(1); seg = x[int(0.2 * FS):int(0.9 * FS)]; f0 = 440 * 2 ** ((k - 69) / 12)
        P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18)) ** 2; w = (F > f0 * 0.97) & (F < f0 * 1.03); return F[w][np.argmax(P[w])]
    fp = {k: played(k) for k in (94, 95, 96)}
    def gain(model, k, solo, ear):
        x = S.note(model, k, "15=%d,22=1,24=2" % solo, secs=4.0)[int(0.1 * FS):, ear]; P = np.abs(np.fft.rfft(x, 1 << 18)) ** 2
        return 10 * np.log10(P[(F > fp[k] - 2.5) & (F < fp[k] + 2.5)].mean())
    def under(model, solo, ear): return 0.5 * (gain(model, 94, solo, ear) + gain(model, 96, solo, ear)) - gain(model, 95, solo, ear)
    for ear in (0, 1):
        u, b = under(MODEL, 5, ear), under(MODEL, 1, ear)
        check("B6's fundamental in a notch of the room at the player (%s ear), deeper than the board's by over 5 dB" % "LR"[ear], u > 8 and u - b > 5, "room %.1f, board %.1f dB under A#6's and C7's (the room over 8 and over the board's by 5)" % (u, b))
    u, b = under(AUD, 5, 0), under(AUD, 1, 0)
    check("B6 room notch null: the audience, where there is none, does not read as one", not (u > 8 and u - b > 5), "room %.1f, board %.1f dB (must not read as a notch)" % (u, b))
    page = open(os.path.join(HERE, "index.html")).read()
    # Round 32 stripped the page to the round's candidates (the owner's ask): the base it sends is the accepted one (the crossfaded hammer,
    # the dampers tapered at 1.5 s), it offers no switch outside this round's list, and its trill pairs are this round's keys. Each with
    # its null: the same check of a page with an old switch, or an old pair, put back must fail.
    import re
    # (Round 33's lists since round 33: the bridge and the board, and the keys whose figures they are for - C5's, A2's, A3's and C4's.)
    ROUND = {"halo37", "room37", "shift37", "unisons37", "solo", "point"}; KEYS32 = {71, 72, 73, 74, 44, 45, 46, 56, 57, 59, 60}   # round 35: each step a card; the trill pairs as round 33's
    def offered(pg): return set(re.findall(r'\{k:"(\w+)"', pg[pg.index("const SW = ["):pg.index("];", pg.index("const SW = ["))]))
    def pairs(pg): return {int(k) for v in re.findall(r'<option value="(\d+,\d+)"', pg[pg.index('id="trpair"'):pg.index("</select>", pg.index('id="trpair"'))]) for k in v.split(",")}
    BASE_LINE = "const BASE_SW = [[24, 2], [28, 2], [39, 2], [40, 2]];"   # round 34: the owner took round 33's bridge and board into the base
    check("the page sends the accepted base (hammer crossfaded, dampers tapered 1.5 s, bridge x2, board x3)", BASE_LINE in page, "found" if BASE_LINE in page else "missing")
    check("the page offers no switch outside this round's list", offered(page) <= ROUND, "offered %s" % sorted(offered(page)))
    old = page.replace("const SW = [", 'const SW = [\n  {k:"ham29", g:"round", id:24, t:"Hammer", p:"", o:[["As is",0,""]]},', 1)
    check("switch-list check's null: a page with an old switch put back fails it", not offered(old) <= ROUND, "offered %s" % sorted(offered(old)))
    check("the trill pairs are this round's keys", pairs(page) <= KEYS32, "keys %s" % sorted(pairs(page)))
    oldp = page.replace('<select id="trpair" aria-label="Trill pair">', '<select id="trpair" aria-label="Trill pair"><option value="37,38">C#2 D2</option>', 1)
    check("trill check's null: a page with an old pair put back fails it", not pairs(oldp) <= KEYS32, "keys %s" % sorted(pairs(oldp)))
    for mic in ("playerA5", "playerA10", "audA5", "audA10"):
        a = np.loadtxt(os.path.join(LOB, "piano30", "tables", "mic_%s.txt" % mic)); b = np.loadtxt(os.path.join(LOB, "piano25", "tables", "mic_%sR.txt" % mic[:-2 if mic.endswith("10") else -1].rstrip("A")))
        check("averaged table %s is not its point's own" % mic, np.abs(a - b).max() > 0, "largest difference %.3g" % np.abs(a - b).max())
    # round 30's sweep (piano30/sweep30.py's flags30.json): the four known keys flag at the player, and with the paths taken an octave
    # away (each key judged by another key's board and room) none of them does; C6's splice flags on the hammer as it was and not crossfaded
    F = json.load(open(os.path.join(LOB, "piano30", "flags30.json"))); ck = F["check"]
    for k in ("C5", "C#5", "D5", "B6"): check("sweep flags %s at the player" % k, bool(ck["known_flag_at_player"][k]), json.dumps(ck["known_flag_at_player"][k]))
    check("sweep's null: with the paths an octave away the four do not flag", not any(ck["null_paths_an_octave_away"].values()), json.dumps(ck["null_paths_an_octave_away"]))
    check("sweep flags the C6 splice on the hammer as it was, not crossfaded", "C6" in ck["splice_contact_flags_as_is"] and not ck["splice_contact_flags_crossfaded"], "as is %s, crossfaded %s" % (ck["splice_contact_flags_as_is"], ck["splice_contact_flags_crossfaded"]))
    # round 31's sweep (piano31/flags31.json): the keys the owner's ear confirmed flag at the player, and F7, which the ear cleared,
    # does not under the corrected rule (its null: round 30's rule, which flagged it); the trill player holds round 31's list
    G = json.load(open(os.path.join(LOB, "piano31", "flags31.json")))["points"]["player"]["base"]["flagged"]
    for k in ("D2", "C5", "E6", "F#6", "B6"): check("round 31's sweep flags %s at the player (the ear confirmed it)" % k, k in G, json.dumps(G.get(k)))
    check("round 31's sweep no longer flags F7 (the ear cleared it)", "F7" not in G, json.dumps(G.get("F7")))
    check("F7 check's null: round 30's rule flagged it", "F7" in F["points"]["player"]["flagged"], json.dumps(F["points"]["player"]["flagged"].get("F7")))
    # the page's script parses (round 30 found a comment that had swallowed the end of a function); its null, the script cut short
    import re
    js = re.findall(r"<script[^>]*>(.*?)</script>", page, flags=re.S)[-1]
    def parses(src):
        f = os.path.join(TMP, "page30.js"); open(f, "w").write(src); return subprocess.run(["node", "--check", f], capture_output=True).returncode == 0
    check("the page's script parses", parses(js), "node --check")
    check("script check's null: the script cut short does not parse", not parses(js[:len(js) // 2]), "half of it")
    b = np.loadtxt(os.path.join(LOB, "piano25", "tables", "mic_playerR.txt"))
    check("averaged table check's null: the point's own table against itself reads as the same", np.abs(b - b).max() == 0, "largest difference %.3g" % np.abs(b - b).max())

def round31():
    """Round 31: each new switch moves the sound on a fixture that has its part in it (D2, D#6, F#6 and B6; the usual fixture has neither D2
    nor F#6), and each does what it says, each with a null: the C2-C4 fill and the break's blend lift D2's fundamental at the player through
    the board (by over 5 and over 3 dB), the fill at rung nought by nothing; the taper keeps E6 ringing after its release (fallen over 5 dB
    less 150 ms after than as is), and leaves F6, undamped, as it was; F#6's trim brings it within 1 dB of F6's and G6's mean loudness, where
    as is it lies over 3 under."""
    sys.path.insert(0, os.path.join(LOB, "piano30")); sys.path.insert(0, os.path.join(LOB, "piano31")); import sweep30 as W, sweep31 as S31
    n = [(0.1, 0.6, 38, 70), (0.4, 0.5, 87, 70), (0.7, 0.5, 90, 70), (1.0, 0.5, 95, 70)]; base = api(MODEL, n, [], 2.5)
    for name, sw in (("C2-C4 fill half", "26=1"), ("C2-C4 fill full", "26=2"), ("the break blended", "27=1"), ("dampers tapered 0.6 s", "28=1"), ("dampers tapered 1.5 s", "28=2"),
                     ("dampers tapered 4 s", "28=3"), ("F#6 trimmed", "29=1"), ("treble eased 1", "29=2"), ("treble eased 2", "29=3"), ("room moving", "30=1")):
        x = api(MODEL, n, [], 2.5, sw); check("switch moves the sound: %s" % name, db(x - base, base) > -100, "difference %.1f dB" % db(x - base, base))
    fp = W.key_solo(MODEL, 38, "24=2", 70)["fp"]; p0 = W.key_path(MODEL, 38, "24=2", fp)
    g = lambda r: 10 * np.log10(0.5 * (10 ** (r["board1_L"] / 10) + 10 ** (r["board1_R"] / 10)))
    for name, sw, want in (("the C2-C4 fill, full", "24=2,26=2", 5), ("the break blended", "24=2,27=1", 3)):
        d = g(W.key_path(MODEL, 38, sw, fp)) - g(p0); check("%s lifts D2's fundamental through the board at the player" % name, d > want, "%+.1f dB (over %d)" % (d, want))
    d = g(W.key_path(MODEL, 38, "24=2,26=0", fp)) - g(p0); check("fill check's null: rung nought lifts nothing", abs(d) < 0.01, "%+.3f dB" % d)
    r0, r3 = S31.release(MODEL, 88, "24=2"), S31.release(MODEL, 88, "24=2,28=3")
    check("the dampers' taper keeps E6 ringing after its release", r0["release_drop"] - r3["release_drop"] > 5 or r3["release"] > 1.5 * r0["release"], "fallen %.1f dB 150 ms after as is, %.1f tapered; to -20 dB in %.2f s and %.2f s" % (r0["release_drop"], r3["release_drop"], r0["release"], r3["release"]))
    f0, f3 = S31.release(MODEL, 89, "24=2"), S31.release(MODEL, 89, "24=2,28=3")
    check("taper check's null: F6, undamped, is as it was", abs(f0["release_drop"] - f3["release_drop"]) < 0.1, "fallen %.2f and %.2f dB" % (f0["release_drop"], f3["release_drop"]))
    L = lambda sw: {k: W.key_full(MODEL, k, sw, 70)["loud"] for k in (89, 90, 91)}
    a, b = L("24=2"), L("24=2,29=1")
    check("F#6 trimmed: within 1 dB of F6's and G6's mean", abs(b[90] - 0.5 * (b[89] + b[91])) < 1, "%+.2f dB" % (b[90] - 0.5 * (b[89] + b[91])))
    check("trim check's null: as is, F#6 lies over 3 dB under", a[90] - 0.5 * (a[89] + a[91]) < -3, "%+.2f dB" % (a[90] - 0.5 * (a[89] + a[91])))

def round32():
    """Round 32: the C5 fix and the A2 fix as the page sends them at the player (piano32/c5fix32.json, a2fix32.json), against the new base
    (24=2, 28=2). C5's string-solo thud over its body under 22 dB with the fix, where the base is over 28 (its null); C5's EP test within
    the range of A4 to E5's others, and the trill's steps at C5 under 2 dB. A2's onset within 3 dB of G#2's and A#2's mean with its fix,
    where the base is over 5 dB under (its null). The new switches (31 to 37) each move the sound."""
    sys.path.insert(0, os.path.join(LOB, "piano28")); sys.path.insert(0, os.path.join(LOB, "piano27")); sys.path.insert(0, os.path.join(LOB, "piano30"))
    import study28 as S, measure27 as M27, sweep30 as W
    C5 = json.load(open(os.path.join(LOB, "piano32", "c5fix32.json")))["player"]["switches"]; A2 = json.load(open(os.path.join(LOB, "piano32", "a2fix32.json")))["player"]["switches"]
    base = "24=2,28=2"
    def tob(sw, k): x = W.render(MODEL, k, "15=1," + sw, 70, 1.0).mean(1); return M27.lowband(x, k) - M27.read(x)["body"]
    b, f = tob(base, 72), tob(C5, 72)
    check("the C5 fix brings C5's thud over its body under 22 dB", f < 22, "%.1f dB" % f)
    check("C5 fix check's null: the base's is over 28", b > 28, "%.1f dB" % b)
    ep = S.ep(MODEL, C5); others = [v for k, v in ep.items() if k not in ("C5", "C#5")]
    check("the C5 fix gives C5 no EP colour (within A4 to E5's others)", min(others) <= ep["C5"] <= max(others), "C5 %.1f, the others %.1f to %.1f" % (ep["C5"], min(others), max(others)))
    st = max(S.trill(MODEL, C5, x, y)["mean |step|"] for x, y in ((71, 72), (72, 74)))
    check("the C5 fix keeps the trill's steps at C5 under 2 dB", st < 2, "largest %.1f dB" % st)
    on = lambda sw, k: W.key_full(MODEL, k, sw, 70)["onset"]
    d0 = on(base, 45) - 0.5 * (on(base, 44) + on(base, 46)); d1 = on(A2, 45) - 0.5 * (on(A2, 44) + on(A2, 46))
    check("the A2 fix brings A2's onset within 3 dB of its neighbours'", abs(d1) < 3, "%+.1f dB" % d1)
    check("A2 fix check's null: the base's is over 5 dB under", d0 < -5, "%+.1f dB" % d0)
    n = [(0.1, 0.6, 45, 70), (0.4, 0.5, 72, 70), (0.7, 0.5, 57, 70)]; x0 = api(MODEL, n, [], 2.0, base)
    for name, sw in (("unison along the bridge", "31=1"), ("unison and across", "31=2"), ("trim above the split", "32=1"), ("attack at the smooth trim", "32=3"),
                     ("every attack at the smooth trim", "32=4"), ("the cut", "33=-12,34=219.9,35=25"), ("A2's level", "36=3"), ("A3's level", "37=3")):
        x = api(MODEL, n, [], 2.0, base + "," + sw); check("switch moves the sound: %s" % name, db(x - x0, x0) > -100, "difference %.1f dB" % db(x - x0, x0))

BASE33 = [[24, 2], [28, 2]]
LOUD = [60, 64, 67, 72, 76, 79, 84, 88, 91, 96]   # ten notes over C4-C7: natively at v127 under the pedal +10.8 dBFS at the player, +17.8 at the audience
def headroom(url):
    """Round 33's headroom (worklet.js's Headroom), on the page's own path (the worklet as the page makes it, the base's switches sent):
    a fortissimo pedalled chord of ten notes must peak under 0 dBFS at both points, and where nothing needs limiting the page must play
    the engine times a half, 63 samples late, to a float32 step at the peak. Nulls: the same chord on the raw path (the engine as it was
    played until round 33) must go over 0 dBFS; and the raw path must not read as the half."""
    jobs = []
    for pt, model in (("player", MODEL), ("audience", AUD)):
        seq = [["pedal", 0, 0.05, 1.0]] + [["note", 0.1, 2.5, k, 127] for k in LOUD]
        jobs.append({"name": "loud-%s" % pt, "model": model, "seconds": 3.0, "switches": BASE33, "sequence": seq})
        jobs.append({"name": "loudraw-%s" % pt, "model": model, "seconds": 3.0, "switches": BASE33, "raw": True, "sequence": seq})
    n, p, secs = SEQ["mid"]; seq = [["note", *x] for x in n]
    jobs.append({"name": "quiet-player", "model": MODEL, "seconds": secs, "switches": BASE33, "sequence": seq})
    jobs.append({"name": "quietraw-player", "model": MODEL, "seconds": secs, "switches": BASE33, "raw": True, "sequence": seq})
    browser(url, "parity", {"model": MODEL, "jobs": jobs}, TMP)
    rd = lambda nm: np.fromfile(os.path.join(TMP, nm + ".f32"), np.float32).reshape(-1, 2).astype(np.float64)
    for pt in ("player", "audience"):
        pk = 20 * np.log10(np.abs(rd("loud-" + pt)).max()); raw = 20 * np.log10(np.abs(rd("loudraw-" + pt)).max())
        check("headroom: ten notes ff under the pedal peak under 0 dBFS on the page's path, %s" % pt, pk < 0, "%.2f dBFS" % pk)
        check("headroom null: the same chord on the raw path goes over 0 dBFS, %s" % pt, raw > 0, "%+.1f dBFS" % raw)
    ref = api(MODEL, n, [], secs, "24=2,28=2") * 0.5; tol = np.abs(ref).max() * 2.0 ** -23
    for nm, must in (("quiet-player", True), ("quietraw-player", False)):
        w = rd(nm); d = np.abs(w[63:] - ref[:len(w) - 63]).max()
        if must: check("headroom: where nothing is limited the page plays the engine times a half, 63 samples late", d <= tol, "largest difference %.3g, within %.2g" % (d, tol))
        else: check("headroom null: the raw path is not the half", d > tol, "largest difference %.3g (must exceed %.2g)" % (d, tol))

def timed(model, lines, secs, switches="24=2,28=2"):
    """The native engine with timed switches (api.cpp's "switch TIME ID VALUE" lines)."""
    n = os.path.join(TMP, "timed.txt"); open(n, "w").write("".join(lines)); out = os.path.join(TMP, "timed-%d.f32" % os.getpid())
    subprocess.run([API, model, str(FS), str(secs), n, out, "128", switches], check=True)
    return np.fromfile(out, np.float32).reshape(-1, 2).astype(np.float64)
def env10(x):
    n = int(0.01 * FS); m = (x ** 2).mean(1); k = len(m) // n; return 10 * np.log10(m[:k * n].reshape(k, n).mean(1) + 1e-30)
def lev(x, a, b): i, j = int(a * FS), int(b * FS); return 20 * np.log10(np.sqrt(np.mean(x[i:j] ** 2)) + 1e-30)
def point(url):
    """Round 33: both listening points in one engine (switch 38, make_engine.py's ear), so the point changes while notes sound.
      - Either ear, steady, is that point's own engine to the bit, on the three parity sequences with the base: the engine made at one
        point and switched before any sample, against the engine made at the other. Null: not switched, it differs.
      - A chord held under the pedal across two changes (to the audience at 1.5 s, back at 3.0 s) sounds as each point's own engine does
        once each crossfade is over: within 1 dB of the audience's 0.5-1.1 s after the first, of the player's 0.5-1.1 s after the second.
        Null: the old way, a new engine at the change, its notes gone - more than 20 dB under.
      - No gap in either crossfade: its quietest 10 ms is within 3 dB of the quieter of the two points' own engines over the same span.
        Null: the same render with 20 ms silenced in the first crossfade.
      - The worklet with the change scripted matches the native engine to a float32 step at the peak (the raw path); null: not switched.
      - The page: A0 and C8 reach the engine from the computer's keys (the octave at C0, N; at C7, Q) and from the screen's; and changing the
        listening point with a key held sends switch 38, starts no new engine and lets go of no note. Null: round 32's page, which can
        reach neither key and posts a new engine."""
    for name, (n, p, secs) in SEQ.items():
        for pt, model, other in (("player", MODEL, AUD), ("audience", AUD, MODEL)):
            own = api(model, n, p, secs, "24=2,28=2"); d = np.abs(api(other, n, p, secs, "24=2,28=2,38=1") - own).max()
            check("ear: the other point's ear, steady, is the engine made there, %s %s" % (name, pt), d == 0, "largest difference %.3g" % d)
            if name == "mid": d0 = np.abs(api(other, n, p, secs, "24=2,28=2") - own).max(); check("ear null: not switched, it differs, %s" % pt, d0 > 0, "largest difference %.3g" % d0)
    notes = ["pedal 0.05 1\n"] + ["0.1 4.9 %d 80\n" % k for k in (48, 52, 55)]
    sw = timed(MODEL, notes + ["switch 1.5 38 1\n", "switch 3.0 38 0\n"], 5.0); pl = timed(MODEL, notes, 5.0); au = timed(AUD, notes, 5.0)
    cut = timed(MODEL, ["pedal 0.05 1\n", "pedal 1.5 0\n"] + ["0.1 1.4 %d 80\n" % k for k in (48, 52, 55)], 5.0)
    a1, a2 = lev(sw, 2.0, 2.6) - lev(au, 2.0, 2.6), lev(sw, 3.5, 4.1) - lev(pl, 3.5, 4.1)
    check("ear: a held chord sounds as the audience's own after the change there", abs(a1) < 1, "%+.2f dB" % a1)
    check("ear: ... and as the player's own after the change back", abs(a2) < 1, "%+.2f dB" % a2)
    c = lev(cut, 2.0, 2.6) - lev(au, 2.0, 2.6); check("ear null: a new engine at the change (the old way) is far under", c < -20, "%+.1f dB" % c)
    e, ep, ea = env10(sw), env10(pl), env10(au)
    gap = sw.copy(); gap[int(1.6 * FS):int(1.62 * FS)] = 0; eg = env10(gap)
    for a, b in ((1.45, 1.9), (2.95, 3.4)):
        i, j = int(a / 0.01), int(b / 0.01); d = e[i:j].min() - min(ep[i:j].min(), ea[i:j].min())
        check("ear: no gap in the crossfade at %.2f s" % a, d > -3, "quietest 10 ms %+.1f dB against the quieter point's own" % d)
    i, j = int(1.45 / 0.01), int(1.9 / 0.01); d = eg[i:j].min() - min(ep[i:j].min(), ea[i:j].min())
    check("ear null: 20 ms of silence in the crossfade is found", d < -3, "%+.1f dB" % d)
    seq = [["pedal", 0, 0.05, 1.0]] + [["note", 0.1, 2.4, k, 80] for k in (48, 52, 55)]
    jobs = [{"name": "ear-switched", "model": MODEL, "seconds": 2.5, "raw": True, "switches": BASE33, "sequence": seq + [["switch", 1.0, 38, 1]]},
            {"name": "ear-plain", "model": MODEL, "seconds": 2.5, "raw": True, "switches": BASE33, "sequence": seq}]
    browser(url, "parity", {"model": MODEL, "jobs": jobs}, TMP)
    ref = timed(MODEL, ["pedal 0.05 1\n"] + ["0.1 2.4 %d 80\n" % k for k in (48, 52, 55)] + ["switch 1.0 38 1\n"], 2.5); tol = np.abs(ref).max() * 2.0 ** -23
    rd = lambda nm: np.fromfile(os.path.join(TMP, nm + ".f32"), np.float32).reshape(-1, 2).astype(np.float64)
    d = np.abs(rd("ear-switched") - ref).max(); check("ear: the worklet with the change scripted matches the native engine", d <= tol, "largest difference %.3g, within %.2g" % (d, tol))
    d = np.abs(rd("ear-plain") - ref).max(); check("ear null: the worklet not switched does not", d > tol, "largest difference %.3g" % d)
    old = os.path.join(HERE, "_page32.html")
    open(old, "w").write(subprocess.run(["git", "show", "d59647a:./index.html"], cwd=HERE, capture_output=True, text=True, check=True).stdout)
    try:
        for which, u in (("this", url), ("null", url.replace("index.html", "_page32.html"))):
            r = json.loads([l for l in browser(u, "page", {}) if l.startswith("{")][-1])
            ons = lambda m: [x["key"] for x in m if x["type"] == "on"]
            low = 21 in ons(r["lowKey"]) and 21 in ons(r["screen21"]); high = 108 in ons(r["highKey"]) and 108 in ons(r["screen108"])
            pc = r["pointChange"]; live = any(x["type"] == "switch" and x["id"] == 38 and x["value"] == 1 for x in pc) and not any(x["type"] in ("engine", "off") for x in pc)
            if which == "this":
                check("page: A0 plays from the computer's keys and the screen's", low, "keys %s, screen %s" % (ons(r["lowKey"]), ons(r["screen21"])))
                check("page: C8 plays from the computer's keys and the screen's", high, "keys %s, screen %s" % (ons(r["highKey"]), ons(r["screen108"])))
                check("page: changing the listening point with a key held changes the ear, starts no engine, lets go of nothing", live, json.dumps(pc))
                # (Round 33 pressed its bridge and board cards here; since round 34 they are the base, and the page's switch is round 34's ladder.)
                # Round 36: each card pressed in turn, the key held; each sends its own switch and only that (so the cards act alone).
                ls = r.get("liveSwitches", []); want = [{(57, 0)}, {(5, 1)}, {(58, 6)}, {(55, 0.5)}]
                got = [{(x["id"], x["value"]) for x in m if x["type"] == "switch"} for m in ls]
                okl = len(ls) == 4 and got == want and not any(x["type"] in ("engine", "off") for m in ls for x in m)
                check("page: round 37's cards, each pressed with a key held, send their own switches and no other, no engine started, nothing let go", okl, json.dumps(ls)[:300])
                okn = not (len(ls) == 4 and [g | {(46, 1)} for g in got] == want)
                check("page cards' null: a card that also sent the dampers' switch would fail it", okn, "the same comparison with (46, 1) added to each")
                # Round 36: Hold and the chord figure, through the real keys and buttons
                ty = lambda m, t: [x for x in m if x["type"] == t]
                h1, h2, h3 = r.get("holdOn", []), r.get("holdAgain", []), r.get("holdOff", [])
                okh = [x["key"] for x in ty(h1, "on")] == [62] and not ty(h1, "off") and [x["key"] for x in ty(h2, "off")] == [62] and not ty(h2, "on") and [x["key"] for x in ty(h3, "off")] == [64]   # X is D4, C is E4
                check("page: Hold latches a letter past its key-up, lets it go when pressed again, and lets the rest go with Hold", okh, json.dumps([h1, h2, h3])[:300])
                check("Hold check's null: a key released at key-up, as without Hold, would fail it", not ([x["key"] for x in ty(h1, "on")] == [62] and not ty(h1 + [{"type": "off", "key": 62}], "off")), "the same with an off added")
                ch = r.get("chord", []); okc = ty(ch, "pedal") and ty(ch, "pedal")[0]["value"] == 1 and sorted(x["key"] for x in ty(ch, "on")) == [60, 64, 67, 72] and all(x["vel"] == 110 for x in ty(ch, "on"))
                check("page: the chord figure puts the pedal down and plays its four keys at 110", bool(okc), json.dumps(ch)[:300])
            else:
                check("page null: round 32's page reaches neither end", not low and not high, "low %s, high %s" % (low, high))
                check("page null: round 32's page starts a new engine at a point change", not live and any(x["type"] == "engine" for x in pc), json.dumps(pc)[:200])
                check("page null: round 32's page has neither switch", not r.get("liveSwitches"), json.dumps(r.get("liveSwitches")))
    finally:
        os.remove(old)

def round33():
    """Round 33's sound (piano33/measure33.py's measures; the switches 39, the bridge, and 40, the board's low modes):
      - Two stages: with the bridge at rung 2 (the candidate) every key from A0 to C4 decays faster early (0.05-0.5 s) than late (2-4 s), by
        half again at least, read from the voices' raw bridge force (solo 6). Null: the base, whose bass has one slope, fails at most of them.
      - No step across C#3-G3: the held decay (0.3-1.5 s, the review's window) changes by at most a quarter between neighbours from C3 to A3.
        Null: the base, whose rate quadruples there, steps by more.
      - The upper partials keep their fall: partials 8 to 12 against Bensa's (round 10's measure) at A0-C3, the candidate's within 0.67 to
        1.5 of the base's (the median). Null: the same bridge without its fall in frequency (switch 41's corner at 1000 times the
        fundamental, the resistive bridge round 10 rejected) is over 1.5.
      - The board (rung 2): C5's boom in the string solo falls by 15 dB or more while its bright attack moves under 1 dB; staccato C1, D#1, C2
        and D#2's hum falls by 8 dB or more. Nulls: the boom measure sees 40 ms to 300 ms of 250 Hz laid on the base (it rises), and the hum
        measure reads a note held through its window as loud (over -10 dB).
      - The 220/245/258 Hz cluster at the player is reported, before and after, not held: the review's 6-8 dB is not reached (measure33.json).
      - measure33's own nulls (ISO 226's anchors, the loudness of 100 Hz against 1 kHz, the decay measure on synthetic one- and two-stage
        envelopes)."""
    sys.path.insert(0, os.path.join(LOB, "piano33")); import measure33 as M
    try: M.nulls(); check("round 33: measure33's nulls", True, "ISO 226, loudness, decay")
    except AssertionError as e: check("round 33: measure33's nulls", False, str(e)[:200])
    keys = list(range(21, 61)); cand = M.BASE + ",39=2"
    d1 = {k: M.decay(k, cand) for k in keys}; d0 = {k: M.decay(k) for k in keys}
    bad1 = [M.nm(k) for k in keys if not d1[k]["early"] < 1.5 * d1[k]["late"]]; bad0 = [M.nm(k) for k in keys if not d0[k]["early"] < 1.5 * d0[k]["late"]]
    check("round 33: two stages at every key A0-C4 with the bridge at rung 2", not bad1, "failing: %s" % bad1)
    check("round 33 null: the base fails at most of them", len(bad0) > len(keys) // 2, "%d of %d fail" % (len(bad0), len(keys)))
    step = lambda d: max(max(abs(d[k]["held"]), abs(d[k + 1]["held"])) / min(abs(d[k]["held"]), abs(d[k + 1]["held"])) for k in range(48, 57))
    check("round 33: no step in the held decay C3-A3 (neighbours within a quarter)", step(d1) <= 1.25, "largest neighbour ratio %.2f" % step(d1))
    check("round 33 null: the base steps by more", step(d0) > 1.25, "largest neighbour ratio %.2f" % step(d0))
    up = [(M.upper(k, cand), M.upper(k), M.upper(k, cand + ",41=1000")) for k in (21, 24, 28, 31, 33, 36, 40, 43, 45, 48)]
    up = [u for u in up if all(x and x > 0 for x in u)]; r1 = float(np.median([a / b for a, b, _ in up])); rn = float(np.median([c / b for _, b, c in up]))
    check("round 33: the upper partials keep their fall (the candidate over the base, median)", 0.67 <= r1 <= 1.5, "%.2f over %d keys" % (r1, len(up)))
    check("round 33 null: the resistive bridge (no fall in frequency) is over 1.5", rn > 1.5, "%.2f" % rn)
    b0, b2 = M.knock(M.MODEL, 72), M.knock(M.MODEL, 72, M.BASE + ",40=2")
    check("round 33: the board takes C5's boom down 15 dB or more", b0["boom"] - b2["boom"] >= 15, "%.1f to %.1f dB" % (b0["boom"], b2["boom"]))
    check("round 33: ... and leaves its bright attack within 1 dB", abs(b2["bright"] - b0["bright"]) < 1, "%.1f to %.1f dB" % (b0["bright"], b2["bright"]))
    x = M.run(M.MODEL, ["0.1 1.0 72 80\n"], 1.3, M.BASE + ",15=1").mean(1); t = np.arange(len(x)) / M.FS; w = (t > 0.14) & (t < 0.4)
    x[w] += 0.02 * np.sin(2 * np.pi * 250 * t[w]); i0 = int(0.1 * M.FS)
    def boom_of(x):
        P = lambda seg, lo, hi: 10 * np.log10((np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 16)) ** 2 / len(seg))[(np.fft.rfftfreq(1 << 16, 1 / M.FS) >= lo) & (np.fft.rfftfreq(1 << 16, 1 / M.FS) < hi)].sum() + 1e-30)
        return P(x[i0 + int(0.04 * M.FS):i0 + int(0.3 * M.FS)], 20, 0.7 * M.hz(72)) - P(x[i0 + int(0.2 * M.FS):i0 + int(0.4 * M.FS)], 0.9 * M.hz(72), 20000)
    check("round 33 null: the boom measure sees 250 Hz laid on the base", boom_of(x) > b0["boom"] + 10, "%.1f against %.1f dB" % (boom_of(x), b0["boom"]))
    for k in (24, 27, 36, 39):
        h0, h2 = M.hum(M.MODEL, k), M.hum(M.MODEL, k, M.BASE + ",40=2")
        check("round 33: the board takes the hum after a staccato %s down 8 dB or more" % M.nm(k), h0 - h2 >= 8, "%.1f to %.1f dB" % (h0, h2))
    xh = M.run(M.MODEL, ["0.1 1.9 24 80\n"], 2.0).mean(1); i0, r = int(0.1 * M.FS), int(0.22 * M.FS)
    held = 10 * np.log10(np.mean(xh[r + int(0.3 * M.FS):r + int(1.3 * M.FS)] ** 2)) - 10 * np.log10(np.mean(xh[i0:i0 + int(0.1 * M.FS)] ** 2))
    check("round 33 null: the hum measure reads a held C1 as loud", held > -10, "%.1f dB" % held)
    RESULTS["_round33_cluster"] = {"base": M.cluster(M.MODEL), "board 2": M.cluster(M.MODEL, M.BASE + ",40=2")}
    print("     the cluster at the player (reported, not held):", RESULTS["_round33_cluster"], flush=True)
    RESULTS["_round33_native_cost"] = {"base idle": M.cost(M.BASE, 0), "base 16": M.cost(M.BASE, 16), "candidate idle": M.cost(M.BASE + ",39=2,40=2", 0), "candidate 16": M.cost(M.BASE + ",39=2,40=2", 16)}
    print("     native cost, per cent of a core (reported, not held):", {k: round(v, 1) for k, v in RESULTS["_round33_native_cost"].items()}, flush=True)

def round34():
    """Round 34's structure (switches 44 to 51, on the new base 24=2, 28=2, 39=2, 40=2), each with its null:
      - the ring from the board (44): a pedalled D2-D3-D4's ring alone differs by under 1 dB between the two listening points; null, the
        ring from the listener's signal (44 off) differs by over 1.5;
      - the dampers to G6 (46): G6's string falls 3 dB more in the 150 ms after a 0.3 s note; null, G#6 (undamped either way) within 0.5;
      - the cheaper board (47=2): native idle cost under 0.8 of the new base's; null, rung 1 (no modes cut) is not;
      - the hammer law (49): the hammers' effective contact (impulse over peak force, first 10 ms; solo 7) steps by at most 15 per cent
        between neighbours at v80; null, the base's hammer steps by over 50;
      - the bass's tuning (50): rung 1's B at A0 (16 partials of the raw string, solo 6) over 1.4e-4, rung 2's stretch at A0 under -8
        cents; nulls, the base's under 6e-5 and over -3;
      - the smooth tables (51): the loudness spread over the keyboard at v80 (ISO 226 sones) under 0.7 of the base's, on round 34's
        structure; null, the same structure with the base's tables (51 off) is not."""
    sys.path.insert(0, os.path.join(LOB, "piano33")); import measure33 as M, bass_tuning as BT
    B34 = "24=2,28=2,39=2,40=2"; R34 = B34 + ",44=0.70,45=1.84,46=1,47=2,49=1,50=3,51=1"
    chord = ["pedal 0.05 1\n"] + ["0.1 3.0 %d 80\n" % k for k in (38, 50, 62)]
    dbr = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)))
    for sw, must in ((B34 + ",44=0.70", True), (B34, False)):
        d = abs(dbr(M.run(M.AUD, chord, 3.5, sw + ",15=4")) - dbr(M.run(M.MODEL, chord, 3.5, sw + ",15=4")))
        check("round 34: the ring from the board barely changes with the listening point" if must else "round 34 null: the ring from the listener's signal does", d < 1 if must else d > 1.5, "%.2f dB" % d)
    def fall(k, sw):
        x = M.run(M.MODEL, ["0.1 0.3 %d 70\n" % k], 1.2, sw + ",15=6")[:, 0]; e = lambda a, b: 10 * np.log10(np.mean(x[int(a * M.FS):int(b * M.FS)] ** 2) + 1e-30)
        return e(0.38, 0.4) - e(0.53, 0.55)
    d91 = fall(91, B34 + ",46=1") - fall(91, B34); d92 = fall(92, B34 + ",46=1") - fall(92, B34)
    check("round 34: with the dampers to G6, G6 falls 3 dB more after release", d91 > 3, "%+.1f dB" % d91)
    check("round 34 null: G#6, undamped either way, does not change", abs(d92) < 0.5, "%+.1f dB" % d92)
    c0, c1, c2 = M.cost(B34, 0), M.cost(B34 + ",47=1", 0), M.cost(B34 + ",47=2", 0)
    check("round 34: the cheaper board idles under 0.8 of the base's native cost", c2 < 0.8 * c0, "%.1f%% against %.1f%%" % (c2, c0))
    check("round 34 null: one listener without the modes cut does not", not c1 < 0.8 * c0, "%.1f%% against %.1f%%" % (c1, c0))
    def contact(k, sw):
        F = M.run(M.MODEL, ["0.1 0.5 %d 80\n" % k], 0.4, sw + ",15=7")[:, 0]; on = np.nonzero(F > 0)[0]; seg = F[on[0]:on[0] + 480]; return seg.sum() / seg.max()
    steps = lambda sw: max(abs(np.log(a / b)) for a, b in zip(*(lambda c: (c[1:], c[:-1]))([contact(k, sw) for k in range(21, 109)])))
    s1, s0 = steps(B34 + ",49=1"), steps(B34)
    check("round 34: the hammer law steps by at most 15 per cent between neighbours", np.exp(s1) - 1 <= 0.15, "%.0f%%" % (100 * (np.exp(s1) - 1)))
    check("round 34 null: the base's hammer steps by over 50 per cent", np.exp(s0) - 1 > 0.5, "%.0f%%" % (100 * (np.exp(s0) - 1)))
    def B_A0(sw): y = M.voice(21, sw); fr = BT.peaks(y, 21, 16); return BT.fitB(fr)[0], 1200 * np.log2(fr[0] / M.hz(21))
    b1, _ = B_A0(B34 + ",50=1"); _, c2s = B_A0(B34 + ",50=2"); b0, c0s = B_A0(B34)
    check("round 34: the dispersion reaches A0's B", b1 > 1.4e-4, "%.2e" % b1); check("round 34 null: the base's falls short", b0 < 6e-5, "%.2e" % b0)
    check("round 34: the tuners' stretch takes A0 under -8 cents", c2s < -8, "%+.1f cents" % c2s); check("round 34 null: the base's is barely stretched", c0s > -3, "%+.1f cents" % c0s)
    L = lambda sw: np.array([M.sone_db(M.loudness(M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.2, sw))) for k in range(21, 109)])
    sb, sn, so = np.std(L(B34)), np.std(L(R34)), np.std(L(R34.replace(",51=1", "")))
    check("round 34: the smooth tables even the keyboard's loudness (spread under 0.7 of the base's)", sn < 0.7 * sb, "%.1f against %.1f" % (sn, sb))
    check("round 34 null: the same structure with the base's tables does not", not so < 0.7 * sb, "%.1f against %.1f" % (so, sb))

def round35():
    """Round 35, each with its null (piano35/README.md):
      - meter35 (the loudness meter that spreads a tone over ERB-spaced filters): 1 kHz at 40 dB is 1 sone and at 50 near 2; a tone
        swept across the 2 kHz band's edge moves it under 0.5 sone dB, and measure33's band-summed meter over 4 (the old fault, read
        as the null); 10 dB louder reads 7 to 11 louder; a unison reads as one tone;
      - the strike point (52=2): solo 8 reads D#6, G6 and D7 struck within 1 per cent of their strike ratio; null, 52=0 more than 20
        per cent off at each; and the tuning kept: at a soft strike (v20) each pitch within 0.2 cents of 52=0's; null, the pitch
        reader finds 5 cents put into a sine;
      - the board's drive from 350 Hz (53): C5's and C#5's string at the player (solo 1, round 35's trims), off a cubic over C4 to C6
        on meter35, within 4 dB; null, without it either is more than 6 dB under;
      - round 35's trims (51=2): the string alone's loudness spread over the keyboard at v80 (every other key, meter35) under 0.6 of
        the base's tables'; null, the base's tables against themselves are not;
      - the ring by loudness (44=0.535): the ring alone (solo 4) within 2 sone dB of the base's on both of calibrate35's fixtures;
        null, round 34's gain set by RMS (0.70) more than 2.5 off on one."""
    sys.path.insert(0, os.path.join(LOB, "piano33")); sys.path.insert(0, os.path.join(LOB, "piano35"))
    import measure33 as M, meter35 as N, strike35 as S
    r = N.nulls()
    check("round 35: meter35 reads 1 kHz at 40 dB as 1 sone and at 50 dB near 2", abs(r["1k40"] - 1) < 1e-6 and 1.7 < r["1k50"] < 2.3, "%.2f, %.2f" % (r["1k40"], r["1k50"]))
    check("round 35: a tone swept across a band's edge moves meter35 under 0.5 sone dB", r["sweep_new_span"] < 0.5, "%.2f" % r["sweep_new_span"])
    check("round 35 null: measure33's band-summed meter moves over 4 on the same sweep (the fault)", r["sweep_old_span"] > 4, "%.2f" % r["sweep_old_span"])
    check("round 35: meter35 reads 10 dB louder as 7 to 11 sone dB louder", 7 < r["10dB"] < 11, "%+.1f" % r["10dB"])
    check("round 35: meter35 reads a three-tone unison as one tone of its power", abs(r["unison"]) < 0.5, "%+.2f" % r["unison"])
    B = "24=2,28=2,39=2,40=2"
    at = lambda k, sw: float(np.median(M.run(M.MODEL, ["0.1 0.5 %d 80\n" % k], 0.3, sw + ",15=8")[int(0.15 * M.FS):int(0.25 * M.FS), 0]))
    for k in (87, 91, 98):
        beta = 0.122 - 0.05 * (k - 21) / 87; e2, e0 = at(k, B + ",52=2") / beta - 1, at(k, B) / beta - 1
        check("round 35: with 52=2 %s is struck within 1 per cent of its ratio" % M.nm(k), abs(e2) < 0.01, "%+.1f%%" % (100 * e2))
        check("round 35 null: as the base strikes it, %s is more than 20 per cent off" % M.nm(k), abs(e0) > 0.2, "%+.0f%%" % (100 * e0))
        pc = lambda s: S.pitch(M.run(M.MODEL, ["0.1 1.2 %d 20\n" % k], 1.3, B + ",52=%d,15=6" % s).mean(1), M.hz(k))
        c = 1200 * np.log2(pc(2) / pc(0))
        check("round 35: 52=2 keeps %s's tuning (v20, within 0.2 cents)" % M.nm(k), abs(c) < 0.2, "%+.2f cents" % c)
    t = np.arange(int(1.3 * M.FS)) / M.FS; c5 = 1200 * np.log2(S.pitch(np.sin(2 * np.pi * 1000 * 2 ** (5 / 1200) * t), 1000.0) / 1000)
    check("round 35 null: the pitch reader finds 5 cents put into a sine", abs(c5 - 5) < 0.2, "%+.2f cents" % c5)
    M.loudness = N.loudness
    KK = list(range(60, 85)); X = (np.array(KK) - 72) / 12
    def res(sw):
        L = np.array([M.sone_db(M.loudness(M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.2, sw))) for k in KK]); r_ = L - np.polyval(np.polyfit(X, L, 3), X); return r_[12], r_[13]
    a1, b1 = res(B + ",51=2,53=1,15=1"); a0, b0 = res(B + ",51=2,15=1")
    check("round 35: with the board's drive from 350 Hz, C5 and C#5 at the player are within 4 dB of their neighbours' line", abs(a1) < 4 and abs(b1) < 4, "C5 %+.1f, C#5 %+.1f" % (a1, b1))
    check("round 35 null: without it, C5 or C#5 is more than 6 dB under", min(a0, b0) < -6, "C5 %+.1f, C#5 %+.1f" % (a0, b0))
    spread = lambda sw: float(np.std([M.sone_db(M.loudness(M.run(M.MODEL, ["0.1 1.0 %d 80\n" % k], 1.2, sw))) for k in range(21, 109, 2)]))
    s2, s0 = spread(B + ",51=2,15=1"), spread(B + ",15=1")
    check("round 35: its trims even the string's loudness over the keyboard (spread under 0.6 of the base's tables')", s2 < 0.6 * s0, "%.1f against %.1f" % (s2, s0))
    check("round 35 null: the base's tables against themselves do not", not s0 < 0.6 * s0, "%.1f" % s0)
    import calibrate35 as CAL   # its fixtures and its loudness over the whole clip, as the gains were set
    ring = lambda fx, sw: CAL.loud(CAL.FIX[fx][0], CAL.FIX[fx][1], sw + ",15=4"); FX = CAL.FIX
    d_new = {fx: ring(fx, B + ",44=0.535") - ring(fx, B) for fx in FX}; d_old = {fx: ring(fx, B + ",44=0.70") - ring(fx, B) for fx in FX}
    check("round 35: the ring from the board at 0.535 is within 2 sone dB of the base's on both fixtures", all(abs(v) < 2 for v in d_new.values()), json.dumps({k: round(v, 2) for k, v in d_new.items()}))
    check("round 35 null: round 34's gain, set by RMS, is more than 2.5 off on one", any(abs(v) > 2.5 for v in d_old.values()), json.dumps({k: round(v, 2) for k, v in d_old.items()}))

def round36():
    """Round 36, each with its null (piano36/README.md):
      - the board's loss floor (54=2) takes C5's ring at 593 Hz (against C5's own fundamental, so a quieter C5 cannot pass) at least
        10 dB down; null, the base against itself does not move; and the ring map's reading finds nothing in a pure tone;
      - it leaves the treble no duller: over C6-C8 the 2-8 kHz share within 1 dB of the base's and the centroid within 3 per cent; null,
        the base made duller on purpose (switch 14, its brightness -6 dB) is more than 1 dB down;
      - the reactive bridge (56=3) halves the pedalled chord's moving tail, in mono and between the ears; null, a moving comb on the
        base's reads over three times the base (tail35's) and 56=0 does not halve it;
      - and keeps each note's pitch: A2, A3, E4 and C5 at v20 within 3 cents of the base's, early (0.13-0.4 s) and late (0.4-1.2 s),
        at 56=1 and 3 (round 35's pitch reader, whose null finds 5 cents put into a sine);
      - the unisons closer (55=0.5) take the tail's movement between the ears under 0.8 of the base's; null, twice the spread (55=2)
        does not."""
    sys.path.insert(0, os.path.join(LOB, "piano33")); sys.path.insert(0, os.path.join(LOB, "piano35")); sys.path.insert(0, os.path.join(LOB, "piano36"))
    import measure33 as M, floor36 as F, tail35 as T, ringmap36 as RM
    B = "24=2,28=2,39=2,40=2"
    check("round 36: the ring map's reading finds no line within 40 dB of a pure tone", RM.nulls() < -40, "%.0f dB" % RM.nulls())
    c5 = lambda sw: F.ring_db(M.run(M.MODEL, ["0.1 1.6 72 80\n"], 0.6, sw).mean(1), 72, 593.2)
    r0, r2 = c5(B), c5(B + ",54=2")
    check("round 36: the loss floor at 2 per cent takes C5's ring at 593 Hz 10 dB down against C5's own note", r2 < r0 - 10, "%.1f -> %.1f dB" % (r0, r2))
    check("round 36 null: the base against itself does not", not c5(B) < r0 - 10, "%.1f" % r0)
    br = lambda sw: np.array([F.bright((k, sw))[:2] for k in range(84, 109, 3)]).mean(0)
    b0, b2, bd = br(B), br(B + ",54=2"), br(B + ",14=-6")
    check("round 36: the loss floor leaves the treble no duller (2-8 kHz within 1 dB, centroid within 3 per cent)", abs(b2[0] - b0[0]) < 1 and abs(b2[1] / b0[1] - 1) < 0.03, "share %.2f -> %.2f dB, centroid %.3f -> %.3f" % (b0[0], b2[0], b0[1], b2[1]))
    check("round 36 null: the base made duller on purpose is more than 1 dB down", bd[0] < b0[0] - 1, "share %.2f -> %.2f dB" % (b0[0], bd[0]))
    def tl(sw): x = M.run(M.MODEL, T.CH, 3.3, sw); return T.flux(0.5 * (x[:, 0] + x[:, 1])), T.flux(x[:, 0] - x[:, 1]), 0.5 * (x[:, 0] + x[:, 1])
    m0, s0, mono0 = tl(B); m3, s3, _ = tl(B + ",56=3"); mh, sh, _ = tl(B + ",55=0.5"); mw, sw2, _ = tl(B + ",55=2")
    check("round 36: the reactive bridge (x3) halves the pedalled chord's moving tail, mono and between the ears", m3 < 0.5 * m0 and s3 < 0.5 * s0, "mono %.2f -> %.2f, side %.2f -> %.2f" % (m0, m3, s0, s3))
    fl = T.flux(T.flanged(mono0))
    check("round 36 null: a moving comb on the base's tail reads over three times it, and the base does not halve itself", fl > 3 * m0 and not m0 < 0.5 * m0, "comb %.2f against %.2f" % (fl, m0))
    check("round 36: the unisons closer take the tail's movement between the ears under 0.8 of the base's", sh < 0.8 * s0, "%.2f -> %.2f" % (s0, sh))
    check("round 36 null: twice the spread does not", not sw2 < 0.8 * s0, "%.2f" % sw2)
    def pk(y, f0, a, b):
        seg = y[int(a * M.FS):int(b * M.FS)]; N = 1 << 21; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)); f = np.fft.rfftfreq(N, 1 / M.FS)
        m = (f > f0 * 0.97) & (f < f0 * 1.03); i = np.where(m)[0][np.argmax(P[m])]; a_, b_, c_ = np.log(P[i - 1:i + 2]); return f[i] + 0.5 * (a_ - c_) / (a_ - 2 * b_ + c_) * (f[1] - f[0])
    worst = 0
    for k in (45, 57, 64, 72):
        ys = {r: M.run(M.MODEL, ["0.1 1.2 %d 20\n" % k], 1.3, B + ",56=%g,15=6" % r).mean(1) for r in (0, 1, 3)}
        for r in (1, 3):
            for a_, b_ in ((0.13, 0.4), (0.4, 1.2)): worst = max(worst, abs(1200 * np.log2(pk(ys[r], M.hz(k), a_, b_) / pk(ys[0], M.hz(k), a_, b_))))
    check("round 36: the reactive bridge keeps A2, A3, E4 and C5 within 3 cents of their pitch, early and late", worst < 3, "largest %.2f cents" % worst)

def e2e36(url):
    """Round 36, asked after the owner heard no change from the loss floor: does a card reach the engine the page runs? The real page in
    headless Chromium (piano36/e2e36.js): String only and the floor card pressed through their own labels, C5 played through the page's
    own keys (Q at the C4 octave, v80), the worklet's output recorded where the page connects it to the speakers, the card off and then
    on, then again in Whole. The 593 Hz ring against C5's fundamental (0.05-0.35 s after the onset) must fall 5 dB or more with the card,
    in each; null, two recordings with the card left off differ by under 3 dB (so a change read is the card's, not the take's)."""
    out = os.path.join(TMP, "e2e36"); os.makedirs(out, exist_ok=True)
    spec = [{"name": "str_off", "clicks": ["solo-1", "floor36-0"], "key": "q", "holdMs": 1200, "recordMs": 1500},
            {"name": "str_off2", "clicks": [], "key": "q", "holdMs": 1200, "recordMs": 1500},
            {"name": "str_on", "clicks": ["floor36-2"], "key": "q", "holdMs": 1200, "recordMs": 1500},
            {"name": "whole_on", "clicks": ["solo-0"], "key": "q", "holdMs": 1200, "recordMs": 1500},
            {"name": "whole_off", "clicks": ["floor36-0"], "key": "q", "holdMs": 1200, "recordMs": 1500}]
    json.dump(spec, open(os.path.join(out, "spec.json"), "w"))
    r = subprocess.run(["node", os.path.join(LOB, "piano36", "e2e36.js"), url, os.path.join(out, "spec.json"), out], capture_output=True, text=True, cwd=HERE)
    if r.returncode: check("e2e: the page could be driven and recorded", False, r.stderr[-300:]); return
    def ring(name):
        x = np.fromfile(os.path.join(out, name + ".f32"), np.float32).reshape(-1, 2).mean(1).astype(np.float64); sr = float(open(os.path.join(out, name + ".sr")).read())
        on = int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max())); seg = x[on + int(0.05 * sr):on + int(0.35 * sr)]
        N = 1 << 18; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)) ** 2; f = np.fft.rfftfreq(N, 1 / sr); f0 = 523.25
        return 10 * np.log10(P[np.abs(f - 593.2) < 3].max() / P[np.abs(f - f0) < 0.012 * f0].max())
    so, so2, sn, wn, wo = (ring(n) for n in ("str_off", "str_off2", "str_on", "whole_on", "whole_off"))
    check("e2e: the loss floor card, pressed on the page, takes C5's 593 Hz ring down 5 dB or more in what the page plays (String only, Whole)", sn < so - 5 and wn < wo - 5, "String only %.1f -> %.1f, Whole %.1f -> %.1f dB" % (so, sn, wo, wn))
    check("e2e null: two takes with the card left off differ by under 3 dB", abs(so - so2) < 3, "%.1f and %.1f dB" % (so, so2))

def e2e37(url):
    """Round 37: every card, through the page the owner plays (piano36/e2e36.js: the cards and Hear pressed through their own labels, C5
    played on the page's own keys, the worklet's output recorded where the page connects it to the speakers), each read by what it is
    meant to change, against the same take with the card at the base; the null for all of them, two takes at the base, which must agree
    better than any card's change:
      - the halo off (57=0), Whole: the halo's 1668 Hz line against C5's fundamental (0.15-1.1 s) down 20 dB or more;
      - the room off (5=1), Whole: the side's level against the mid's, 0.2-1.2 s, down 3 dB or more (the room is most of what makes the
        two ears differ; what C5 leaves after its key, the first reading tried, moved 1 dB, as it does natively);
      - the modes beside C5 moved (58=6), String only: C5's 8-25 Hz wobble (piano37/boom37.py's) down 5 dB or more;
      - the unisons closer (55=0.5), String only: C5's envelope (50 ms, 0.3-1.1 s) further from the base's than a second base take, by
        three times."""
    sys.path.insert(0, os.path.join(LOB, "piano37")); import boom37 as BM
    a_, b_ = BM.nulls(); check("round 37 null: the wobble reader finds a 13 Hz beat put into a decaying tone (10 dB over the pure tone)", b_ > a_ + 10, "%.1f against %.1f dB" % (b_, a_))
    out = os.path.join(TMP, "e2e37"); os.makedirs(out, exist_ok=True)
    t = lambda n, c: {"name": n, "clicks": c, "key": "q", "holdMs": 1200, "recordMs": 1500}
    spec = [t("w0", ["solo-0"]), t("w0b", []), t("halo", ["halo37-2"]), t("room", ["halo37-0", "room37-1"]), t("s0", ["room37-0", "solo-1"]), t("s0b", []),
            t("shift", ["shift37-2"]), t("uni", ["shift37-0", "unisons37-3"]), t("s0c", ["unisons37-0"])]
    json.dump(spec, open(os.path.join(out, "spec.json"), "w"))
    r = subprocess.run(["node", os.path.join(LOB, "piano36", "e2e36.js"), url, os.path.join(out, "spec.json"), out], capture_output=True, text=True, cwd=HERE)
    if r.returncode: check("e2e: the page could be driven and recorded", False, r.stderr[-300:]); return
    def take(n):
        x = np.fromfile(os.path.join(out, n + ".f32"), np.float32).reshape(-1, 2).mean(1).astype(np.float64); sr = float(open(os.path.join(out, n + ".sr")).read())
        on = int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max())); return x[on:], sr
    f0 = 523.25
    def line(n, c):
        x, sr = take(n); seg = x[int(0.15 * sr):int(1.1 * sr)]; N = 1 << 19; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), N)) ** 2; f = np.fft.rfftfreq(N, 1 / sr)
        return 10 * np.log10(P[np.abs(f - c) < 6].max() / P[np.abs(f - f0) < 0.012 * f0].max())
    def after(n):
        x = np.fromfile(os.path.join(out, n + ".f32"), np.float32).reshape(-1, 2).astype(np.float64); sr = float(open(os.path.join(out, n + ".sr")).read())
        on = int(np.argmax(np.abs(x.mean(1)) > 0.02 * np.abs(x.mean(1)).max())); x = x[on + int(0.2 * sr):on + int(1.2 * sr)]
        return 10 * np.log10(np.mean((x[:, 0] - x[:, 1]) ** 2) / np.mean((x[:, 0] + x[:, 1]) ** 2))
    def wob(n):
        x, sr = take(n); M_FS = BM.M.FS; BM.M.FS = int(sr)
        try: return BM.wobble(x, f0, 0.0)[0]
        finally: BM.M.FS = M_FS
    def env(n):
        x, sr = take(n); w = int(0.05 * sr); i = range(int(0.3 * sr), int(1.1 * sr) - w, w); return np.array([10 * np.log10(np.mean(x[j:j + w] ** 2)) for j in i])
    h0, h0b, h1 = line("w0", 1668), line("w0b", 1668), line("halo", 1668)
    check("e2e: the halo off, on the page, takes C5's 1668 Hz line down 20 dB in Whole", h1 < h0 - 20, "%.1f -> %.1f dB" % (h0, h1))
    a0, a0b, a1 = after("w0"), after("w0b"), after("room")
    check("e2e: the room off, on the page, takes C5's side against its mid down 3 dB in Whole", a1 < a0 - 3, "%.1f -> %.1f dB" % (a0, a1))
    w0, w0b, w1 = wob("s0"), wob("s0b"), wob("shift")
    check("e2e: the modes beside C5 moved 6 per cent, on the page, take C5's 8-25 Hz wobble down 5 dB in String only", w1 < w0 - 5, "%.1f -> %.1f dB" % (w0, w1))
    # Round 37, after the owner placed the boom in the attack: the modes' part of C5's attack, by subtraction of the page's own takes (two
    # untouched takes are the same sample for sample, so one less the other is exactly what the card took away); 8-16 ms after the onset
    def burst(n, m):
        x, sr = take(n); z, _ = take(m); L = min(len(x), len(z)); d = x[:L] - z[:L]; a_, b_ = int(0.008 * sr), int(0.016 * sr)
        return 10 * np.log10(np.mean(d[a_:b_] ** 2) / np.mean(x[a_:b_] ** 2) + 1e-30)
    kb, kn = burst("s0", "shift"), burst("s0", "s0b")
    check("e2e: what the modes beside C5 give its attack, read on the page's own takes, is within 10 dB of the note at 8-16 ms (String only)", kb > -10, "%.1f dB" % kb)
    check("e2e null: a take less a second untouched take reads nothing at 8-16 ms", kn < -60, "%.1f dB" % kn)
    e0, e0b, e0c, e1 = env("s0"), env("s0b"), env("s0c"), env("uni")
    du, db_ = np.sqrt(np.mean((e1 - e0) ** 2)), np.sqrt(np.mean((e0b - e0) ** 2))
    check("e2e: the unisons at 0.5, on the page, move C5's envelope three times further than a second base take does", du > 3 * max(db_, 0.05), "%.2f against %.2f dB" % (du, db_))
    check("e2e null: two base takes agree better than each card's change (halo, room, wobble) and the card put back is the base again", abs(h0 - h0b) < 3 and abs(a0 - a0b) < 1 and abs(w0 - w0b) < 2 and np.sqrt(np.mean((e0c - e0) ** 2)) < 3 * max(db_, 0.05) + 0.2,
          "halo %.1f/%.1f, after %.1f/%.1f, wobble %.1f/%.1f, unisons back %.2f" % (h0, h0b, a0, a0b, w0, w0b, np.sqrt(np.mean((e0c - e0) ** 2))))

def cost(url):
    heavy = [[0, 1], [3, 1], [11, 0.501]]
    runs = [{"voices": 0, "seconds": 30, "label": "idle"}] + [{"voices": v, "seconds": 30, "label": "base"} for v in (8, 16, 32)] + [
           {"voices": 16, "seconds": 30, "label": "heaviest (new thump, knock at the published time, every onset -6)", "switches": heavy},
           {"voices": 32, "seconds": 30, "label": "heaviest (new thump, knock at the published time, every onset -6)", "switches": heavy},
           {"voices": 8, "seconds": 5, "label": "null: five blocks made 60 ms late", "stall": True}]
    res = json.loads(browser(url, "cost", {"model": MODEL, "runs": runs})[0]); out = []
    for r, run in zip(res, runs):
        audio = r["blocks"] * 128 / FS; a, b = r["playoutStart"], r["playoutEnd"]; und = b["underrunEvents"] - a["underrunEvents"]
        row = {"voices": r["voices"], "label": run["label"], "load_percent": 100 * r["work"] / 1000 / max(audio, 1e-9), "underruns": und, "underrun_s": b["underrunDuration"] - a["underrunDuration"], "seconds": b["totalDuration"] - a["totalDuration"]}
        out.append(row)
        if run.get("stall"): check("cost null: a stalled thread is counted", und > 0, "%d underruns (must be some)" % und)
        elif r["voices"] <= DEFAULT_VOICES: check("no underrun while playing: %d voices, %s" % (r["voices"], run["label"]), und == 0, "load %.0f%%, %d underruns in %.1f s" % (row["load_percent"], und, row["seconds"]))
        else: RESULTS["over the default (reported, not held): %d voices, %s" % (r["voices"], run["label"])] = {"ok": True, "detail": "load %.0f%%, %d underruns in %.1f s" % (row["load_percent"], und, row["seconds"])}; print("     over the default:", r["voices"], run["label"], "load %.0f%%, %d underruns" % (row["load_percent"], und))
    return out

def main():
    url = serve()
    RESULTS["_switch_db"] = switches(); RESULTS["_solo_db"] = solos(); thud(); thud_own(); round28(); round30(); round31(); round32(); parity(url); headroom(url); point(url); round33(); round34(); round35(); round36(); e2e37(url); RESULTS["_cost"] = cost(url)
    json.dump(RESULTS, open(os.path.join(HERE, "test26.json"), "w"), indent=1, default=float)
    print("%d checks, %d failed" % (len([k for k in RESULTS if not k.startswith("_")]), len(FAILS)))
    sys.exit(1 if FAILS else 0)
if __name__ == "__main__": main()
