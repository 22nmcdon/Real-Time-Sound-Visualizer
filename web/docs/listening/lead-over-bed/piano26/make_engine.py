"""Round 26: the study piano as a block engine, written from round 25's offline renderer by exact replacements, each asserted to match once.

    python3 web/docs/listening/lead-over-bed/piano26/make_engine.py      # engine.cpp and tables.inc, beside this file

Why a generated copy rather than a rewrite: the renderer is one long main() whose state is a few hundred locals and the lambdas that capture
them. Made a C++20 coroutine, the same body keeps every local alive between calls (they live in the coroutine's frame), and its sample loop
hands back to the caller after each block (co_yield) instead of running to the end. Everything else is the renderer's own text, so the engine
plays what round 25 plays, sample for sample - which parity.py checks against the offline renderer itself.

The changes, all marked "Round 26" in the output:
  - the tables are read from an embedded copy (tables.inc) in place of the tables folder, since a worklet has no files;
  - the notes and pedals come from the caller's queues (Ctl), appended while it plays, in place of a file read once;
  - the sample loop yields at each block's end, and writes the block into the caller's buffer;
  - the switches (Sw) are read where each acts, so each takes effect at once, or at the next note-on where the renderer sets that part up
    as a note starts (the README lists which).
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
SRC = os.path.join(LOB, "piano25", "piano25_render.cpp"); TAB = os.path.join(LOB, "piano25", "tables")
TABLES = ["vt_n5", "vt_s23", "vt_s23m", "hr_lt15", "cs_s1", "mic_playerR", "mic_audR", "lid12_params", "lid12_res", "room_studio14", "tone_t16", "tone_s23"]
s = open(SRC).read()
def rep(a, b, count=1):
    global s
    n = s.count(a); assert n == count, (n, a[:80]); s = s.replace(a, b)

# --- the head: the coroutine's machinery, the caller's queues and switches, and the tables from memory
rep('#include <chrono>\n', '''#include <chrono>
#include <coroutine>
#include <vector>
''')
rep('struct Note { double on, len; int key, vel; };\n', r'''struct Note { double on, len; int key, vel; };

// Round 26: the engine's side of the caller. A pedal event as the renderer reads them; the switches; the queues; and the block.
struct Pedal { double t; bool down; double val = 0; int kind = 0; };   // kind 0 sustain, 1 una corda, 2 sostenuto, 3 one key's damper dropped
struct Sw {
  int thump = 0;            // 0 the old (the voice under 0.7 f0), 1 the new structural bank, 2 off
  double thumpNewG = 1.30;  // the new bank's gain (round 25's ladder: 0.733 is 25 dB under the string's onset, 1.30 20, 2.31 15, 4.12 10)
  double knockG = 1;        // the keybed knock's level (1 as is, 0.282 eleven dB lower, 0 off)
  bool knockPublished = false;   // the knock's timing by Askenfelt and Jansson (round 24's kkt24), at the next note-on
  bool ringOff = false, roomOff = false, earlyOff = false, tailOff = false, duplexOff = false;
  int trims = 0;            // the loudness trims: 0 as is (vt_n5), 1 flat (each key at its seven neighbours' median), 2 smoothed (vt_s23m), 3 refitted to the smoothed voicing (vt_s23)
  int tone = 0;             // the treble voicing: 0 as is (tone_t16), 1 flat, 2 smoothed (tone_s23)
  double onsetG = 1;        // every note's first 30 ms (round 24's onset24)
  double feltK = 1, mass = 1, brightDb = 0;   // the hammer's felt stiffness and mass, scaled; brightness added to the base's shelf (dB); at the next note-on
  int solo = 0;             // 0 the whole sound, 1 the string only, 2 the thump only, 3 the knock only, 4 the ring only, 5 the room only
};
struct Ctl {
  std::string model; double fs = 44100;
  std::vector<Note> notes; std::vector<Pedal> pedals; Sw sw;
  long from = 0, until = 0; std::vector<float> out;   // the block being made: samples [from, until), interleaved stereo
};
struct Gen {
  struct promise_type {
    Gen get_return_object() { return Gen{ std::coroutine_handle<promise_type>::from_promise(*this) }; }
    std::suspend_always initial_suspend() { return {}; }
    std::suspend_always final_suspend() noexcept { return {}; }
    std::suspend_always yield_value(int) { return {}; }
    void return_void() {}
    void unhandled_exception() {}
  };
  std::coroutine_handle<promise_type> h;
};
// The tables, from memory (tables.inc, written by make_engine.py from round 25's folder): a worklet has no files.
static const std::map<std::string, std::string>& embeddedTables() {
  static const std::map<std::string, std::string> t = {
#include "tables.inc"
  };
  return t;
}
struct TableIn : std::istringstream {
  explicit TableIn(const std::string& path) {
    const auto slash = path.find_last_of('/'); const std::string name = slash == std::string::npos ? path : path.substr(slash + 1);
    const auto& t = embeddedTables(); const auto it = t.find(name);
    if (it != t.end()) str(it->second); else setstate(std::ios::badbit);
  }
};
''')
rep('int main(int argc, char** argv) {\n', '''// Round 26: the renderer's main() as a coroutine over the caller's queues (above).
Gen engineRun(Ctl* ctl) {
  int argc = 6; char** argv = nullptr; (void)argc;
  Sw& SW = ctl->sw;
''')
rep('''  const bool info = argc >= 4 && (std::string(argv[1]) == "modes" || std::string(argv[1]) == "phi" || std::string(argv[1]) == "probe" || std::string(argv[1]) == "keybottom");
  if (argc < 6 && !info) { std::fprintf(stderr, "see the head of piano5_render.cpp\\n"); return 2; }
  const std::string verb = argv[1], model = argv[2];
  const double fs = std::atof(argv[3]), secs = info ? 0.0 : std::atof(argv[4]);''', '''  const bool info = false;
  const std::string verb = "render", model = ctl->model;
  const double fs = ctl->fs, secs = 0.0;''')
rep('''  std::vector<Note> notes;
  struct Pedal { double t; bool down; double val = 0; int kind = 0; }; std::vector<Pedal> pedals;   // kind 0 sustain, 1 una corda, 2 sostenuto, 3 one key's damper dropped (round 16: "damp t key", Lehtonen 2007's string group damped under the pedal)
  if (!info) { std::ifstream in(argv[5]); std::string line;''', '''  std::vector<Note>& notes = ctl->notes; std::vector<Pedal>& pedals = ctl->pedals;   // Round 26: the caller's queues
  if (false) { std::istringstream in; std::string line;''')
# the tables
rep('    std::ifstream in(std::string(dir ? dir : "tables") + "/" + prefix + name + ".txt");', '    TableIn in(std::string(dir ? dir : "tables") + "/" + prefix + name + ".txt");')
rep('    std::ifstream rin(std::string(dir ? dir : "tables") + "/room_" + roomName + ".txt");', '    TableIn rin(std::string(dir ? dir : "tables") + "/room_" + roomName + ".txt");')
rep('std::ifstream tin(std::string(dir ? dir : "tables") + "/tone_" + named("tone=") + ".txt");', 'TableIn tin(std::string(dir ? dir : "tables") + "/tone_" + named("tone=") + ".txt");')
# every early return of main() is the coroutine's end
s = s.replace("return 2;", "co_return;").replace("return 0;", "co_return;")
# --- the switches where each acts
# trims (at the next note-on: a voice's gain is set as it starts)
rep('''  const auto vt = table("vt_", named("vt=")), hm''', '''  const auto vtSm = table("vt_", "s23m"), vtRe = table("vt_", "s23");   // Round 26: the trims' other tables, for the switch
  const auto vt = table("vt_", named("vt=")), hm''')
rep('''    const auto it = vt.find(key); if (it == vt.end()) return 0.0; const auto& t = it->second;''',
    '''    const auto& VT = SW.trims == 2 ? vtSm : SW.trims == 3 ? vtRe : vt;   // Round 26
    const auto it = VT.find(key); if (it == VT.end()) return 0.0; const auto& t = it->second;''')
rep('      if (trimNb16 && keyOK(n.key)) l.g = l.gs;', '      if ((trimNb16 || SW.trims == 1) && keyOK(n.key)) l.g = l.gs;   // Round 26: "flat", each key at its neighbours\'')
# the treble voicing (at the next note-on)
rep('''    if (!tin) { std::fprintf(stderr, "no tone table\\n"); co_return; } int k; double d; while (tin >> k >> d) toneDb[k] = d; }''',
    '''    if (!tin) { std::fprintf(stderr, "no tone table\\n"); co_return; } int k; double d; while (tin >> k >> d) toneDb[k] = d; }
  std::map<int, double> toneSm; { TableIn tsm("tables/tone_s23.txt"); int k; double d; while (tsm >> k >> d) toneSm[k] = d; }   // Round 26: the smoothed voicing''')
rep('''      { const auto t = toneDb.find(setK(n.key)); double db = (t != toneDb.end() ? t->second : 0.0) + toneAll;''',
    '''      { const auto& TD = SW.tone == 2 ? toneSm : toneDb; const auto t = TD.find(setK(n.key)); double db = (SW.tone != 1 && t != TD.end() ? t->second : 0.0) + toneAll;   // Round 26''')
# brightness and the hammer (at the next note-on)
rep('      if (brightDb != 0) l.bright.make(fs, 1800, brightDb, true);', '      if (brightDb != 0) l.bright.make(fs, 1800, brightDb + SW.brightDb, true);   // Round 26: the brightness switch added')
rep('    if (feltK17 != 1) v.hK3 *= feltK17;\n    if (hMass21 != 1) v.hMass *= hMass21;',
    '    if (feltK17 * SW.feltK != 1) v.hK3 *= feltK17 * SW.feltK;\n    if (hMass21 * SW.mass != 1) v.hMass *= hMass21 * SW.mass;   // Round 26: the hammer switches')
# the knock's timing (at the next note-on)
rep('      if (keyKnock && kkT24) l.kk.t0', '      if (keyKnock && (kkT24 || SW.knockPublished)) l.kk.t0')
# every onset (at once)
rep('  auto onset24At = [&](double ta) { return ta < 0.03 ? onset24G : ta < 0.04 ? onset24G + (1 - onset24G) * (ta - 0.03) / 0.01 : 1.0; };',
    '  auto onset24At = [&](double ta) { const double G = onset24G * SW.onsetG; return ta < 0.03 ? G : ta < 0.04 ? G + (1 - G) * (ta - 0.03) / 0.01 : 1.0; };   // Round 26: the switch')
rep('      if (onset24G != 1) yv0 *= onset24At(t - n.on);', '      if (onset24G * SW.onsetG != 1) yv0 *= onset24At(t - n.on);')
rep('        if (onset24G != 1) { const double g = onset24At(t - n.on);', '        if (onset24G * SW.onsetG != 1) { const double g = onset24At(t - n.on);')
# the thump and the string's share (at once), and the solos' gains
rep('''        if (noLow16 || thump25) lowPart = 0;''', '''        if (noLow16 || thump25 || SW.thump != 0) lowPart = 0;   // Round 26: the new thump or none drops the old''')
rep('''      const double yv = l.g * rest + l.gs * lowPart; mono''', '''      rest *= gStr26; lowPart *= gOld26;   // Round 26: the solos (the string's share, the old thump's)
      const double yv = l.g * rest + l.gs * lowPart; mono''')
rep('      if (thump25) blow25 += l.v->hammerF;', '      blow25 += l.v->hammerF;   // Round 26: always gathered, so the new thump can be switched in while notes sound')
rep('      if (thump25) { double y = 0; for (auto& b : th25) y += b.step(blow25); M += thump25G * y; }',
    '      if (thump25 || SW.thump == 1) { double y = 0; for (auto& b : th25) y += b.step(blow25); M += (thump25 ? thump25G : SW.thumpNewG) * gNew26 * y; }   // Round 26')
# the knock's level (at once)
rep('kkBoard * kkG * 0.5 * (pl + pr)', 'kkBoard * kkG * gKn26 * 0.5 * (pl + pr)', 3)
rep('        kL = kkG * (kL + kkEL); kR = kkG * (kR + kkER);', '        kL = kkG * gKn26 * (kL + kkEL); kR = kkG * gKn26 * (kR + kkER);   // Round 26: the knock switch and the solos')
# the ring, the duplex, the room (at once), and the solos' outputs
rep('(noHalo ? 0.0 : (t2 ? hk.step', '(noHalo || SW.ringOff ? 0.0 : (t2 ? hk.step')
rep('    if (dryStudy) { M = gDry * dryPart + gBoard * (M + framePart + haloPart + (duplex ? dx.step(0.5 * (bl + br)) : 0.0)); }\n    else M += dryPart + framePart + haloPart + (duplex ? dx.step(0.5 * (bl + br)) : 0.0);',
    '''    const double halo26 = ringIn26 ? haloPart : 0.0;   // Round 26: the solos that leave the ring out
    if (dryStudy) { M = gDry * dryPart + gBoard * (M + framePart + halo26 + (duplex && !SW.duplexOff ? dx.step(0.5 * (bl + br)) : 0.0)); }
    else M += dryPart + framePart + halo26 + (duplex && !SW.duplexOff ? dx.step(0.5 * (bl + br)) : 0.0);
    if (SW.solo == 4) { M = (dryStudy ? gBoard : 1.0) * haloPart; S = 0; }   // Round 26: the ring alone''')
rep('    if (roomOn) { double L = M + S, R = M - S; roomStep(ownMono, L, R); M = 0.5 * (L + R); S = 0.5 * (L - R); }',
    '''    if (roomOn && roomIn26) { double L = SW.solo == 5 ? 0.0 : M + S, R = SW.solo == 5 ? 0.0 : M - S; roomStep(ownMono, L, R); M = 0.5 * (L + R); S = 0.5 * (L - R); }   // Round 26
    else if (SW.solo == 5) { M = 0; S = 0; }''')
# --- the loop: a block at a time
rep('  std::vector<float> out(static_cast<std::size_t>(total) * 2);\n', '''  (void)total;
  // Round 26: the solos' gains, set as each block begins (below), from the switches.
  double gStr26 = 1, gOld26 = 1, gNew26 = 1, gKn26 = 1; bool ringIn26 = true, roomIn26 = true;
  auto apply26 = [&]() {
    const int so = SW.solo;
    gStr26 = so == 0 || so >= 4 || so == 1 ? 1.0 : 0.0;
    gOld26 = so == 0 || so >= 4 || so == 2 ? 1.0 : 0.0;
    gNew26 = gOld26;
    gKn26 = (so == 0 || so >= 4 || so == 3 ? 1.0 : 0.0) * SW.knockG;
    ringIn26 = so == 0 || so == 4; roomIn26 = (so == 0 || so == 5) && (!SW.roomOff || so == 5);
    piano15::Room15::noTaps = has("+rmnotaps21") || SW.earlyOff; piano15::Room15::noTail = has("+rmnotail21") || SW.tailOff;
  };
  apply26();
  // Round 26: every key's dispersion fit made now, as the engine starts, so a note-on in a block costs the voice's set-up and no search
  // (piano2.h's fitCache; a kept answer is the search's own, so the sound is the same to the bit).
  piano2::Voice::fitCache = true;
  for (int k = 21; k <= 108; k++) { piano2::Voice v; setup(v, k, 64); v.start(k, 0.5, fs, piano2::Hammer::Fit, noise); }
''')
rep('  for (long i = 0; i < total; i++) {\n    const double t = i / fs;', '''  for (long i = 0; ; i++) {
    if (i == ctl->until) { co_yield 0; apply26(); }   // Round 26: the block is made; the next resumes here, with the switches as they now are
    const double t = i / fs;''')
rep('    out[static_cast<std::size_t>(i) * 2] = static_cast<float>((M + S) * 0.004);\n    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>((M - S) * 0.004);',
    '    ctl->out[static_cast<std::size_t>(i - ctl->from) * 2] = static_cast<float>((M + S) * 0.004);\n    ctl->out[static_cast<std::size_t>(i - ctl->from) * 2 + 1] = static_cast<float>((M - S) * 0.004);')
# after the loop: nothing is reached; the file's end is the coroutine's
i = s.index("  const double work = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();")
s = s[:i] + "}\n"
s = "// GENERATED by make_engine.py from piano25/piano25_render.cpp - do not edit; edit the generator.\n" + s
open(os.path.join(HERE, "engine.cpp"), "w").write(s)
inc = []
for t in TABLES:
    body = open(os.path.join(TAB, t + ".txt")).read()
    inc.append('  { "%s.txt", R"TBL(%s)TBL" },' % (t, body))
open(os.path.join(HERE, "tables.inc"), "w").write("\n".join(inc) + "\n")
print("engine.cpp", len(s), "tables.inc", len(TABLES))
