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
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
SRC = os.path.join(LOB, "piano25", "piano25_render.cpp"); TAB = os.path.join(LOB, "piano25", "tables")
TABLES = ["vt_n5", "vt_s23", "vt_s23m", "hr_lt15", "cs_s1", "mic_playerR", "mic_audR", "lid12_params", "lid12_res", "room_studio14", "tone_t16", "tone_s23"]
s = open(SRC).read()
RL = json.load(open(os.path.join(LOB, "piano29", "relevel29.json")))   # round 29: the re-levels for the hammer rungs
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
  int solo = 0;             // 0 the whole sound, 1 the string only, 2 the thump only, 3 the knock only, 4 the ring only, 5 the room only, 6 (round 33, a diagnosis) the voices' raw bridge force summed, before any trim, board or listener
  double c5Db = 0, cs5Db = 0;   // round 28: a plain gain on C5's and C#5's voice (dB), at the next note-on - rung 1's level
  double fillDb = 0, fillHz = 540, fillQ = 4;   // round 28: the dip fill, a gentle peaking EQ on the board's sound at the listening point (rung 2), at once
  bool impulse = false;
  int bassFill = 0;         // round 31: the board's dips at the fundamentals C2 to C4 filled (piano31/fill31.json, each point its own): 1 half (at most 6 dB), 2 all (at most 12); at once
  int breakBlend = 0;       // round 31: C#2 to E2 drive the board partly from across the bass bridge's break (D2's and D#2's places); at once
  int damper31 = 0;         // round 31: the dampers of the top damped octave (F5 to E6) less effective, T60 rising from 0.12 s to 1 0.6 s, 2 1.5 s, 3 4 s at E6 (nominal: the felt's FIR takes more); at the next note-on
  int treble31 = 0;         // round 31: 1 F#6 to its neighbours' loudness; 2 that and the fall over C6 eased by 1 dB an octave; 3 by 2; at the next note-on
  int roomMove = 0;         // round 31: the room's tail heard from a listener moving a little - two draws of the tail crossfaded at 0.4 Hz, power kept; at once
  int unison32 = 0;         // round 32: each key's drive spread over its unison (piano32/unison32.py): 1 along the bridge, 2 and across its width; at once
  int trimSplit = 0;        // round 32: a key's trim over the smooth trim line acts above 0.6 of its fundamental only (a Linkwitz-Riley pair there, the smooth trim under it), so a trim that makes up a weak path does not lift the blow's low end with it; at the next note-on
  double cutDb = 0, cutHz = 220, cutQ = 8;   // round 32: a peak in the board's path cut (Bristow-Johnson's peaking EQ, negative), on the board's sound at the point; at once
  double a2Db = 0, a3Db = 0;                 // round 32: A2's and A3's plain levels (dB), from the next note
  double roomSeed = 0;      // round 30: the room's tail drawn from this seed (0 the shipped one, which differs by point); at once, the room's sound so far let go
  double boardLoss = 1;     // round 29: the board's modes near 500-600 Hz given this many times their loss (a raised-cosine window, 380-760 Hz), each mode's power kept; at once
  int boardLow33 = 0;       // round 33: the board's modes under 350 Hz (fading out by 500) given 2, 3 or 5 times their loss (rungs 1-3), their drive and radiation as they were; at once
  int trimCurve33 = 0;      // round 33, a diagnosis: every key's trim (its thump's too) from one cubic fitted through the whole keyboard's trims at the note's touch, in place of its own - round 35's refit in a first form, to hear whether what is heard on C5 is its trim; from the next note
  double ring34 = 0;        // round 34: the ring banks (halo, pedal bank, sympathetic strings) and the duplex driven by the board's own motion, the same at every listening point, in place of what the listener hears; the value is that drive's gain (0 off), calibrated so the ring keeps its level at the player; at once
  double room34 = 0;        // round 34: the room fed the whole mix the listener hears (strings, knock, ring, duplex, direct sound), in place of the board's own output alone; the value is its gain (0 off), calibrated as above; at once
  int dampers34 = 0;        // round 34: the dampers to G6, as the halo's source (Haigh, Dunkerley and Rogers) has them, where the base stops at E6; round 31's taper moved up with them; from the next note
  int listener34 = 0;       // round 34: 1 one listener through D6 - the handover from the modal listener to the board's own high band moved from 1.2 kHz to 2 kHz; 2 that and the cheaper board, its modes over 2 kHz not run and the high band from the strings' drive; at once
  double bite34 = 0;        // round 34, for calibration: rung 2's high band gain from the drive (0: the calibrated default)
  int hammer34 = 0;         // round 34: one smooth hammer law (piano34/hammer34.py, tables hr_s34): contact time, exponent, mass and the felt's hysteresis smooth across the keyboard, the table what plays (no topHard, topLight, round 29's splice or relevel); from the next note
  int tuning34 = 0;         // round 34, the bass's tuning: 1 the dispersion reaching its B (more allpass stages in the bass, 6 at C3 to 24 at A0); 2 that and the stretch tuners use (octaves matched 6:3 below C3, 4:2 from C3 to C4, on the strings' own B); 3 that and the unisons' detuning from the research (0.3 to 2 cents a key); from the next note
  double halo37 = 1;        // round 37, a diagnosis: the halo times this (1 as ever, 0 off); at once
  double centre37 = 0;      // round 37, a diagnosis for the map: with it, switch 58 moves every board mode within 6 per cent of this frequency away from it; at once
  double shift37 = 0;       // round 37, a diagnosis: the board's modes at 536.2 and 560.2 Hz moved this many per cent; at once
  double floor36 = 0;       // round 36: a floor on the board's loss factor, per cent (0 off), each mode under it given it with its power kept; at once
  int drive35 = 0;          // round 35: the board's drive evened along the bridge from 350 Hz, not 1.1 kHz (piano15.h's SmoothDrive15); at once
  int strike35 = 0;         // round 35: where the hammer meets the string - 1 its ratio of the whole loop (the dispersion and the loss filter's delay counted), rounded; 2 to a fraction of a sample, the tuning kept (piano2.h); from the next note
  int tables34 = 0;         // round 34: the trims and the voicing from smooth design curves fitted on round 34's structure (piano34/tables34.py: vt_s34, tone_s34), piano4's per-key trim off; from the next note
  int bridge33 = 0;         // round 33: the bridge (piano2.h's bridgeAlt) - its conductance falling with frequency, the same law at every key in place of round 10's bass share, each string's horizontal polarisation on its other direction; 1, 2, 3 the prompt stage at that many times the usual coupling; the coupling at once on sounding voices, the polarisations from the next note
  int ear = 0;              // round 33: which listening point is heard - 0 the one the engine was made at, 1 the other (player and audience swapped), crossfaded over 0.3 s; at once, notes sounding
  int hammer29 = 0;         // round 29: the hammer's felt from C6 up - 1 carried on from B5's (the research hammer's slope from C5 to B5), 2 that crossfaded into round 15's refit by G6; at the next note-on     // round 28: a diagnosis - each voice a unit impulse into the board at its key's place, so the render is the board-to-ear path
  int fix27 = 0;            // round 27: C5 and C#5 given their neighbours' (B4's and D5's, by a straight line): 1 the loudness trims, 2 the treble voicing, 4 the hammer; 8 their trim moved onto the fundamental (the proposed fix), 16 the board driven from B4's and D5's places (at once); the rest at the next note-on
};
// Round 28: the dip fill's filter (Bristow-Johnson's peaking EQ), its state kept when its settings change.
struct Peak26 {
  double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  void make(double fs, double f, double q, double db) {
    const double A = std::pow(10.0, db / 40), w = 2 * 3.14159265358979323846 * f / fs, al = std::sin(w) / (2 * q), c = std::cos(w), a0 = 1 + al / A;
    b0 = (1 + al * A) / a0; b1 = -2 * c / a0; b2 = (1 - al * A) / a0; a1 = -2 * c / a0; a2 = (1 - al / A) / a0;
  }
  double step(double x) { const double y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; }
};
@@FILL31@@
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
    auto one = [&](int kk) { const auto it = VT.find(kk); if (it == VT.end()) return 0.0; const auto& t = it->second;
      if (vel <= 40) return t[0]; if (vel >= 110) return t[2];
      return vel <= 80 ? t[0] + (t[1] - t[0]) * (vel - 40) / 40.0 : t[1] + (t[2] - t[1]) * (vel - 80) / 30.0; };
    if ((SW.fix27 & 1) && (key == 72 || key == 73)) { const double w = (key - 71) / 3.0; return (1 - w) * one(71) + w * one(74); }   // Round 27
    return one(key);
    const auto it = VT.find(key); if (it == VT.end()) return 0.0; const auto& t = it->second;''')
rep('      if (trimNb16 && keyOK(n.key)) l.g = l.gs;', '      if ((trimNb16 || SW.trims == 1) && keyOK(n.key)) l.g = l.gs;   // Round 26: "flat", each key at its neighbours\'')
# the treble voicing (at the next note-on)
rep('''    if (!tin) { std::fprintf(stderr, "no tone table\\n"); co_return; } int k; double d; while (tin >> k >> d) toneDb[k] = d; }''',
    '''    if (!tin) { std::fprintf(stderr, "no tone table\\n"); co_return; } int k; double d; while (tin >> k >> d) toneDb[k] = d; }
  std::map<int, double> toneSm; { TableIn tsm("tables/tone_s23.txt"); int k; double d; while (tsm >> k >> d) toneSm[k] = d; }   // Round 26: the smoothed voicing''')
