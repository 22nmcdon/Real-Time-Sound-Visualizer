// Round 26: the study piano's block API, over engine.cpp (generated from round 25's renderer by make_engine.py).
//
//   init(sampleRate, voices)       the model is written first into scratch() as text (the base's tokens; the page sends them), voices
//                                  replaces its "voices=" limit; any earlier engine is dropped
//   noteOn(key, velocity, offset)  offset: frames into the next process() call
//   noteOff(key, offset), pedal(value 0..1, offset), unaCorda(on, offset)
//   addNote(on, len, key, vel), addPedal(kind, t, value)   a scripted sequence in seconds, as the offline renderer reads one (parity)
//   setSwitch(id, value)           the switches (Sw in engine.cpp), from the next block
//   process(frames)                makes the next frames (at most 4096) into out(), interleaved stereo; returns the pointer
//
// Built for the worklet by build.py (clang's wasm32 target, WASI's libc, as core/wasm/build.py builds the core), and natively for parity.py,
// whose main() below replays a notes file through the same calls in 128-frame blocks.
#include "engine.cpp"

#ifdef __wasm__
#include <cstdlib>
void* operator new(std::size_t n) { void* p = std::malloc(n ? n : 1); if (!p) std::abort(); return p; }
void* operator new[](std::size_t n) { return operator new(n); }
void operator delete(void* p) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete(void* p, std::size_t) noexcept { std::free(p); }
void operator delete[](void* p, std::size_t) noexcept { std::free(p); }
extern "C" void* __cxa_allocate_exception(std::size_t) { std::abort(); }
extern "C" void __cxa_throw(void*, void*, void (*)(void*)) { std::abort(); }
#define EXPORT(name) extern "C" __attribute__((export_name(#name)))
#else
#define EXPORT(name) extern "C"
#endif

namespace {
Ctl* ctl = nullptr; Gen gen{}; long pos = 0; char text[8192];
constexpr double kOpen = 1e9;   // a note still held: its length until the key is let go
double at(int offset) { return static_cast<double>(pos + offset) / ctl->fs; }
}

EXPORT(scratch) char* scratch() { return text; }
EXPORT(init) int init(double fs, int voices) {
  if (gen.h) { gen.h.destroy(); gen.h = nullptr; } delete ctl;
  ctl = new Ctl(); ctl->fs = fs; std::string m = text;
  const auto p = m.find("+voices="); if (p != std::string::npos) { const auto e = m.find('+', p + 1); m.erase(p, e == std::string::npos ? std::string::npos : e - p); }
  if (voices > 0) m += "+voices=" + std::to_string(voices);
  ctl->model = m; ctl->notes.reserve(1 << 16); ctl->pedals.reserve(1 << 14); ctl->out.assign(2 * 4096, 0.0f);
  pos = 0; ctl->from = 0; ctl->until = 0;
  gen = engineRun(ctl); gen.h.resume();   // runs the set-up, to the loop's first yield
  return gen.h.done() ? 0 : 1;            // done already: the set-up ended early (a table missing)
}
EXPORT(noteOn) void noteOn(int key, int vel, int offset) { if (ctl) ctl->notes.push_back(Note{ at(offset), kOpen, key, vel }); }
EXPORT(noteOff) void noteOff(int key, int offset) {
  if (!ctl) return;
  for (auto it = ctl->notes.rbegin(); it != ctl->notes.rend(); ++it)
    if (it->key == key && it->len == kOpen) { it->len = std::max(1.0 / ctl->fs, at(offset) - it->on); return; }
}
EXPORT(pedal) void pedal(double v, int offset) { if (ctl) ctl->pedals.push_back(Pedal{ at(offset), v > 0.5, v, 0 }); }
EXPORT(unaCorda) void unaCorda(int on, int offset) { if (ctl) ctl->pedals.push_back(Pedal{ at(offset), on != 0, on ? 1.0 : 0.0, 1 }); }
EXPORT(addNote) void addNote(double on, double len, int key, int vel) { if (ctl) ctl->notes.push_back(Note{ on, len, key, vel }); }
EXPORT(addPedal) void addPedal(int kind, double t, double v) { if (ctl) ctl->pedals.push_back(Pedal{ t, v > 0.5, v, kind }); }
EXPORT(setSwitch) void setSwitch(int id, double v) {
  if (!ctl) return; Sw& s = ctl->sw; const int i = static_cast<int>(v);
  switch (id) {
    case 0: s.thump = i; break;           case 1: s.thumpNewG = v; break;      case 2: s.knockG = v; break;
    case 3: s.knockPublished = i; break;  case 4: s.ringOff = i; break;        case 5: s.roomOff = i; break;
    case 6: s.earlyOff = i; break;        case 7: s.tailOff = i; break;        case 8: s.duplexOff = i; break;
    case 9: s.trims = i; break;           case 10: s.tone = i; break;          case 11: s.onsetG = v; break;
    case 12: s.feltK = v; break;          case 13: s.mass = v; break;          case 14: s.brightDb = v; break;
    case 15: s.solo = i; break;           case 16: s.fix27 = i; break;
    case 17: s.c5Db = v; break;           case 18: s.cs5Db = v; break;         case 19: s.fillDb = v; break;
    case 20: s.fillHz = v; break;         case 21: s.fillQ = v; break;         case 22: s.impulse = i; break;
    case 23: s.boardLoss = v; break;      case 24: s.hammer29 = i; break;
    case 25: s.roomSeed = v; break;
    case 26: s.bassFill = i; break;       case 27: s.breakBlend = i; break;    case 28: s.damper31 = i; break;
    case 29: s.treble31 = i; break;       case 30: s.roomMove = i; break;
    case 31: s.unison32 = i; break;       case 32: s.trimSplit = i; break;
    case 33: s.cutDb = v; break;          case 34: s.cutHz = v; break;         case 35: s.cutQ = v; break;
    case 36: s.a2Db = v; break;           case 37: s.a3Db = v; break;
    case 38: s.ear = i; break;
    case 39: s.bridge33 = i; break;
    case 40: s.boardLow33 = i; break;
    case 42: s.trimCurve33 = i; break;
    case 44: s.ring34 = v; break;          case 45: s.room34 = v; break;        case 46: s.dampers34 = i; break;
    case 49: s.hammer34 = i; break;
    case 50: s.tuning34 = i; break;
    case 51: s.tables34 = i; break;
    case 52: s.strike35 = i; break;
    case 53: s.drive35 = i; break;
    case 54: s.floor36 = v; break;
    case 57: s.halo37 = v; break;          case 58: s.shift37 = v; break;
    case 59: s.centre37 = v; break;
    case 56: piano2::Voice::react36 = v; break;   // round 36: the bridge's reactive part, times its real part at f0 (0 off), from the next note
    case 55: piano2::Voice::detune36 = v; break;   // round 36, a diagnosis: the unisons' mistuning times this (1 unless given), from the next note
    case 47: s.listener34 = i; break;      case 48: s.bite34 = v; break;
    case 41: piano2::Voice::bridgeN33 = v > 0 ? v : 3.0; break;   // round 33, a diagnosis: the new bridge's corner, times the fundamental (3 unless given), from the next note
    default: break;
  }
}
EXPORT(process) float* process(int frames) {
  if (!ctl || !gen.h || gen.h.done()) return nullptr;
  frames = std::min(frames, 4096); ctl->from = pos; ctl->until = pos + frames; gen.h.resume(); pos += frames;
  return ctl->out.data();
}
EXPORT(voicesSounding) int voicesSounding() { return 0; }

