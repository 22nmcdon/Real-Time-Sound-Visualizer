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
  5. The cost in Chromium: the worklet in a running AudioContext at 8, 16 and 32 voices, the keys struck again and again under the pedal for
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
            jobs.append({"name": "%s-%s" % (name, pt), "model": model, "seconds": secs, "sequence": [["note", *x] for x in n] + [["pedal", 0, t, v] for _, t, v in p]})
    n, p, secs = SEQ["mid"]; jobs.append({"name": "null-player", "model": MODEL, "seconds": secs, "switches": [[4, 1]], "sequence": [["note", *x] for x in n]})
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
    for what, text in (("the crossfaded hammer is the page's base", 'by G6. From the next note.", d:2,'), ("the averaged points are on the page", '"playerA10"'),
                       ("the trill A#6-B6 is on the page", 'value="94,95"'), ("the trill B6-C7 is on the page", 'value="95,96"'), ("the room's seed is on the page", 'id:25,')):
        check(what, text in page, "found" if text in page else "missing")
    check("page check's null: an option the page lacks reads as missing", 'value="95,97"' not in page, "a B6-C#7 trill is not there")
    for mic in ("playerA5", "playerA10", "audA5", "audA10"):
        a = np.loadtxt(os.path.join(LOB, "piano30", "tables", "mic_%s.txt" % mic)); b = np.loadtxt(os.path.join(LOB, "piano25", "tables", "mic_%sR.txt" % mic[:-2 if mic.endswith("10") else -1].rstrip("A")))
        check("averaged table %s is not its point's own" % mic, np.abs(a - b).max() > 0, "largest difference %.3g" % np.abs(a - b).max())
    # round 30's sweep (piano30/sweep30.py's flags30.json): the four known keys flag at the player, and with the paths taken an octave
    # away (each key judged by another key's board and room) none of them does; C6's splice flags on the hammer as it was and not crossfaded
    F = json.load(open(os.path.join(LOB, "piano30", "flags30.json"))); ck = F["check"]
    for k in ("C5", "C#5", "D5", "B6"): check("sweep flags %s at the player" % k, bool(ck["known_flag_at_player"][k]), json.dumps(ck["known_flag_at_player"][k]))
    check("sweep's null: with the paths an octave away the four do not flag", not any(ck["null_paths_an_octave_away"].values()), json.dumps(ck["null_paths_an_octave_away"]))
    check("sweep flags the C6 splice on the hammer as it was, not crossfaded", "C6" in ck["splice_contact_flags_as_is"] and not ck["splice_contact_flags_crossfaded"], "as is %s, crossfaded %s" % (ck["splice_contact_flags_as_is"], ck["splice_contact_flags_crossfaded"]))
    check("the flagged keys are in the trill player", page.count("(flagged)</option>") == len(F["points"]["player"]["flagged"]), "%d options for %d keys" % (page.count("(flagged)</option>"), len(F["points"]["player"]["flagged"])))
    # the page's script parses (round 30 found a comment that had swallowed the end of a function); its null, the script cut short
    import re
    js = re.findall(r"<script[^>]*>(.*?)</script>", page, flags=re.S)[-1]
    def parses(src):
        f = os.path.join(TMP, "page30.js"); open(f, "w").write(src); return subprocess.run(["node", "--check", f], capture_output=True).returncode == 0
    check("the page's script parses", parses(js), "node --check")
    check("script check's null: the script cut short does not parse", not parses(js[:len(js) // 2]), "half of it")
    b = np.loadtxt(os.path.join(LOB, "piano25", "tables", "mic_playerR.txt"))
    check("averaged table check's null: the point's own table against itself reads as the same", np.abs(b - b).max() == 0, "largest difference %.3g" % np.abs(b - b).max())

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
    RESULTS["_switch_db"] = switches(); RESULTS["_solo_db"] = solos(); thud(); thud_own(); round28(); round30(); parity(url); RESULTS["_cost"] = cost(url)
    json.dump(RESULTS, open(os.path.join(HERE, "test26.json"), "w"), indent=1, default=float)
    print("%d checks, %d failed" % (len([k for k in RESULTS if not k.startswith("_")]), len(FAILS)))
    sys.exit(1 if FAILS else 0)
if __name__ == "__main__": main()