rep('''      { const auto t = toneDb.find(setK(n.key)); double db = (t != toneDb.end() ? t->second : 0.0) + toneAll;''',
    '''      { const auto& TD = SW.tone == 2 ? toneSm : toneDb; const auto t = TD.find(setK(n.key)); double db = (SW.tone != 1 && t != TD.end() ? t->second : 0.0) + toneAll;   // Round 26
        if ((SW.fix27 & 2) && SW.tone != 1 && (n.key == 72 || n.key == 73) && TD.count(71) && TD.count(74)) { const double w = (n.key - 71) / 3.0; db = (1 - w) * TD.at(71) + w * TD.at(74) + toneAll; }   // Round 27''')
# brightness and the hammer (at the next note-on)
rep('      if (brightDb != 0) l.bright.make(fs, 1800, brightDb, true);', '      if (brightDb != 0) l.bright.make(fs, 1800, brightDb + SW.brightDb, true);   // Round 26: the brightness switch added')
rep('    if (feltK17 != 1) v.hK3 *= feltK17;\n    if (hMass21 != 1) v.hMass *= hMass21;',
    '''    if (SW.hammer29 && key >= 84 && hr.count(72) && hr.count(83)) {   // Round 29: round 15's splice at C6 - 1: K on from B5's at the C5-B5 slope; 2: that crossfaded (in log) into round 15's own by G6
      const double ks = std::log(hr.at(83)[0] / hr.at(72)[0]) / 11.0, kb = hr.at(83)[0] * std::exp(ks * (key - 83));
      const double w = SW.hammer29 == 2 ? std::clamp((key - 84) / 7.0, 0.0, 1.0) : 0.0; v.hK3 = std::exp((1 - w) * std::log(kb) + w * std::log(v.hK3)); }
    if ((SW.fix27 & 4) && (key == 72 || key == 73) && hr.count(71) && hr.count(74)) {   // Round 27: the hammer by a line from B4's to D5's (K by its log)
      const auto& a = hr.at(71); const auto& b = hr.at(74); const double w = (key - 71) / 3.0;
      v.hK3 = std::exp((1 - w) * std::log(a[0]) + w * std::log(b[0])); v.hP = (1 - w) * a[1] + w * b[1]; v.hAlpha3 = (1 - w) * a[2] + w * b[2];
      v.hMass = (1 - w) * a[3] + w * b[3]; v.strikeOverride = (1 - w) * a[4] + w * b[4]; }
    if (feltK17 * SW.feltK != 1) v.hK3 *= feltK17 * SW.feltK;\n    if (hMass21 * SW.mass != 1) v.hMass *= hMass21 * SW.mass;   // Round 26: the hammer switches''')
# Round 27's proposed fix (switch 16, bit 8): C5's and C#5's loudness trim moved off the whole voice onto its fundamental (as round 19's
# fund19 did, but to the line B4's and D5's trims make, not to the seven keys' median, which sits 8 dB over it): the voice at the line, the
# difference a peak at f0 (Q 4), so the dip at the fundamental is still filled and the blow's own low end is not lifted 15 dB with it.
rep('      live.push_back(std::move(l)); next++; changed = true;',
    '''      if (SW.hammer29 && n.key >= 84 && n.key <= 108) {   // Round 29: the trims re-levelled for the changed hammer (piano29/relevel29.json, at mf), so each key keeps its loudness
        static const double rl1[25] = { ''' + ", ".join("%g" % v for v in RL["1"]) + ''' }, rl2[25] = { ''' + ", ".join("%g" % v for v in RL["2"]) + ''' };
        l.g *= std::pow(10.0, -(SW.hammer29 == 1 ? rl1 : rl2)[n.key - 84] / 20); }
      if (SW.treble31) {   // Round 31: F#6 to its neighbours (piano31/treble31.json), and the fall over C6 eased
        double db = n.key == 90 ? 4.15 : 0.0; if (SW.treble31 >= 2 && n.key > 84) db += (SW.treble31 == 2 ? 1.0 : 2.0) * (n.key - 84) / 12.0;
        const double g = std::pow(10.0, db / 20); l.g *= g; l.gs *= g; }
      if (n.key == 45 && SW.a2Db != 0) { const double g = std::pow(10.0, SW.a2Db / 20); l.g *= g; l.gs *= g; }   // Round 32: A2's and A3's plain levels
      if (n.key == 57 && SW.a3Db != 0) { const double g = std::pow(10.0, SW.a3Db / 20); l.g *= g; l.gs *= g; }
      if (n.key == 72 && SW.c5Db != 0) l.g *= std::pow(10.0, SW.c5Db / 20);   // Round 28: rung 1's plain level for C5 and C#5
      if (n.key == 73 && SW.cs5Db != 0) l.g *= std::pow(10.0, SW.cs5Db / 20);
      if ((SW.fix27 & 8) && (n.key == 72 || n.key == 73) && !l.fundOn) {   // Round 27: the voice at the trim on B4's and D5's line, the rest of its own a peak at f0
        const double w = (n.key - 71) / 3.0, lineDb = piano4::trimDb(n.key) + (1 - w) * trimAt(71, n.vel) + w * trimAt(74, n.vel), gl = std::pow(10.0, lineDb / 20);
        const double db = 20 * std::log10(l.g / gl); l.g = gl; l.fund.make(fs, piano::hzOf(n.key), db, 4.0); l.fundOn = true; }
      live.push_back(std::move(l)); next++; changed = true;''')
# Round 29's board change (switch 23): kept copies of each mode's pole and weights, and the loss window applied from them when the switch
# moves (at a block's start), so the board is the base's to the bit at 1.
rep('  if (bBass) for (auto* bd : { &board, &knockBoard })',
    '''  std::vector<double> r29, w29, gm29 = board.gm, gs29 = board.gs, gl29 = board.gl, gr29 = board.gr, mLr29 = mLr, mLi29 = mLi, mRr29 = mRr, mRi29 = mRi;
  for (std::size_t i = 0; i < board.m.size(); i++) { r29.push_back(std::hypot(board.m.pr[i], board.m.pi[i])); w29.push_back(std::atan2(board.m.pi[i], board.m.pr[i])); }
  double loss29 = 1;
  auto applyLoss29 = [&](double X) {   // Round 29: eta times 1 + (X - 1) w(f), w a raised cosine full from 460 to 640 Hz, nought under 380 and over 760
    for (std::size_t i = 0; i < board.m.size(); i++) {
      const double f = board.m.f[i]; double w = 0;
      if (f > 380 && f < 760) w = f < 460 ? 0.5 - 0.5 * std::cos(3.14159265358979323846 * (f - 380) / 80) : f > 640 ? 0.5 + 0.5 * std::cos(3.14159265358979323846 * (f - 640) / 120) : 1.0;
      const double sc = 1 + (X - 1) * w, r = std::pow(r29[i], sc), c = std::sqrt((1 - r * r) / (1 - r29[i] * r29[i]));
      board.m.pr[i] = r * std::cos(w29[i]); board.m.pi[i] = r * std::sin(w29[i]);
      board.gm[i] = gm29[i] * c; board.gs[i] = gs29[i] * c; board.gl[i] = gl29[i] * c; board.gr[i] = gr29[i] * c;
      if (i < mLr.size()) { mLr[i] = mLr29[i] * c; mLi[i] = mLi29[i] * c; mRr[i] = mRr29[i] * c; mRi[i] = mRi29[i] * c; }
    }
    loss29 = X; };
  if (bBass) for (auto* bd : { &board, &knockBoard })''')
# Round 30 (switch 25): the room's tail drawn again from another seed. Its velvet tail is a fixed 65 ms filter, so a sustained partial
# meets a gain of its own at each frequency, and B6's fundamental at the player falls in one of its notches; the seed moves them.
rep('  const bool rm15 = rm14 && has("rmdec="); piano15::Room15 room15;',
    '  const bool rm15 = rm14 && has("rmdec="); piano15::Room15 room15; int ls30 = 0; double seed30 = 0;   // Round 30: the room again, from another seed')