#ifndef __wasm__
// test26.py's side: api MODEL RATE SECONDS NOTES OUT [BLOCK [SWITCHES id=v,...]] - the offline renderer's arguments, replayed through the calls above.
#include <fstream>
int main(int argc, char** argv) {
  if (argc < 6) return 2;
  std::snprintf(text, sizeof text, "%s", argv[1]); const double fs = std::atof(argv[2]), secs = std::atof(argv[3]);
  const int block = argc > 6 ? std::atoi(argv[6]) : 128;
  if (!init(fs, 0)) { std::fprintf(stderr, "init failed\n"); return 2; }
  if (argc > 7) { std::stringstream ss(argv[7]); std::string t; while (std::getline(ss, t, ',')) { const auto e = t.find('='); if (e != std::string::npos) setSwitch(std::atoi(t.substr(0, e).c_str()), std::atof(t.substr(e + 1).c_str())); } }
  std::ifstream in(argv[4]); std::string line;
  std::vector<std::pair<double, std::pair<int, double>>> sw;   // round 33: "switch TIME ID VALUE", applied at the first block starting at or after TIME
  while (std::getline(in, line)) {
    std::istringstream ls(line); std::string first; if (!(ls >> first)) continue;
    if (first == "switch") { double t, v; int id; ls >> t >> id >> v; sw.push_back({t, {id, v}}); }
    else if (first == "pedal" || first == "soft" || first == "sost" || first == "damp") { double t, d; ls >> t >> d; addPedal(first == "soft" ? 1 : first == "sost" ? 2 : first == "damp" ? 3 : 0, t, d); }
    else { double len; int key, vel; ls >> len >> key >> vel; addNote(std::atof(first.c_str()), len, key, vel); }
  }
  const long total = static_cast<long>(secs * fs); std::vector<float> all; all.reserve(static_cast<std::size_t>(total) * 2);
  for (long done = 0; done < total;) { for (const auto& e : sw) if (e.first <= static_cast<double>(done) / fs && e.first > static_cast<double>(done - block) / fs) setSwitch(e.second.first, e.second.second);
    const int n = static_cast<int>(std::min<long>(block, total - done)); const float* o = process(n); all.insert(all.end(), o, o + 2 * n); done += n; }
  std::FILE* f = std::fopen(argv[5], "wb"); std::fwrite(all.data(), sizeof(float), all.size(), f); std::fclose(f);
  return 0;
}
#endif