rep('    room.make(fs, ls_, atPlayer ? 0x51ED270Bu : 0x2545F491u);', '    room.make(fs, ls_, atPlayer ? 0x51ED270Bu : 0x2545F491u); ls30 = ls_;')
# Round 31 (switch 28): the top damped octave's dampers less effective, F5 to E6, T60 from the base's 0.12 s rising to E6's (0.6 or 1.5 s)
# geometrically - the small treble dampers on light felt (see piano31/README.md); E6 still damped, F6 still not.
rep("      if (fir17 && piano::damped(n.key)) piano17::firDamper(*l.v);   // round 17's 1: the damper's FIR (piano17.h)",
    """      if (SW.damper31 && piano::damped(n.key) && n.key >= 77) {   // Round 31: the taper, before the damper's FIR is fitted to its low pass:
        // the loop's loss in T and the felt's low pass eased towards the undamped string's by the same share (0.12 s over T)
        const double T = 0.12 * std::pow((SW.damper31 == 1 ? 0.6 : SW.damper31 == 2 || SW.damper31 == 4 ? 1.5 : 4.0) / 0.12, (n.key - 76) / 12.0), sh = 0.12 / T;
        for (auto& st : l.v->u) { st.gD = st.g0 * std::exp(-6.91 / T / l.v->fitF0); st.lpD = st.lp0 + (st.lpD - st.lp0) * sh; } }
      if (fir17 && piano::damped(n.key) && !(SW.damper31 >= 4 && n.key >= 77)) piano17::firDamper(*l.v);   // round 17's 1: the damper's FIR (piano17.h) (round 31's 4 and 5, a diagnosis: the taper without it)""")
# Round 30's room again (switch 30): a second draw of the tail, crossfaded with the first - a listener moving a little.
rep('  const bool rm15 = rm14 && has("rmdec="); piano15::Room15 room15; int ls30 = 0; double seed30 = 0;   // Round 30: the room again, from another seed',
    '  const bool rm15 = rm14 && has("rmdec="); piano15::Room15 room15; int ls30 = 0; double seed30 = 0;   // Round 30: the room again, from another seed\n  piano15::Room15 room15b; bool made31 = false; double mv31 = 0;   // Round 31: the second draw, for the moving listener')
rep('  auto roomStep = [&](double x, double& L, double& R) { if (rm15) room15.step(x, L, R);',
    """  auto roomStep = [&](double x, double& L, double& R) {
    if (rm15 && !SW.roomMove) { room15.step(x, L, R); return; }   // the base's path first, as it was
    if (rm15 && made31) {   // Round 31: two draws, power-complementary weights swung at 0.4 Hz, so a held tone in one's notch is not in it for long
      double aL = 0, aR = 0, bL = 0, bR = 0; room15.step(x, aL, aR); room15b.step(x, bL, bR);
      mv31 += 2 * 3.14159265358979323846 * 0.4 / fs; if (mv31 > 2 * 3.14159265358979323846) mv31 -= 2 * 3.14159265358979323846;
      const double w = 0.5 - 0.5 * std::cos(mv31), ca = std::cos(w * 1.5707963267948966), cb = std::sin(w * 1.5707963267948966);
      L += ca * aL + cb * bL; R += ca * aR + cb * bR; return; }
    if (rm15) room15.step(x, L, R);""")
# Round 32: the voice's second high pass (switch 32) and the unison's table (switch 31)
rep("piano12::LR4 lowLR, highLR, thLp24;", "piano12::LR4 lowLR, highLR, thLp24, hp32, lp32;")
rep("l.highLR.make(fs, 0.7 * piano::hzOf(n.key), true); }", "l.highLR.make(fs, 0.7 * piano::hzOf(n.key), true); l.hp32.make(fs, 0.6 * piano::hzOf(n.key), true); l.lp32.make(fs, 0.6 * piano::hzOf(n.key), false); }")
rep('#include "plate10_table.h"', '#include "plate10_table.h"\n#include "piano32/unison32_table.h"   // Round 32')
# Round 27's addendum (switch 16, bit 16): C5 and C#5 drive the board from B4's and D5's places on the bridge (the plate table's rows), at
# once - the board's low modes are what make the string solo's thud (the voice's own part under 0.7 f0 is 50 dB under its body).
rep('          sd.add(l.v->key, 0.7071 * l.g * rest); sd.addLow(0.7071 * l.gs * lowPart);',
    '          add31((SW.fix27 & 16) && (l.v->key == 72 || l.v->key == 73) ? (l.v->key == 72 ? 71 : 74) : l.v->key, SW.trimSplit ? 0.7071 * restG32 : 0.7071 * l.g * rest); sd.addLow(0.7071 * l.gs * lowPart);   // Round 27')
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
      if (SW.impulse) { rest = t - n.on < 0.5 / fs ? 1.0 / l.g : 0.0; lowPart = 0; }   // Round 28: the diagnosis - a unit impulse at the key's place
      double restG32 = l.g * rest;   // Round 32: the trim's excess over the smooth line above the split only (its own state stepped only while on)
      if (SW.trimSplit == 1 && l.g > l.gs && !SW.impulse) restG32 = l.gs * l.lp32.step(rest) + l.g * l.hp32.step(rest);
      else if (SW.trimSplit >= 2 && (l.g > l.gs || SW.trimSplit == 4) && !SW.impulse) { const double d = SW.trimSplit == 2 ? 0.03 : 0.015, w = std::clamp((t - n.on - d) / d, 0.0, 1.0); restG32 = (l.gs + (l.g - l.gs) * w) * rest; }   // 2: the excess after the attack (the smooth trim for 30 ms, the key's own by 60); 3: for 15 ms, by 30; 4: as 3, a trim under the line too (every attack at the smooth trim)   // a Linkwitz-Riley pair at 0.6 f0, which sums flat: the smooth trim under, the key's own over
      const double yv = restG32 + l.gs * lowPart; mono''')
# round 28: the board's sound at the point, the dip filled (rung 2)
rep('          bl = xlL.step(a) + hl; br = xlR.step(b) + hr;', '          bl = xlL.step(a) + hl; br = xlR.step(b) + hr;\n          if (SW.fillDb != 0) { bl = fill26L.step(bl); br = fill26R.step(br); }   // Round 28: the dip fill\n          for (int j = 0; j < n31; j++) { bl = f31L[j].step(bl); br = f31R[j].step(br); }   // Round 31: the bass fill\n          if (SW.cutDb != 0) { bl = cut32L.step(bl); br = cut32R.step(br); }   // Round 32: the cut')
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
  Peak26 fill26L, fill26R; double fillWas[3] = { 0, 0, 0 };
  Peak26 f31L[8], f31R[8]; int n31 = 0, fill31Was = 0;   // Round 31: the bass fill
  Peak26 cut32L, cut32R; double cutWas[3] = { 0, 0, 0 };   // Round 32: the cut
  auto add31 = [&](int key, double x) {   // Round 31: across the bass bridge's break (A0-D2 on it, D#2 up on the long bridge), C#2 to E2 partly from the other side
    if (!SW.breakBlend || key < 37 || key > 40) { sd.add(key, x); return; }
    {
      static const int other[4] = { 39, 39, 38, 38 }; static const double w[4] = { 0.2, 0.4, 0.4, 0.2 };
      const int i = key - 37; sd.add(key, (1 - w[i]) * x); sd.add(other[i], w[i] * x); } };
  int uni32Was = 0;
  auto apply26 = [&]() {
    if (SW.cutDb != cutWas[0] || SW.cutHz != cutWas[1] || SW.cutQ != cutWas[2]) { cut32L.make(fs, SW.cutHz, SW.cutQ, SW.cutDb); cut32R.make(fs, SW.cutHz, SW.cutQ, SW.cutDb); cutWas[0] = SW.cutDb; cutWas[1] = SW.cutHz; cutWas[2] = SW.cutQ; }
    if (SW.unison32 != uni32Was && plate.K == 24) { plate.U = SW.unison32 == 1 ? unison32::U24a : SW.unison32 == 2 ? unison32::U24b : plate9::U24; uni32Was = SW.unison32; }   // Round 32
    if (SW.bassFill != fill31Was) {   // Round 31: the bass fill, redesigned only when moved, its state kept
      const bool pl = atPlayer; const double (*b)[3] = SW.bassFill == 1 ? (pl ? f31Pl1 : f31Au1) : (pl ? f31Pl2 : f31Au2);
      n31 = SW.bassFill == 0 ? 0 : SW.bassFill == 1 ? (pl ? n31Pl1 : n31Au1) : (pl ? n31Pl2 : n31Au2);
      for (int j = 0; j < n31; j++) { f31L[j].make(fs, b[j][0], b[j][1], b[j][2]); f31R[j].make(fs, b[j][0], b[j][1], b[j][2]); }
      fill31Was = SW.bassFill; }
    if (SW.fillDb != fillWas[0] || SW.fillHz != fillWas[1] || SW.fillQ != fillWas[2]) {   // Round 28: redesigned only when moved, its state kept
      fill26L.make(fs, SW.fillHz, SW.fillQ, SW.fillDb); fill26R.make(fs, SW.fillHz, SW.fillQ, SW.fillDb); fillWas[0] = SW.fillDb; fillWas[1] = SW.fillHz; fillWas[2] = SW.fillQ; }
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
    if (i == ctl->until) { co_yield 0; apply26(); if (SW.boardLoss != loss29) applyLoss29(SW.boardLoss); if (SW.roomMove && !made31 && rm15) { room15b = room15; room15b.make(fs, ls30, 3u); made31 = true; } if (SW.roomSeed != seed30 && rm15) { seed30 = SW.roomSeed; room15.make(fs, ls30, seed30 > 0 ? static_cast<uint32_t>(seed30) : (atPlayer ? 0x51ED270Bu : 0x2545F491u)); } }   // Round 26: the block is made; the next resumes here, with the switches as they now are (round 29: and the board's loss, when moved)
    const double t = i / fs;''')
rep('    out[static_cast<std::size_t>(i) * 2] = static_cast<float>((M + S) * 0.004);\n    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>((M - S) * 0.004);',
    '    ctl->out[static_cast<std::size_t>(i - ctl->from) * 2] = static_cast<float>((M + S) * 0.004);\n    ctl->out[static_cast<std::size_t>(i - ctl->from) * 2 + 1] = static_cast<float>((M - S) * 0.004);')
# --- Round 33: both listening points in one engine, so the point can change while notes sound.
# The point was part of the model (mic=), so changing it meant a new engine and every note cut. Now the engine also builds the other
# point's ear from the renderer's own setup text, its identifiers renamed with "_b" (outside string literals), and the loop computes the
# ear chosen by switch 38 with the renderer's own arithmetic - steady on either ear it is that point's engine to the bit (test26.py holds
# it). A change crossfades the two over 0.3 s, both ears running only then; the incoming ear's filters, lid and room are first put back to
# silence, so no stale tail of its own comes back. Shared, and fed what the listener hears crossfaded: the ring banks (halo, pedal bank,
# sympathetic bank) and the duplex, which the renderer drives from the listener's signal (the review's finding 7, round 34's work), so
# their ring carries on through a change. Not carried to the other ear (each follows the point the engine was made at, and none is in
# the base or on round 33's page): round 28's, 31's and 32's listener EQs (the dip fill, the bass fill, the cut), round 30's room seed
# and round 31's moving room, round 29's board loss and "nolow" on the ear's weights, and the knock placed by key ("kp", whose board
# carries nothing while "kk=" puts the knock on the keybed, as the base does). Without both points' tables, or with the old lid or
# reflections in place of lid12, switch 38 does nothing.
import re
def rename_b(text, names):
    parts = re.split(r'("(?:[^"\\]|\\.)*")', text)   # string literals kept as they are ("+occ", "room=")
    rx = re.compile(r"\b(" + "|".join(sorted(names, key=len, reverse=True)) + r")\b")
    return "".join(q if q.startswith('"') else rx.sub(lambda m: m.group(1) + "_b", q) for q in parts)
EAR_NAMES = ["micName", "mLr", "mLi", "mRr", "mRi", "lidL", "lidR", "lidOn", "atAud", "atClose", "highBand", "hbHz", "atPlayer", "hbG", "occOn",
             "hbW", "xlL", "xlR", "xhL", "xhR", "occ", "tiltL", "tiltR", "tiltH", "lid12Name", "lid12On", "l12L", "l12R", "roomName", "roomOn",
             "room", "rm14", "room14", "rm15", "room15", "ls30", "seed30", "room15b", "made31", "mv31", "roomStep"]
def seg(a, b):   # the text from a to b, b included; a must be found once
    assert s.count(a) == 1, a[:60]; i = s.index(a); j = s.index(b, i); return s[i:j + len(b)]
def indent(t, by="  "): return "".join(by + l + "\n" for l in t.rstrip("\n").split("\n"))
seg1 = seg("  std::vector<double> mLr, mLi, mRr, mRi;\n", "  occ.make(fs);\n")
seg2 = seg("  const std::string lid12Name = named(\"lid12=\");", "      l->make(fs);\n    }\n  }\n")
seg3 = seg("  const std::string roomName = named(\"room=\");", "                            room15.make(fs, ls_, atPlayer ? 0x51ED270Bu : 0x2545F491u); } }\n  }\n")
EAR_OTHER = """  // Round 33: the other listening point's ear, built from the same text as this one's (above), every name "_b".
  const std::string micName_b = micName.rfind("player", 0) == 0 ? "aud" + micName.substr(6) : micName.rfind("aud", 0) == 0 ? "player" + micName.substr(3) : std::string();
"""
EAR_STATE = """  // Round 33: the ears' stateful parts as made (silent), to put an ear back to before it is heard again.
  const auto xlL0 = xlL, xlR0 = xlR, xhL0 = xhL, xhR0 = xhR, xlL0_b = xlL_b, xlR0_b = xlR_b, xhL0_b = xhL_b, xhR0_b = xhR_b;
  const auto tiltL0 = tiltL, tiltR0 = tiltR, tiltH0 = tiltH, tiltL0_b = tiltL_b, tiltR0_b = tiltR_b, tiltH0_b = tiltH_b;
  const auto occ0 = occ, occ0_b = occ_b; const auto l12L0 = l12L, l12R0 = l12R, l12L0_b = l12L_b, l12R0_b = l12R_b;
  const auto room0 = room, room0_b = room_b; const auto room140 = room14, room140_b = room14_b; const auto room150 = room15, room150_b = room15_b;
  auto earSilence = [&](int e) {
    if (e == 0) { xlL = xlL0; xlR = xlR0; xhL = xhL0; xhR = xhR0; tiltL = tiltL0; tiltR = tiltR0; tiltH = tiltH0; occ = occ0; l12L = l12L0; l12R = l12R0; room = room0; room14 = room140; room15 = room150; }
    else { xlL_b = xlL0_b; xlR_b = xlR0_b; xhL_b = xhL0_b; xhR_b = xhR0_b; tiltL_b = tiltL0_b; tiltR_b = tiltR0_b; tiltH_b = tiltH0_b; occ_b = occ0_b; l12L_b = l12L0_b; l12R_b = l12R0_b; room_b = room0_b; room14_b = room140_b; room15_b = room150_b; } };
  // The ear now, its goal (switch 38), and the crossfade's weight on ear 1, stepped by earStep a sample (0.3 s end to end).
  const bool ear33 = !mLr.empty() && mLr_b.size() == mLr.size() && !lidOn && (lid12On || !refl) && lid12On == lid12On_b && roomOn == roomOn_b;
  int earGoal = 0; double earW = 0; const double earStep = 1.0 / (0.3 * fs);
"""
earB = EAR_OTHER + rename_b(seg1 + seg2 + seg3, EAR_NAMES)
rep('  if (verb == "roomir") {', earB + EAR_STATE + '  if (verb == "roomir") {')
rep("    if (i == ctl->until) { co_yield 0; apply26();", """    if (i == ctl->until) { co_yield 0; apply26();
      if (ear33 && (SW.ear ? 1 : 0) != earGoal) {   // Round 33: the ear asked for; before any sample at once, else the incoming one put back to silence unless still heard
        const int g = SW.ear ? 1 : 0;
        if (i == 0) earW = g; else if (earW == (g ? 0.0 : 1.0)) earSilence(g);
        earGoal = g; }""")
mic = seg("      if (!mLr.empty()) {\n        // Two virtual microphones", "          if (SW.cutDb != 0) { bl = cut32L.step(bl); br = cut32R.step(br); }   // Round 32: the cut\n        }\n      }\n")
micB = rename_b(mic, EAR_NAMES)
for drop in ("          if (SW.fillDb != 0) { bl = fill26L.step(bl); br = fill26R.step(br); }   // Round 28: the dip fill\n",
             "          for (int j = 0; j < n31; j++) { bl = f31L[j].step(bl); br = f31R[j].step(br); }   // Round 31: the bass fill\n",
             "          if (SW.cutDb != 0) { bl = cut32L.step(bl); br = cut32R.step(br); }   // Round 32: the cut\n"):
    assert micB.count(drop) == 1; micB = micB.replace(drop, "")
rep(mic, """      // Round 33: the ear (switch 38). Steady, the ear heard is computed alone, by its own text; crossfading, both, the other's into blB, brB.
      auto earMic = [&](int e, double& bl, double& br) {
        if (e == 0) {
""" + indent(mic, "    ") + """        } else {
""" + indent(micB, "    ") + """        } };
      earFade = ear33 && earW != earGoal;
      if (earFade) { earW += earGoal ? earStep : -earStep; if (earW > 1) earW = 1; if (earW < 0) earW = 0; }
      earHeard = earFade ? 0 : (earW >= 1 ? 1 : 0);
      if (earFade) { blB = bl; brB = br; earMic(1, blB, brB); }
      earMic(earHeard, bl, br);
""")
rep("    double bl, br, M, S, knockM = 0, ownMono = 0;\n", "    double bl, br, M, S, knockM = 0, ownMono = 0;\n    double blB = 0, brB = 0; bool earFade = false; int earHeard = 0;   // Round 33\n")
rep("    const double bankPart = bankOn ? bank15.step(0.5 * (bl + br) + knockM) : 0.0;\n    const double haloPart = tiltH.step(bankPart + (noHalo || SW.ringOff ? 0.0 : (t2 ? hk.step(0.5 * (bl + br)) : hl.step(0.5 * (bl + br))) + (sym ? bank.step(0.5 * (bl + br) + knockM) : 0.0)));\n",
    """    // Round 33: the ear's signal as the ring banks and the duplex hear it - this ear's, or both crossfaded (earG the other's share)
    const double earG = earFade ? 0.5 - 0.5 * std::cos(piano::kPi * earW) : 0.0;
    const double earIn = earFade ? (1 - earG) * (0.5 * (bl + br)) + earG * (0.5 * (blB + brB)) : 0.5 * (bl + br);
    const double bankPart = bankOn ? bank15.step(earIn + knockM) : 0.0;
    const double haloIn = bankPart + (noHalo || SW.ringOff ? 0.0 : (t2 ? hk.step(earIn) : hl.step(earIn)) + (sym ? bank.step(earIn + knockM) : 0.0));
    const double haloPart = (earHeard == 1 ? tiltH_b : tiltH).step(haloIn), haloPartB = earFade ? tiltH_b.step(haloIn) : 0.0;
    double MB = 0, SB = 0;   // Round 33: the other ear's mid and side, while crossfading: this ear's with its board sound swapped for the other's
    if (earFade) { MB = M + 0.5 * ((blB + brB) - (bl + br)); SB = S + 0.5 * ((blB - brB) - (bl - br)); }
""")
rep("    if (dryStudy) { M = gDry * dryPart + gBoard * (M + framePart + halo26 + (duplex && !SW.duplexOff ? dx.step(0.5 * (bl + br)) : 0.0)); }\n    else M += dryPart + framePart + halo26 + (duplex && !SW.duplexOff ? dx.step(0.5 * (bl + br)) : 0.0);\n    if (SW.solo == 4) { M = (dryStudy ? gBoard : 1.0) * haloPart; S = 0; }   // Round 26: the ring alone\n",
    """    const double dxPart = duplex && !SW.duplexOff ? dx.step(earIn) : 0.0, halo26B = ringIn26 ? haloPartB : 0.0;   // Round 33: stepped once
    if (dryStudy) { M = gDry * dryPart + gBoard * (M + framePart + halo26 + dxPart); if (earFade) MB = gDry * dryPart + gBoard * (MB + framePart + halo26B + dxPart); }
    else { M += dryPart + framePart + halo26 + dxPart; if (earFade) MB += dryPart + framePart + halo26B + dxPart; }
    if (SW.solo == 4) { M = (dryStudy ? gBoard : 1.0) * haloPart; S = 0; MB = (dryStudy ? gBoard : 1.0) * haloPartB; SB = 0; }   // Round 26: the ring alone
""")
rep("    if (dryStudy) S *= gBoard;   // the side is the board's, recomputed by the bound, so scaled after it\n",
    "    if (dryStudy) { S *= gBoard; SB *= gBoard; }   // the side is the board's, recomputed by the bound, so scaled after it\n")
rep("    if (lid12On) { const double L = l12L.step(M + S), R = l12R.step(M - S); M = 0.5 * (L + R); S = 0.5 * (L - R); }\n    else if (lidOn)",
    """    if (lid12On && earHeard == 1) { const double L = l12L_b.step(M + S), R = l12R_b.step(M - S); M = 0.5 * (L + R); S = 0.5 * (L - R); }   // Round 33: the other ear's lid
    else if (lid12On) { const double L = l12L.step(M + S), R = l12R.step(M - S); M = 0.5 * (L + R); S = 0.5 * (L - R); }
    else if (lidOn)""")
rep("""    if (roomOn && roomIn26) { double L = SW.solo == 5 ? 0.0 : M + S, R = SW.solo == 5 ? 0.0 : M - S; roomStep(ownMono, L, R); M = 0.5 * (L + R); S = 0.5 * (L - R); }   // Round 26
    else if (SW.solo == 5) { M = 0; S = 0; }
""", """    if (roomOn && roomIn26) { double L = SW.solo == 5 ? 0.0 : M + S, R = SW.solo == 5 ? 0.0 : M - S; if (earHeard == 1) roomStep_b(ownMono, L, R); else roomStep(ownMono, L, R); M = 0.5 * (L + R); S = 0.5 * (L - R); }   // Round 26
    else if (SW.solo == 5) { M = 0; S = 0; }
    if (earFade) {   // Round 33: the other ear's lid and room, and the two crossfaded (a raised cosine, the banks' too)
      if (lid12On) { const double L = l12L_b.step(MB + SB), R = l12R_b.step(MB - SB); MB = 0.5 * (L + R); SB = 0.5 * (L - R); }
      if (roomOn && roomIn26) { double L = SW.solo == 5 ? 0.0 : MB + SB, R = SW.solo == 5 ? 0.0 : MB - SB; roomStep_b(ownMono, L, R); MB = 0.5 * (L + R); SB = 0.5 * (L - R); }
      else if (SW.solo == 5) { MB = 0; SB = 0; }
      M = (1 - earG) * M + earG * MB; S = (1 - earG) * S + earG * SB;
      if (earW == earGoal) earSilence(earGoal ? 0 : 1);   // the ear let go, silent for when it is next heard
    }
""")

# Round 33's bridge (switch 39, piano2.h's bridgeAlt): set on each voice as it is made, and on every sounding voice at each block's start.
rep("    { const auto c = cs.find(key); if (c != cs.end()) v.coupleScale = c->second[0]; }\n",
    "    { const auto c = cs.find(key); if (c != cs.end()) v.coupleScale = c->second[0]; }\n    v.bridgeAlt = SW.bridge33 != 0; v.bridgeK = SW.bridge33 > 0 ? SW.bridge33 : 1;   // Round 33\n")
rep("    if (i == ctl->until) { co_yield 0; apply26();", "    if (i == ctl->until) { co_yield 0; apply26(); for (auto& l : live) { l.v->bridgeAlt = SW.bridge33 != 0; l.v->bridgeK = SW.bridge33 > 0 ? SW.bridge33 : 1; }   // Round 33: the bridge, sounding voices too (its polarisations from the next note)\n")

# Round 33's diagnosis (solo 6): the voices' raw bridge force, summed, as the output - the string measured apart from everything after it
# (the review's voice dump, read through the engine itself, so test26.py needs no other build).
rep("    double mono = 0, kn = 0, knR = 0, fin = 0,", "    double voice33 = 0;   // Round 33: solo 6\n    double mono = 0, kn = 0, knR = 0, fin = 0,")
rep("      double yv0 = l.v->step();", "      double yv0 = l.v->step(); voice33 += yv0;")
rep("    ctl->out[static_cast<std::size_t>(i - ctl->from) * 2] = static_cast<float>((M + S) * 0.004);",
    "    if (SW.solo == 6) { M = voice33; S = 0; }   // Round 33: the voices' raw bridge force\n    ctl->out[static_cast<std::size_t>(i - ctl->from) * 2] = static_cast<float>((M + S) * 0.004);")

# Round 33's board (switch 40): the low modes' loss raised, through round 29's machinery (each mode's pole radius to the power of its loss
# factor's scale); unlike round 29's, its gains are left as they were - a mode's drive and radiation do not change with its loss, so a
# lossier mode rings less and radiates less in all - with both ears' weights alike.
rep("  auto applyLoss29 = [&](double X) {   // Round 29: eta times 1 + (X - 1) w(f), w a raised cosine full from 460 to 640 Hz, nought under 380 and over 760\n",
    """  std::vector<double> mLr29_b = mLr_b, mLi29_b = mLi_b, mRr29_b = mRr_b, mRi29_b = mRi_b; int low33at = 0;   // Round 33: the other ear's weights as made, and the board's low rung applied
  // Round 33: the low modes' loss scale, by rung (1 none, 2, 3, 5), full under 350 Hz and falling by a raised cosine to nothing at 500.
  auto low33 = [&](double f) { const double X = SW.boardLow33 == 1 ? 2.0 : SW.boardLow33 == 2 ? 3.0 : SW.boardLow33 == 3 ? 5.0 : 1.0;
    const double w = f < 350 ? 1.0 : f < 500 ? 0.5 + 0.5 * std::cos(3.14159265358979323846 * (f - 350) / 150) : 0.0; return 1 + (X - 1) * w; };
  auto applyLoss29 = [&](double X) {   // Round 29: eta times 1 + (X - 1) w(f), w a raised cosine full from 460 to 640 Hz, nought under 380 and over 760
""")
rep("      const double sc = 1 + (X - 1) * w, r = std::pow(r29[i], sc), c = std::sqrt((1 - r * r) / (1 - r29[i] * r29[i]));",
    "      const double sc29 = 1 + (X - 1) * w, sc = sc29 * (SW.boardLow33 ? low33(f) : 1.0), r = std::pow(r29[i], sc), r9 = std::pow(r29[i], sc29), c = std::sqrt((1 - r9 * r9) / (1 - r29[i] * r29[i]));   // Round 33: and the low modes' (round 29's power kept for its own scale only: a mode's gains are its drive and radiation, which its loss does not change)")
rep("      if (i < mLr.size()) { mLr[i] = mLr29[i] * c; mLi[i] = mLi29[i] * c; mRr[i] = mRr29[i] * c; mRi[i] = mRi29[i] * c; }\n    }\n    loss29 = X; };",
    "      if (i < mLr.size()) { mLr[i] = mLr29[i] * c; mLi[i] = mLi29[i] * c; mRr[i] = mRr29[i] * c; mRi[i] = mRi29[i] * c; }\n      if (i < mLr_b.size()) { mLr_b[i] = mLr29_b[i] * c; mLi_b[i] = mLi29_b[i] * c; mRr_b[i] = mRr29_b[i] * c; mRi_b[i] = mRi29_b[i] * c; }   // Round 33\n    }\n    loss29 = X; low33at = SW.boardLow33; };")
rep("if (SW.boardLoss != loss29) applyLoss29(SW.boardLoss);", "if (SW.boardLoss != loss29 || SW.boardLow33 != low33at) applyLoss29(SW.boardLoss);")

# Round 33's diagnosis (switch 42): the trims from one smooth curve - round 22's cubic through every key's trim at this touch, for the voice
# and its thump alike.
rep("      if ((trimNb16 || SW.trims == 1) && keyOK(n.key)) l.g = l.gs;   // Round 26: \"flat\", each key at its neighbours'\n",
    """      if (SW.trimCurve33 && !vt.empty()) {   // Round 33: the trims from one cubic through the keyboard's (a diagnosis)
        double S[4][5] = {};
        for (int k = 21; k <= 108; k++) { const double x = (k - 64.5) / 43.5, y = piano4::trimDb(k) + trimAt(k, n.vel); double p[4] = { 1, x, x * x, x * x * x };
          for (int i = 0; i < 4; i++) { for (int j = 0; j < 4; j++) S[i][j] += p[i] * p[j]; S[i][4] += p[i] * y; } }
        for (int i = 0; i < 4; i++) { int b = i; for (int r = i + 1; r < 4; r++) if (std::fabs(S[r][i]) > std::fabs(S[b][i])) b = r; for (int c = 0; c < 5; c++) std::swap(S[i][c], S[b][c]);
          for (int r = 0; r < 4; r++) if (r != i) { const double f = S[r][i] / S[i][i]; for (int c = 0; c < 5; c++) S[r][c] -= f * S[i][c]; } }
        const double x = (n.key - 64.5) / 43.5; double y = 0, xp = 1; for (int i = 0; i < 4; i++) { y += S[i][4] / S[i][i] * xp; xp *= x; }
        l.g = l.gs = std::pow(10.0, y / 20);
      }
      if ((trimNb16 || SW.trims == 1) && keyOK(n.key)) l.g = l.gs;   // Round 26: \"flat\", each key at its neighbours'\n""")

# --- Round 34: the model string read by whole token (the review's finding 10). It was read by substring, so "+d" was true for "+dhp",
# "+i" for "+img8", "kknob" for "kknobank", "tilt=" for "ptilt=" and "atilt=". Now a token is the text between two '+': has("x") is
# true for a token "x"; has("x=") for a token starting "x="; has("x=v") for the token "x=v"; a leading '+' is ignored; named("x=") reads
# the value of the token starting "x=". The one place the substring was meant ("tilt=", standing for "ptilt=" or "atilt=") says so. The
# base renders to the bit as before (test26.py's parity, against the offline renderer, which still reads by substring).
rep("  auto has = [&](const char* t) { return model.find(t) != std::string::npos; };\n", """  // Round 34: whole tokens (above)
  std::vector<std::string> tokens34; { std::size_t a = 0; while (a <= model.size()) { const auto b = model.find('+', a); tokens34.push_back(model.substr(a, b == std::string::npos ? std::string::npos : b - a)); if (b == std::string::npos) break; a = b + 1; } }
  auto has = [&](const char* t) { std::string x = t; if (!x.empty() && x[0] == '+') x.erase(0, 1);
    for (const auto& k : tokens34) { if (!x.empty() && x.back() == '=' ? k.rfind(x, 0) == 0 : k == x) return true; } return false; };
""")
rep("""  auto named = [&](const char* tag) { const auto p = model.find(tag); if (p == std::string::npos) return std::string();
    const auto e = model.find('+', p); return model.substr(p + std::strlen(tag), e == std::string::npos ? std::string::npos : e - p - std::strlen(tag)); };""",
    """  auto named = [&](const char* tag) { std::string x = tag; if (!x.empty() && x[0] == '+') x.erase(0, 1);   // Round 34: whole tokens
    for (const auto& k : tokens34) if (k.rfind(x, 0) == 0) return k.substr(x.size()); return std::string(); };""")
rep('has("tilt=")', '(has("ptilt=") || has("atilt="))', count=2)

# --- Round 34: the ring and the duplex from the board, the room from the whole mix, the dampers to G6 (switches 44, 45, 46).
rep("    const double bankPart = bankOn ? bank15.step(earIn + knockM) : 0.0;\n    const double haloIn = bankPart + (noHalo || SW.ringOff ? 0.0 : (t2 ? hk.step(earIn) : hl.step(earIn)) + (sym ? bank.step(earIn + knockM) : 0.0));\n",
    """    const double ringIn34 = SW.ring34 > 0 ? SW.ring34 * ownMono : earIn;   // Round 34: the board's own motion (the same at every point), or what the listener hears
    const double bankPart = bankOn ? bank15.step(ringIn34 + knockM) : 0.0;
    const double haloIn = bankPart + (noHalo || SW.ringOff ? 0.0 : (t2 ? hk.step(ringIn34) : hl.step(ringIn34)) + (sym ? bank.step(ringIn34 + knockM) : 0.0));
""")
rep("    const double dxPart = duplex && !SW.duplexOff ? dx.step(earIn) : 0.0,", "    const double dxPart = duplex && !SW.duplexOff ? dx.step(ringIn34) : 0.0,")
rep("if (earHeard == 1) roomStep_b(ownMono, L, R); else roomStep(ownMono, L, R);", "const double roomIn34 = SW.room34 > 0 ? SW.room34 * M : ownMono; if (earHeard == 1) roomStep_b(roomIn34, L, R); else roomStep(roomIn34, L, R); /* Round 34: the room fed the whole mix */")
rep("roomStep_b(ownMono, L, R); MB = 0.5 * (L + R); SB = 0.5 * (L - R); }", "roomStep_b(SW.room34 > 0 ? SW.room34 * MB : ownMono, L, R); MB = 0.5 * (L + R); SB = 0.5 * (L - R); }")
rep("    if (i == ctl->until) { co_yield 0; apply26();", "    if (i == ctl->until) { co_yield 0; apply26(); piano::dampedTop = SW.dampers34 ? 92 : 89;   // Round 34: the dampers' edge\n")
rep("      if (SW.damper31 && piano::damped(n.key) && n.key >= 77) {", "      const int top31 = SW.dampers34 ? 79 : 76;   // Round 34: the taper's octave below the last damped key\n      if (SW.damper31 && piano::damped(n.key) && n.key >= top31 + 1) {")
rep("(n.key - 76) / 12.0), sh = 0.12 / T;", "(n.key - top31) / 12.0), sh = 0.12 / T;")
rep("      if (fir17 && piano::damped(n.key) && !(SW.damper31 >= 4 && n.key >= 77)) piano17::firDamper(*l.v);", "      if (fir17 && piano::damped(n.key) && !(SW.damper31 >= 4 && n.key >= top31 + 1)) piano17::firDamper(*l.v);")

# --- Round 34: one listener through D6, and the cheaper board (switch 47). The listener was two models stitched at 1.2 kHz (the review's
# finding 6), through D6's fundamental. Rung 1 moves the stitch to 2 kHz, so every fundamental to B6 is heard through the one modal
# listener. Rung 2 also stops running the board's modes over 2 kHz (they are sorted by frequency, so it is a bound on the loop, and saves
# their cost), and the listener's high band comes from the strings' drive (round 25's "bite" path), at a gain that keeps rung 1's
# 2-8 kHz level at the player.
rep("  if (verb == \"roomir\") {", """  // Round 34: the board's modes under 2 kHz (they are sorted; if not, the cheaper board is off), and the stitch's filters at 2 kHz
  std::size_t n2k34 = 0; bool sorted34 = true; for (std::size_t i = 0; i < board.m.size(); i++) { if (board.m.f[i] < 2000) n2k34 = i + 1; if (i && board.m.f[i] < board.m.f[i - 1]) sorted34 = false; }
  int listenerAt34 = 0; constexpr double kBite34 = 0.0;   // the drive's gain for rung 2's high band, calibrated below
  auto listener34 = [&](int r) {
    const double hz = r ? 2000.0 : hbHz;
    if (highBand) { xlL.make(fs, hz, false); xlR.make(fs, hz, false); xhL.make(fs, hz, true); xhR.make(fs, hz, true); }
    if (highBand_b) { xlL_b.make(fs, hz, false); xlR_b.make(fs, hz, false); xhL_b.make(fs, hz, true); xhR_b.make(fs, hz, true); }
    const std::size_t was = std::min(board.m.size(), piano15::SmoothDrive15::use34);
    piano15::SmoothDrive15::use34 = r == 2 && sorted34 ? n2k34 : static_cast<std::size_t>(-1);
    for (std::size_t i = std::min(board.m.size(), piano15::SmoothDrive15::use34); i < board.m.size(); i++) if (i >= was || true) { if (r == 2) { board.m.zr[i] = 0; board.m.zi[i] = 0; } }
    listenerAt34 = r; };
  if (verb == \"roomir\") {""")
rep("    if (i == ctl->until) { co_yield 0; apply26();", "    if (i == ctl->until) { co_yield 0; apply26(); if (SW.listener34 != listenerAt34) listener34(SW.listener34);   // Round 34: the listener and the board\n    sd.lower35(SW.drive35 != 0);   // Round 35: the board\'s drive evened from 350 Hz (piano15.h)\n")

# Round 34 (switch 47, continued): the microphones read only the modes run, and rung 2's high band is the drive's.
for e in ("", "_b"):
    rep("for (std::size_t i = 0; i < m.size(); i++) { a += mLr%s[i] * m.zi[i] + mLi%s[i] * m.zr[i]; b += mRr%s[i] * m.zi[i] + mRi%s[i] * m.zr[i]; }" % (e, e, e, e),
        "for (std::size_t i = 0, nU = std::min(m.size(), piano15::SmoothDrive15::use34); i < nU; i++) { a += mLr%s[i] * m.zi[i] + mLi%s[i] * m.zr[i]; b += mRr%s[i] * m.zi[i] + mRi%s[i] * m.zr[i]; }" % (e, e, e, e))
    rep("double hl = hbG%s * xhL%s.step(bite25 ? bite25G * 0.7071 * mono : ownL), hr = hbG%s * xhR%s.step(bite25 ? bite25G * 0.7071 * mono : ownR);" % (e, e, e, e),
        "double hl = hbG%s * xhL%s.step(listenerAt34 == 2 ? bite34G * 0.7071 * mono : bite25 ? bite25G * 0.7071 * mono : ownL), hr = hbG%s * xhR%s.step(listenerAt34 == 2 ? bite34G * 0.7071 * mono : bite25 ? bite25G * 0.7071 * mono : ownR);" % (e, e, e, e))
rep("  int listenerAt34 = 0; constexpr double kBite34 = 0.0;   // the drive's gain for rung 2's high band, calibrated below\n",
    "  int listenerAt34 = 0; double bite34G = 7.99;   // the drive's gain for rung 2's high band: +18 dB keeps rung 1's 2-8 kHz level at the player (the mean of a bass, a middle and a treble figure, which needed 16.7, 17.6 and 19.8); switch 48 overrides it\n")
rep("if (SW.listener34 != listenerAt34) listener34(SW.listener34);", "if (SW.listener34 != listenerAt34) listener34(SW.listener34); if (SW.bite34 > 0) bite34G = SW.bite34;")

# --- Round 34: one smooth hammer law (switch 49): the table hr_s34, written by piano34/hammer34.py, is what plays.
rep("    if (feltK17 * SW.feltK != 1) v.hK3 *= feltK17 * SW.feltK;\n", """    if (SW.hammer34 && !hs34.empty()) {   // Round 34: the smooth law, the table what plays
      const auto h = hs34.find(key); if (h != hs34.end()) { v.hK3 = h->second[0]; v.hP = h->second[1]; v.hAlpha3 = h->second[2]; v.hMass = h->second[3]; v.strikeOverride = h->second[4]; v.recontactHold = true; }
      v.topHard = 0; v.topLight = 0; }
    if (feltK17 * SW.feltK != 1) v.hK3 *= feltK17 * SW.feltK;
""")
rep("""  const auto vt = table("vt_", named("vt=")), hm = table("hm_", named("hm=")), cs = table("cs_", named("cs=")), hr = table("hr_", named("hr="));""",
    """  const auto vt = table("vt_", named("vt=")), hm = table("hm_", named("hm=")), cs = table("cs_", named("cs=")), hr = table("hr_", named("hr="));
  const auto hs34 = table("hr_", "s34");   // Round 34: the smooth hammer law's table""")
rep("if (SW.hammer29 && n.key >= 84 && n.key <= 108)", "if (SW.hammer29 && !SW.hammer34 && n.key >= 84 && n.key <= 108)")

# --- Round 34: the bass's tuning (switch 50): the dispersion's stages, the tuners' stretch, the unisons' detuning.
rep("    if (stretch) v.tuneCents = piano6::stretchCents(key);\n", """    if (stretch) v.tuneCents = piano6::stretchCents(key);
    v.strike35 = SW.strike35;   // Round 35: where the hammer meets the string (piano2.h)
    if (SW.tuning34 >= 1) v.disp34 = 6 + static_cast<int>(std::lround(18 * std::clamp((48.0 - key) / 27.0, 0.0, 1.0)));   // Round 34: the bass's stages
    if (SW.tuning34 >= 2 && key < 60) v.tuneCents = st34[key];   // Round 34: the stretch tuners use
    if (SW.tuning34 >= 3) v.unisonWide = true;   // Round 34: the unisons as the research has them
""")
rep("  auto setup = [&](piano2::Voice& v, int key, int vel) {\n", """  // Round 34: the stretch tuners use, below middle C: each octave matched on the partials they listen to there - the lower note's 6th
  // on the upper's 3rd below C3, its 4th on the upper's 2nd from C3 to C4 - with the strings' own B (piano2.h's, as the voice uses it).
  // (The base matches 2:1, the lower's 2nd on the upper's 1st, so the bass is barely stretched: -2 cents at A0, measured.)
  double st34[128] = {};
  { auto B = [&](int k) { const double Bb = 1.6e-4 * std::pow(1.0e-4 / 1.6e-4, std::clamp((k - 21) / 27.0, 0.0, 1.0));
      return k >= 60 ? std::exp(0.0926 * k - 13.64) : (iBass && k < 48) ? std::max(Bb, piano::inharmonicity(k)) : piano::inharmonicity(k); };
    for (int k = 59; k >= 21; k--) { const double m = k < 48 ? 3.0 : 2.0;
      st34[k] = st34[k + 12] + 1200 * std::log2(std::sqrt(1 + m * m * B(k + 12)) / std::sqrt(1 + 4 * m * m * B(k))); } }
  auto setup = [&](piano2::Voice& v, int key, int vel) {
""")

# --- Round 34: the trims and the voicing from smooth curves (switch 51), piano4's per-key trim table off with them.
rep("  auto trimAt = [&](int key, int vel) {\n    const auto& VT = SW.trims == 2 ? vtSm : SW.trims == 3 ? vtRe : vt;   // Round 26\n",
    """  const auto vtS34 = table("vt_", "s34"), vtS35 = table("vt_", "s35");   // Round 34: the smooth trims; round 35's, fitted on the base to the string's own loudness
  auto trimDb34 = [&](int k) { return SW.tables34 ? 0.0 : piano4::trimDb(k); };   // Round 34: piano4's per-key trim, off with the smooth tables
  auto trimAt = [&](int key, int vel) {
    const auto& VT = SW.tables34 == 2 ? vtS35 : SW.tables34 ? vtS34 : SW.trims == 2 ? vtSm : SW.trims == 3 ? vtRe : vt;   // Round 26 (round 34: the smooth trims; round 35: 51=2, fitted on the base)
""")
s = s
rep("  std::map<int, double> toneSm; { TableIn tsm(\"tables/tone_s23.txt\"); int k; double d; while (tsm >> k >> d) toneSm[k] = d; }   // Round 26: the smoothed voicing\n",
    "  std::map<int, double> toneSm; { TableIn tsm(\"tables/tone_s23.txt\"); int k; double d; while (tsm >> k >> d) toneSm[k] = d; }   // Round 26: the smoothed voicing\n  std::map<int, double> toneS34; { TableIn tsm(\"tables/tone_s34.txt\"); int k; double d; while (tsm >> k >> d) toneS34[k] = d; }   // Round 34: the voicing's smooth curve\n")
rep("{ const auto& TD = SW.tone == 2 ? toneSm : toneDb;", "{ const auto& TD = SW.tables34 ? toneS34 : SW.tone == 2 ? toneSm : toneDb;")

i34 = s.index("  auto trimDb34 = [&](int k)"); j34 = s.index("\n", i34)
s = s[:j34] + s[j34:].replace("piano4::trimDb(", "trimDb34(")

# Round 34's diagnosis (solo 7): the hammers' force on the strings, summed, as the output - so the hammer law can be read through the engine.
rep("      double yv0 = l.v->step(); voice33 += yv0;", "      double yv0 = l.v->step(); voice33 += yv0; hammer34 += l.v->hammerF;")
rep("    double voice33 = 0;   // Round 33: solo 6\n", "    double voice33 = 0, hammer34 = 0;   // Round 33: solo 6; round 34: solo 7\n")
rep("    if (SW.solo == 6) { M = voice33; S = 0; }   // Round 33: the voices' raw bridge force\n", "    if (SW.solo == 6) { M = voice33; S = 0; }   // Round 33: the voices' raw bridge force\n    if (SW.solo == 7) { M = hammer34; S = 0; }   // Round 34: the hammers' force\n    if (SW.solo == 8) { M = 0; for (auto& l : live) M += l.v->strikeAt35 / 0.004; S = 0; }   // Round 35: where each sounding voice is struck (a diagnosis; one voice, the fraction itself)\n")

# after the loop: nothing is reached; the file's end is the coroutine's
i = s.index("  const double work = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();")
s = s[:i] + "}\n"
s = "// GENERATED by make_engine.py from piano25/piano25_render.cpp - do not edit; edit the generator.\n" + s
# Round 31: the bass fill's filters, by point and rung, from piano31/fill31.json (read as the engine is made, so a redesign needs only a build)
F31 = json.load(open(os.path.join(LOB, "piano31", "fill31.json"))); code31 = ["// Round 31: the bass fill's filters, by point and rung (piano31/fill31.json): Hz, Q, dB."]
for mic, nmx in (("playerR", "Pl"), ("audR", "Au")):
    for r in ("1", "2"):
        L = F31[mic]["rungs"][r]; code31.append("static const double f31%s%s[][3] = { %s }; static const int n31%s%s = %d;" % (nmx, r, ", ".join("{ %.4f, %.2f, %.3f }" % tuple(x) for x in L), nmx, r, len(L)))
assert s.count("@@FILL31@@") == 1; s = s.replace("@@FILL31@@", "\n".join(code31))
# --- Round 36 (switch 54): a floor on the board's loss factor. The board's modes draw their loss from 1 to 3 per cent (Ege, Boutillon
# and Rebillat's spread; piano9.h), and the least damped ring on after the attack of whatever plays near them: round 36's map
# (piano36/ringmap36.py) found the strongest ring from C5 to B5 on the modes at 536, 593, 652 and 739 Hz, at 1.0 to 1.3 per cent. A mode
# under the floor (the value, per cent; 0 off) is given the floor, with its output gains scaled so its power is kept (round 29's way),
# so it rings shorter and no quieter - the treble's level and balance kept. Composed with rounds 29 and 33's scales; at once.
rep("  auto applyLoss29 = [&](double X) {", """  // Round 36: the loss floor's factor on mode i's loss (1 if it is over the floor or the floor is off).
  int floor36at = 0; double floor36was = 0;
  auto floor36f = [&](std::size_t i) { if (SW.floor36 <= 0) return 1.0; const double eta = -std::log(r29[i]) * fs / (3.14159265358979323846 * board.m.f[i]); return eta > 0 ? std::max(1.0, SW.floor36 / 100 / eta) : 1.0; };
  auto applyLoss29 = [&](double X) {""")
rep("const double sc29 = 1 + (X - 1) * w, sc = sc29 *", "const double sc29 = (1 + (X - 1) * w) * floor36f(i), sc = sc29 *")
rep("    loss29 = X; low33at = SW.boardLow33; };", "    loss29 = X; low33at = SW.boardLow33; floor36was = SW.floor36; (void)floor36at; };")
rep("if (SW.boardLoss != loss29 || SW.boardLow33 != low33at) applyLoss29(SW.boardLoss);", "if (SW.boardLoss != loss29 || SW.boardLow33 != low33at || SW.floor36 != floor36was) applyLoss29(SW.boardLoss); /* Round 36: and the loss floor */")
# --- Round 37, two diagnoses (switches 57, 58). 57: the halo - the undamped strings from F6 up ringing in sympathy with the board -
# times the value (1 as ever, 0 off); round 36 found its lines at 1668 and 1873 Hz 10 dB stronger on B4 and C5 than on D5 in the
# Whole sound, the lead for the ring the owner hears only there. At once. 58: the board's modes at 536.2 and 560.2 Hz (beside C5's and
# C#5's fundamentals) moved by the value per cent, damping, drive and radiation kept - a test of whether C5's boom is that mode's place
# beside its fundamental (round 36's floor, which changed its damping, was not heard). At once. Neither is a design: 58 names two modes.
rep("(t2 ? hk.step(ringIn34) : hl.step(ringIn34))", "SW.halo37 * (t2 ? hk.step(ringIn34) : hl.step(ringIn34))")
rep("      board.m.pr[i] = r * std::cos(w29[i]); board.m.pi[i] = r * std::sin(w29[i]);",
    "      const double fq37 = board.m.f[i], away37 = SW.centre37 > 0 && std::fabs(fq37 / SW.centre37 - 1) < 0.06 ? (fq37 >= SW.centre37 ? 1 + SW.shift37 / 100 : 1 - SW.shift37 / 100) : 1.0;   /* Round 37's map: with a centre (59), every mode within 6 per cent of it moved away from it */\n      const double wq = w29[i] * (SW.centre37 > 0 ? away37 : (SW.shift37 != 0 && (std::fabs(fq37 - 536.2) < 0.5 || std::fabs(fq37 - 560.2) < 0.5)) ? 1 + SW.shift37 / 100 : 1.0);   /* Round 37's diagnosis */\n      board.m.pr[i] = r * std::cos(wq); board.m.pi[i] = r * std::sin(wq);")
rep("|| SW.floor36 != floor36was) applyLoss29(SW.boardLoss);", "|| SW.floor36 != floor36was || SW.shift37 != shift37was || SW.centre37 != centre37was) applyLoss29(SW.boardLoss);")
rep("  int floor36at = 0; double floor36was = 0;", "  int floor36at = 0; double floor36was = 0, shift37was = 0, centre37was = 0;")
rep("floor36was = SW.floor36; (void)floor36at; };", "floor36was = SW.floor36; shift37was = SW.shift37; centre37was = SW.centre37; (void)floor36at; };")
open(os.path.join(HERE, "engine.cpp"), "w").write(s)
inc = []
for t in TABLES:
    body = open(os.path.join(TAB, t + ".txt")).read()
    inc.append('  { "%s.txt", R"TBL(%s)TBL" },' % (t, body))
# Round 30: the listener averaged over a small sphere (piano30/plate30.py), each point's tables by radius
for t in ("hr_s34", "vt_s34", "tone_s34", "vt_s35"):   # Round 34: the smooth hammer law's table (piano34/hammer34.py)
    body = open(os.path.join(LOB, "piano35" if t.endswith("s35") else "piano34", "tables", t + ".txt")).read()
    inc.append('  { "%s.txt", R"TBL(%s)TBL" },' % (t, body))
for t in ("mic_playerA5", "mic_playerA10", "mic_audA5", "mic_audA10"):
    body = open(os.path.join(LOB, "piano30", "tables", t + ".txt")).read()
    inc.append('  { "%s.txt", R"TBL(%s)TBL" },' % (t, body))
open(os.path.join(HERE, "tables.inc"), "w").write("\n".join(inc) + "\n")
print("engine.cpp", len(s), "tables.inc", len(TABLES))
