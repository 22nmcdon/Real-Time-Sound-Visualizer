// Round 11's pianos rendered offline: round 10's renderer with how the sound reaches the listener (piano11.h). Before it:
// Round 10's pianos rendered offline. Study-only. Round 9's renderer with the voicing across touch, the bass hammer, the
// bass's bridge share, rank 32 and the direct sound's study, each read from a table in tables/ at run time (so that
// fitting one does not rebuild this and throw every render away); the directory is $PIANO10_TABLES.
//
//   piano11_render render MODEL RATE SECONDS NOTES OUT
//   piano10_render probe  MODEL RATE KEY VELOCITY OUT      one voice's hammer: its force to OUT, its contacts printed
//   piano10_render modes  MODEL RATE                       prints the board's modes: {"f": [...], "eta": [...]}
//   piano10_render phi    MODEL RATE                       prints each key's drive of each mode, A0 to C8: {"phi": [[...], ...]}
//   piano10_render cost     MODEL RATE SECONDS NOTES          prints {"work": seconds}
//
// MODEL is "base" - round 6's base (round 5's best) with p, the same strings struck again, and the knock at its
// original level tapered above C4 by kTaper dB an octave - followed by changes joined with '+':
//   notaper  the knock at its original level everywhere (round 5's t1, round 6's k0)
//   regions  each key drives the board at its own point along its bridge (piano7.h's Regions)
//   balanced with regions: under 300 Hz the base's drive, above it each mode at each point only its sign, each key its
//            nearest point (piano8.h)
//   dense=N  the board's modes above 300 Hz N times as dense, at the same power (piano8.h's densify; a question only)
//   eta2     the board's loss factor flat at 2 per cent, each mode's from 1 to 3 (piano9.h, change 1)
//   alloc    the research's allocation of the 256 modes (piano9.h, change 2)
//   plate=K  each key drives the board through the plate model's table at rank K, 16, 24 or 88 (whole) (change 3)
//   voiced   each key trimmed by voicing9.h, fitted so that it sounds as loud as the base's (change 4)
//   vt=NAME  each key trimmed by tables/vt_NAME.txt, at 40, 80 and 110, linear in the velocity between (round 10, 1)
//   hm=NAME  the bass hammer by tables/hm_NAME.txt: per key its exponent, Stulov's eps and tau0, its felt's log factor (2)
//   hr=NAME  the research's hammer by tables/hr_NAME.txt: per key K (N/m^p), p, alpha (s), mass (kg), strike ratio (round 10's 1b, 2R)
//   cs=NAME  the bridge's prompt stage by tables/cs_NAME.txt, a factor per key (3)
//   plate=32 the plate's table at rank 32 (4)
//   flat=X   X of the board's mean response slope taken out above 300 Hz (2b, found while fitting the hammer)
//   kn=X     round 11's 0: the knock X dB from A0 up, the taper taking over where it is the lower
//   solo=knock  the knock alone (its board and the frame), for measuring its share of the attack
//   dhp      round 11's 1: the direct path high-passed at 500 Hz, not 90 (with dry=X and bd=Y)
//   rad=sg   round 11's 2: the board's radiation after Suzuki and Giordano (piano11.h)
//   mic=NAME round 11's 3: two virtual microphones, the board's per-mode complex weights in tables/mic_NAME.txt
//   lid=open|half|closed  round 11's 4: the lid and the underside (piano11.h), in place of round 7's reflections
//   kp       round 11's 5: the knock placed by key (a level difference and a delay between the channels)
//   dry=X    the string's direct sound X dB, with bd=Y the board's (and all it drives) Y dB (5, a study)
//   seed=N   with regions: round 7's regions with another phase draw (piano8.h's SeededRegions)
//   phantom  the bass's phantom partials (piano2.h's phantomOnly)
//   duplex   the strings' undamped rear lengths (piano7.h's Duplex)
//   refl     the lid, the rim and the floor (piano7.h's Reflections)
//   vrange   touch over 0.25 to 7 m/s (0.25 x 28^(v / 127)), where the base's map runs 0.5 to 6
//   noise    round 2's key and damper noise at a quarter of its level, timed by touch (the optional study)
//   d        the bass's upper partials lose as Bensa et al.'s do (piano2.h's bassBensa)
//   i        the bass's inharmonicity as published, its dispersion fitted over 20 partials (piano2.h's bassB)
// NOTES is a line a note, "onset length key velocity", or "pedal time 0|1".
#include <chrono>
#include <cstring>
#include <map>
#include <cstdio>
#include <fstream>
#include <memory>
#include <sstream>
#include <string>
#include "piano11.h"
#include "piano12.h"
#include "piano15.h"
#include "piano16.h"
#include "piano17.h"
#include "piano18.h"
#include "piano19.h"
#include "plate10_table.h"
#include "voicing9.h"
#include "../piano4/trim_table.h"
#include "../piano5/bensa_table.h"

struct Note { double on, len; int key, vel; };

struct HP2 { double b0, b1, b2, a1, a2, x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  HP2(double fs, double f) { const double w = 2 * piano::kPi * f / fs, al = std::sin(w) / (2 * 0.7071), c = std::cos(w), a0 = 1 + al;
    b0 = (1 + c) / 2 / a0; b1 = -(1 + c) / a0; b2 = (1 + c) / 2 / a0; a1 = -2 * c / a0; a2 = (1 - al) / a0; }
  double step(double x) { const double y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } };

int main(int argc, char** argv) {
  const bool info = argc >= 4 && (std::string(argv[1]) == "modes" || std::string(argv[1]) == "phi" || std::string(argv[1]) == "probe" || std::string(argv[1]) == "keybottom");
  if (argc < 6 && !info) { std::fprintf(stderr, "see the head of piano5_render.cpp\n"); return 2; }
  const std::string verb = argv[1], model = argv[2];
  const double fs = std::atof(argv[3]), secs = info ? 0.0 : std::atof(argv[4]);
  auto has = [&](const char* t) { return model.find(t) != std::string::npos; };
  // Round 5's best, always.
  const bool e1 = true, e2 = false, e3 = true, t1 = true, t2 = true, t3 = true;
  const double kLevel = 1.0;
  const bool pRatios = true, bBass = false;
  const bool taper = !has("notaper"), regions = has("regions"), balanced = has("balanced"), phantom = has("phantom"), duplex = has("duplex"),
             refl = has("refl"), vrange = has("vrange"), noise = has("noise"), dBass = has("+d"), iBass = has("+i");
  const bool soloDry = has("solo=dry"), soloBoard = has("solo=board"), soloHalo = has("solo=halo");
  const double shareFix = -1;
  std::vector<Note> notes;
  struct Pedal { double t; bool down; double val = 0; int kind = 0; }; std::vector<Pedal> pedals;   // kind 0 sustain, 1 una corda, 2 sostenuto, 3 one key's damper dropped (round 16: "damp t key", Lehtonen 2007's string group damped under the pedal)
  if (!info) { std::ifstream in(argv[5]); std::string line;
    while (std::getline(in, line)) {
      std::istringstream ls(line); std::string first; if (!(ls >> first)) continue;
      if (first == "pedal" || first == "soft" || first == "sost" || first == "damp") { Pedal p; double d; ls >> p.t >> d; p.val = d; p.down = d > 0.5; p.kind = first == "soft" ? 1 : first == "sost" ? 2 : first == "damp" ? 3 : 0; pedals.push_back(p); }
      else { Note n; n.on = std::atof(first.c_str()); ls >> n.len >> n.key >> n.vel; notes.push_back(n); }
    } }
  const bool sym = false, vmap = false, restrike = true, stretch = has("+tune14");   // round 14's 2: stretched as a tuner does
  // The knock's taper: the original level to C4, then down kTaper dB an octave (round 7, change 1; the page says why).
  constexpr double kTaper = 2.5;
  auto taperOf0 = [&](int key) { return taper && key > 60 ? std::pow(10.0, -kTaper * (key - 60) / 12.0 / 20.0) : 1.0; };
  // Round 11's 0: the knock cut from A0 up, and where the taper is already lower, the taper (so the knock never rises
  // across the keyboard): at -6 dB it is flat to about D#6 and falls with the taper above.
  double knockCutAll = 1.0;
  auto taperOf = [&](int key) { return std::min(knockCutAll, taperOf0(key)); };
  auto speedOf = [&](int vel) { return vrange ? 0.25 * std::pow(28.0, vel / 127.0) : piano2::hammerSpeedFit(vel / 127.0); };
  std::unique_ptr<piano7::Regions> rg; piano7::Duplex dx(fs); dx.gain = 1.0;
  // Round 16's 2 ("dxg=dB"): the duplex and aliquot lengths' level. Round 7 heard them at the board's own level (each resonator's peak gain
  // one), which made a bed between the partials as loud, pedal up, as the pedal's sympathetic strings make it pedal down: the pedal
  // had nothing to add (Lehtonen 2007's residual rises 5 to 30 dB on Bark bands 1 to 14; round 15's rose 0 to 7). Set below, once the tables' reader is.
  piano7::Reflections rf(fs);
  piano6::PedalBank bank(fs); bank.gain = 1.0;
  auto seSpeed = [](int key, int vel) {
    const double cap = 6.25 + 1.5 * std::clamp((key - 36) / 48.0, 0.0, 1.0);
    return std::min(cap, std::pow(2.0, (vel - 52) / 25.0));
  };
  std::size_t nextPedal = 0; bool pedal = false, pedalWas = false;
  struct Live { int idx; std::unique_ptr<piano2::Voice> v; double g; std::array<double, 32> kb{}; int kw = 0; piano12::KnockKey kk; double tG = 0, tLp = 0, tLp2 = 0;
                 piano15::Damper dmp; piano12::LR4 lowLR, highLR, thLp24; double restPart = 0; double lowLp = 0, lowA = 0, lowB = 0, lowC = 0, lvl = 0, fadeG = 1, gs = 1; bool fading = false; piano14::Room14::Shelf bright, warm, atk; double qs = 0; bool atkOn = false, fundOn = false; piano19::Peak fund; };
  std::vector<Live> live;
  piano4::Board4 board(fs, true, true), knockBoard(fs, true, true);
  { const auto dp = model.find("dense="); if (dp != std::string::npos) piano8::densify(board, std::stoi(model.substr(dp + 6)), fs); }
  piano9::rebuild(board, has("eta2"), has("alloc"), fs);
  if (has("rad=sg")) piano11::shapeRadiation(board, fs, piano11::radiationTarget);
  // Round 10's 2b: the board's radiation flat. Its mean response from the strings' force falls 7.7 dB an octave over
  // 300 Hz to 10 kHz (round 3's weights, 1 / sqrt(f / 300), with a loss rising with frequency; round 9 kept the balance
  // band for band), where a point-driven plate below coincidence radiates a power independent of frequency (Heckl). The
  // slope is measured on this board's own modes, as page10's table does, and X of it taken out above 300 Hz.
  if (has("flat=")) {
    const double X = std::atof(model.substr(model.find("flat=") + 5).c_str());
    std::vector<double> lx, ly;
    for (int b = 0; b < 16; b++) {
      const double fc = 300 * std::pow(2.0, b / 3.0 + 1 / 6.0), lo = fc * std::pow(2.0, -1 / 6.0), hi = fc * std::pow(2.0, 1 / 6.0);
      if (hi > 10000) break;
      double p = 0; for (std::size_t i = 0; i < board.m.size(); i++) if (board.m.f[i] >= lo && board.m.f[i] < hi) {
        const double r = std::sqrt(board.m.pr[i] * board.m.pr[i] + board.m.pi[i] * board.m.pi[i]), eta = -std::log(r) * fs / (piano::kPi * board.m.f[i]);
        p += board.gm[i] * board.gm[i] / (2 * piano::kPi * board.m.f[i] * eta); }
      if (p > 0) { lx.push_back(std::log2(fc)); ly.push_back(10 * std::log10(p / (hi - lo))); }
    }
    double mx = 0, my = 0; for (std::size_t j = 0; j < lx.size(); j++) { mx += lx[j]; my += ly[j]; } mx /= lx.size(); my /= ly.size();
    double sxy = 0, sxx = 0; for (std::size_t j = 0; j < lx.size(); j++) { sxy += (lx[j] - mx) * (ly[j] - my); sxx += (lx[j] - mx) * (lx[j] - mx); }
    const double slope = sxy / sxx;   // dB an octave
    for (std::size_t i = 0; i < board.m.size(); i++) if (board.m.f[i] > 300) {
      const double g = std::pow(10.0, -X * slope * std::log2(board.m.f[i] / 300) / 20);
      board.gm[i] *= g; board.gs[i] *= g; board.gl[i] *= g; board.gr[i] *= g;
    }
    if (verb == "modes") std::fprintf(stderr, "flat: slope %.2f dB/oct\n", slope);
  }
  piano9::PlateDrive plate; const bool voiced = has("voiced");
  // Round 10's tables, by name from the model ("vt=v1" reads tables/vt_v1.txt): a line a key, the key first.
  auto named = [&](const char* tag) { const auto p = model.find(tag); if (p == std::string::npos) return std::string();
    const auto e = model.find('+', p); return model.substr(p + std::strlen(tag), e == std::string::npos ? std::string::npos : e - p - std::strlen(tag)); };
  auto table = [&](const char* prefix, const std::string& name) {
    std::map<int, std::vector<double>> t; if (name.empty()) return t;
    const char* dir = std::getenv("PIANO10_TABLES");
    std::ifstream in(std::string(dir ? dir : "tables") + "/" + prefix + name + ".txt");
    if (!in) { std::fprintf(stderr, "no table %s%s\n", prefix, name.c_str()); std::exit(2); }
    std::string line; while (std::getline(in, line)) { std::istringstream ls(line); int k; if (!(ls >> k)) continue; double x; while (ls >> x) t[k].push_back(x); }
    return t; };
  const auto vt = table("vt_", named("vt=")), hm = table("hm_", named("hm=")), cs = table("cs_", named("cs=")), hr = table("hr_", named("hr="));
  // Round 23's (1): "keyas23=K:J,..." - key K struck with key J's settings (its hammer, treble voicing, loudness trims, thump trim and keybed
  // knock), its strings and pitch its own: the onset of one key on another's body, rendered, for the swap.
  std::map<int, int> keyAs23; if (has("keyas23=")) { std::stringstream ss(named("keyas23=")); std::string t; while (std::getline(ss, t, ',')) { const auto c = t.find(':'); keyAs23[std::atoi(t.substr(0, c).c_str())] = std::atoi(t.substr(c + 1).c_str()); } }
  auto setK = [&](int k) { const auto it = keyAs23.find(k); return it == keyAs23.end() ? k : it->second; };
  // The trim at a velocity: linear between 40, 80 and 110, held beyond them.
  auto trimAt = [&](int key, int vel) {
    const auto it = vt.find(key); if (it == vt.end()) return 0.0; const auto& t = it->second;
    if (vel <= 40) return t[0]; if (vel >= 110) return t[2];
    return vel <= 80 ? t[0] + (t[1] - t[0]) * (vel - 40) / 40.0 : t[1] + (t[2] - t[1]) * (vel - 80) / 30.0; };
  // Round 15's 3: a key's trim smoothed over the seven keys around it (their median), for its thump under its fundamental: the loudness
  // trim makes up a key whose fundamental falls in a dip at the player, and must not lift its attack's thump with it (C5's +7.8 dB
  // between B4's -2.4 and D5's -7.3 was the knock the owner heard).
  auto smoothTrim = [&](int key, int vel) {
    std::vector<double> v; for (int k = key - 3; k <= key + 3; k++) if (k >= 21 && k <= 108) v.push_back(piano4::trimDb(k) + trimAt(k, vel));
    std::nth_element(v.begin(), v.begin() + v.size() / 2, v.end()); return std::pow(10.0, v[v.size() / 2] / 20); };
  const bool dryStudy = has("dry=");
  // Round 11.
  const std::string micName = named("mic="), lidName = named("lid=");
  const bool knockPan = has("+kp"), soloKnock = has("solo=knock");
  std::vector<double> mLr, mLi, mRr, mRi;
  if (!micName.empty()) { const auto t = table("mic_", micName); for (const auto& kv : t) { mLr.push_back(kv.second[0]); mLi.push_back(kv.second[1]); mRr.push_back(kv.second[2]); mRi.push_back(kv.second[3]); } }
  // Where each listening point hears the lid and the underside (the research's geometry), and how far apart it hears the
  // knock by key: the player most (a few dB, up to 0.4 ms), a close pair less, the audience barely.
  piano11::Lid lidL, lidR; const bool lidOn = !lidName.empty();
  if (lidOn) {
    for (auto* l : { &lidL, &lidR }) {
      l->state = lidName == "closed" ? piano11::Lid::Closed : lidName == "half" ? piano11::Lid::Half : piano11::Lid::Open;
      // tables/lid_params.txt: a line a listening point (1 close or none, 2 player, 3 audience): lid delay (s), lid level (dB),
      // spread (s), underside delay (s), underside level (dB), closed cavity (dB), rim shadow (dB), lid high pass (Hz),
      // its stages, closed high shelf (dB, Hz).
      const auto lp = table("lid_", "params"); const int row = micName.rfind("player", 0) == 0 ? 2 : micName.rfind("aud", 0) == 0 ? 3 : 1;
      const auto it = lp.find(row);
      if (it != lp.end()) { const auto& q = it->second; l->lidDelay = q[0]; l->lidLevel = q[1]; l->spread = q[2]; l->underDelay = q[3]; l->underLevel = q[4];
        l->cavityDb = q[5]; l->shadowDb = q[6]; l->lidHpHz = q[7]; l->lidHpOrder = static_cast<int>(q[8]); l->hfClosedDb = q[9]; l->hfClosedHz = q[10]; }
      // "bare": the lid's path with no lid and no underside (the rim's shadow kept), against which the lid's own comb is measured.
      if (lidName == "bare") { l->lidLevel = -300; l->underLevel = -300; }
      l->make(fs);
    } }
  const bool atAud = micName.rfind("aud", 0) == 0, atClose = micName.rfind("close", 0) == 0;
  // Round 12's 1: the board's high band over "hb=" Hz at the listening points (piano12.h), each point's broad directivity gain
  // ("hbd=" dB, the player -4 by default, the others 0) and, with "occ", the player's occlusion by register.
  const bool highBand = has("hb=") && !mLr.empty(); const double hbHz = highBand ? std::atof(named("hb=").c_str()) : 0;
  const bool atPlayer = micName.rfind("player", 0) == 0;
  // Round 13's 3a ("aud6"): the audience's high band 6 dB under, as the player's.
  // Round 15's 2 ("audg=dB"): the audience's high band at its own level, in place of round 13's 6 dB under.
  const double hbG = std::pow(10.0, (has("hbd=") ? std::atof(named("hbd=").c_str()) : atPlayer ? -6.0 : (atAud && has("audg=")) ? std::atof(named("audg=").c_str()) : (atAud && has("+aud6")) ? -6.0 : 0.0) / 20);   // the player 6 dB under: the top of the research's 2 to 6, for its 4 kHz window
  const bool occOn = has("+occ") && atPlayer;
  // Round 13's 4 ("hbw="): the high band's side scaled, narrower than the board's random-sign side, for the mono fold.
  const double hbW = has("hbw=") ? std::atof(named("hbw=").c_str()) : 1.0;
  piano12::LR4 xlL, xlR, xhL, xhR; piano12::Occlusion occ;
  // Round 15's 2 ("tilt=dB"): the point's high band tilted over 3 kHz (a shelf, both ears): the audience's up and the player's down,
  // so that the player hears the treble under the audience at 4 kHz, as the research has it (5 to 12 dB) and round 14 did not.
  piano14::Room14::Shelf tiltL, tiltR, tiltH; if (has("tilt=")) { const double td = std::atof(named(atAud ? "atilt=" : "ptilt=").c_str()); tiltL.make(fs, 3000, td, true); tiltR.make(fs, 3000, td, true); tiltH.make(fs, 3000, td, true); }
  // ... and the undamped strings' ring with it: they radiate through the board, so the point hears their treble as it hears the board's
  // (round 13's phrase took 65 of its 66 dB over 2 kHz at the player from them; unshaded, the player could not hear less of it).
  if (highBand) { xlL.make(fs, hbHz, false); xlR.make(fs, hbHz, false); xhL.make(fs, hbHz, true); xhR.make(fs, hbHz, true); }
  occ.make(fs);
  // Round 12's 3: the knock by key ("kk=" its level in dB, piano12.h), in place of the knock board struck by the hammer's force.
  // Round 16's measure B: "noknock16" silences the keybed's knock (its own bank, shank, tick and board share) and "nolow16" each voice's part
  // under 0.7 of its fundamental, its thump, so that a render less one without them is exactly what they add (the paths are linear).
  const bool noKnock16 = has("+noknock16"), noLow16 = has("+nolow16"), trimNb16 = has("+trimnb16");
  const bool keyKnock = has("kk="); const double kkG = keyKnock && !(noKnock16 && !has("only18=")) ? std::pow(10.0, std::atof(named("kk=").c_str()) / 20) : 0.0, kkBoard = 0.3;
  if (has("kblow=")) piano12::KeybedBank::lowGain = std::atof(named("kblow=").c_str());
  piano12::KeybedBank keybed; keybed.make(fs);
  // The cost study (measure only; the defaults unchanged): each part of the knock by key skipped in turn, and the board reached by
  // four shared modes instead of its own 256.
  const bool kkNoBoard = has("kknob"), kkNoBank = has("kknobank"), kkFew = has("kkbm");
  piano12::KnockKey::noShank = has("kknoshank"); piano12::KnockKey::noTick = has("kknotick");
  // Round 13's base keeps the knock's resonators out of denormals (round 12's cost study): "nodn" takes the guard off.
  if (!has("nodn")) piano12::KnockKey::dn = 1e-30;
  piano12::BoardFew boardFew; boardFew.make(fs); const double kkFewG = has("kkbmg=") ? std::atof(named("kkbmg=").c_str()) : 1.0;
  if (has("tick=")) piano12::KnockKey::tickBase = std::atof(named("tick=").c_str());   // the tick's level at every key (a study's knob)
  // Round 12's 2: the lid rebuilt ("lid12=open|half|closed|removed", piano12.h), its parameters by point from tables/lid12_params.txt
  // (a row a point: image level dB, image delay s, spread s, rim shadow dB, edge Hz, edge dB, leak lows dB, leak highs dB, removed
  // share, removed Hz, underside delay s, underside level dB) and the cavity's gains from tables/lid12_res.txt.
  const std::string lid12Name = named("lid12="); const bool lid12On = !lid12Name.empty();
  piano12::Lid12 l12L, l12R;
  if (lid12On) {
    const auto lp = table("lid12_", "params"); const auto rg = table("lid12_", "res");
    const int row = atPlayer ? 2 : atAud ? 3 : 1;
    for (auto* l : { &l12L, &l12R }) {
      l->state = lid12Name == "closed" ? piano12::Lid12::Closed : lid12Name == "half" ? piano12::Lid12::Half : lid12Name == "removed" ? piano12::Lid12::Removed : piano12::Lid12::Open;
      const auto it = lp.find(row);
      if (it != lp.end()) { const auto& q = it->second; l->imgLevel = q[0]; l->imgDelay = q[1]; l->spread = q[2]; l->shadowDb = q[3]; l->edgeHz = q[4]; l->edgeDb = q[5];
        l->leakLoDb = q[6]; l->leakHiDb = q[7]; l->remK = q[8]; l->remHz = q[9]; l->underDelay = q[10]; l->underLevel = q[11]; }
      const auto ig = rg.find(1); if (ig != rg.end()) for (int i = 0; i < piano12::Lid12::kRes && i < static_cast<int>(ig->second.size()); i++) l->resG[i] = ig->second[static_cast<std::size_t>(i)];
      // Round 13's 3b: at the audience the image spread over 8 taps across 1 to 3.5 ms, so its ~240 Hz cancellation smears ("img8").
      if (has("+img8") && atAud) { l->taps = 8; l->imgDelay = 0.00225; l->spread = 0.00125; }
      l->make(fs);
    }
  }
  // Round 13's 3: the near-field room ("room=living|studio|recital", piano13.h, tables/room_<name>.txt from room13.py), at the
  // player or the audience, its room send by the rebuilt lid's state.
  const std::string roomName = named("room="); const bool roomOn = !roomName.empty() && (atPlayer || atAud);
  piano13::Room13 room;
  // Round 14's 3 ("rm14"): the same room through piano14.h's Room14 - cheaper, the floor in phase over 250 Hz, the ceiling's send moved.
  const bool rm14 = has("+rm14"); piano14::Room14 room14;
  // Round 15's 4 ("rmdec=2"): the same studio through Room15, its tail at half the rate and low-passed at 9.5 kHz (piano15.h).
  const bool rm15 = rm14 && has("rmdec="); piano15::Room15 room15;
  auto roomStep = [&](double x, double& L, double& R) { if (rm15) room15.step(x, L, R); else if (rm14) room14.step(x, L, R); else room.step(x, L, R); };
  if (roomOn) {
    const char* dir = std::getenv("PIANO10_TABLES");
    std::ifstream rin(std::string(dir ? dir : "tables") + "/room_" + roomName + ".txt");
    if (!rin) { std::fprintf(stderr, "no room %s\n", roomName.c_str()); return 2; }
    const int pt = atPlayer ? 2 : 3; std::string line;
    while (std::getline(rin, line)) {
      std::istringstream ls(line); std::string kind; ls >> kind;
      if (kind == "T") { int z; ls >> z >> room.T; }
      else if (kind == "tail") { int q; double g; ls >> q >> g; if (q == pt) room.tailDb = g; }
      else if (kind == "tap") { int q; piano13::Room13::Tap t; double gdb; ls >> q >> t.cls >> t.d >> gdb >> t.lpHz >> t.ild >> t.itd >> t.spread; t.g = std::pow(10.0, gdb / 20); if (q == pt) room.taps.push_back(t); }
    }
    const int ls_ = lid12Name == "half" ? 1 : lid12Name == "closed" ? 2 : lid12Name == "removed" ? 3 : 0;
    room.make(fs, ls_, atPlayer ? 0x51ED270Bu : 0x2545F491u);
    if (rm14) { room14.taps = room.taps; room14.T = room.T; room14.tailDb = room.tailDb; if (has("ceil=")) room14.ceilDb = std::atof(named("ceil=").c_str());
                if (has("rmcls=")) room14.onlyCls = std::atoi(named("rmcls=").c_str()); room14.noTail = has("+rmnotail"); room14.noTaps = has("+rmnotaps"); if (has("tailx=")) room14.tailX = std::atof(named("tailx=").c_str()); if (has("tlp=")) room14.lpHz = std::atof(named("tlp=").c_str()); if (has("flx=")) room14.floorX = std::atof(named("flx=").c_str()); if (has("itds=")) room14.itdScale = std::atof(named("itds=").c_str());
                room14.make(fs, ls_, atPlayer ? 0x51ED270Bu : 0x2545F491u);
                if (rm15) { room15.taps = room.taps; room15.T = room.T; room15.tailDb = room.tailDb; room15.dec = std::atoi(named("rmdec=").c_str());
                            room15.lpHz = room15.dec == 1 ? 20000.0 : room15.dec == 2 ? 9500.0 : 5500.0;   // (round 18: the tail at the full rate, rmdec=1, needs no guard) if (has("ceil=")) room15.ceilDb = std::atof(named("ceil=").c_str());
                            room15.make(fs, ls_, atPlayer ? 0x51ED270Bu : 0x2545F491u); } }
  }
  if (verb == "roomir") {
    // The listening point's response, lid and room, to an impulse in the board's sound (its direct and its own output alike), 0.6 s.
    std::vector<float> ir; const int nn = static_cast<int>(0.6 * fs);
    for (int i = 0; i < nn; i++) {
      const double x = i == 0 ? 1.0 : 0.0; double M = x, S = 0;
      if (lid12On) { const double L = l12L.step(M + S), R = l12R.step(M - S); M = 0.5 * (L + R); S = 0.5 * (L - R); }
      double L = M + S, R = M - S; if (roomOn) roomStep(x, L, R);
      ir.push_back(static_cast<float>(L)); ir.push_back(static_cast<float>(R));
    }
    std::FILE* f = std::fopen(argv[5], "wb"); std::fwrite(ir.data(), sizeof(float), ir.size(), f); std::fclose(f); return 0;
  }
  if (verb == "lidir") {
    // The lid's response at this point: an impulse into one channel's Lid12, 0.5 s out (round 12's tests of the cavity's tail).
    std::vector<float> ir(static_cast<std::size_t>(0.5 * fs));
    for (std::size_t i = 0; i < ir.size(); i++) ir[i] = static_cast<float>(l12L.step(i == 0 ? 1.0 : 0.0));
    std::FILE* f = std::fopen(argv[5], "wb"); std::fwrite(ir.data(), sizeof(float), ir.size(), f); std::fclose(f); return 0;
  }
  const double ildDb = atAud ? 1.0 : atClose ? 2.0 : 3.0, itdMax = atAud ? 0.0 : atClose ? 0.0002 : 0.0004;
  const double gDry = dryStudy ? std::pow(10.0, std::atof(named("dry=").c_str()) / 20) : 1.0, gBoard = dryStudy ? std::pow(10.0, std::atof(named("bd=").c_str()) / 20) : 1.0;
  // Round 14's 2 ("tone=NAME"): each key's treble voiced, as a technician hardens or needles a hammer - two first-order high shelves over
  // 1.2 kHz on the key's voice, half its gain in each (a first-order one moved the share over 2 kHz by a third of its gain), its gain by key from tables/tone_NAME.txt ("key dB"; tone14.py fits it).
  // Round 15's 1 ("bright=dB"): every voice through a high shelf at 1.8 kHz (Bristow-Johnson's, a slope of one) - the whole
  // keyboard's brightness anchored to round 13's (anchor15.py), the same at every velocity, so the growth with touch is kept.
  // ("tonegain=dB", the voicing's two first-order shelves added at every key, was tried first: being broad, they lift the mids that
  // carry the phrase's level as well, and moved its share over 2 kHz by 0.4 dB a decibel.)
  const double brightDb = has("bright=") ? std::atof(named("bright=").c_str()) : 0.0;
  // ... and "warm=dB", a low shelf at 300 Hz on every voice, so that the phrase's centroid can be anchored with its share.
  const double warmDb = has("warm=") ? std::atof(named("warm=").c_str()) : 0.0;
  const double toneAll = has("tonegain=") ? std::atof(named("tonegain=").c_str()) : 0.0;
  std::map<int, double> toneDb; const double toneA = 1 - std::exp(-2 * piano::kPi * 1200 / fs);
  if (has("tone=")) { const char* dir = std::getenv("PIANO10_TABLES"); std::ifstream tin(std::string(dir ? dir : "tables") + "/tone_" + named("tone=") + ".txt");
    if (!tin) { std::fprintf(stderr, "no tone table\n"); return 2; } int k; double d; while (tin >> k >> d) toneDb[k] = d; }
  // Round 14's diagnosis: "spd=" strikes every note at that hammer speed (m/s) whatever its velocity, so a sweep keeps each trim.
  const double spdFix = has("spd=") ? std::atof(named("spd=").c_str()) : 0.0;
  const double feltK17 = has("feltk=") ? std::atof(named("feltk=").c_str()) : 1.0;
  // Round 24's (3a): "onset24=dB", every key's first 30 ms (its voice, so its thump, and its keybed knock) by dB, back to its own level by 40 ms:
  // the inverse of round 23's body23, on every note, so that none stands out.
  const double onset24G = has("onset24=") ? std::pow(10.0, std::atof(named("onset24=").c_str()) / 20) : 1.0;
  auto onset24At = [&](double ta) { return ta < 0.03 ? onset24G : ta < 0.04 ? onset24G + (1 - onset24G) * (ta - 0.03) / 0.01 : 1.0; };
  // Round 24's (3b): "kkt24" the keybed knock's timing by the published law (below), "thumpLp24=Hz" the thump (the voice's part under 0.7 f0)
  // low-passed again at Hz (24 dB an octave), so that it lies where Askenfelt (1993) found the structure's resonances - the soundboard about
  // 100 Hz, the keybed 95 and 330, the rim 250 - and not up to 0.7 f0 and the fundamental's own leak through the split.
  const bool kkT24 = has("+kkt24"); const double thumpLp24 = has("thumplp24=") ? std::atof(named("thumplp24=").c_str()) : 0.0;
  // Round 25's (1) "thump25=G": the thump rebuilt as the structure's response to the hammer's blow, in place of the voice's own part under
  // 0.7 f0. Every voice's contact force (its hammer on its strings, a pulse as long as the contact, growing with the blow) drives one bank of
  // four resonators at the frequencies Askenfelt (1993) found in the bridge's vibration - the soundboard about 100 Hz, the keybed 95 and 330,
  // the rim 250 - whatever the key, heard at the points beside the keybed knock. Their Qs are not published: the soundboard's is its own
  // modes' here (a loss factor about 0.023 near 100 Hz, Q 43), the keybed's the keybed bank's (round 12: Q 15 under 200 Hz, 12 over), the
  // rim's an assumption (10). Each at the same peak gain, since no weights are published. The voice keeps only the split's upper half (its
  // part under 0.7 f0 dropped, as nolow16 does): that part was the blow's own pulse through the strings, which the bank now stands for, and
  // keeping the voice whole would put it back at the key's own trim (+8 dB at C5 against its neighbours'). G is the bank's level.
  const bool thump25 = has("thump25="); const double thump25G = thump25 ? std::atof(named("thump25=").c_str()) : 0.0;
  piano::Biquad th25[4]; { const double f[4] = { 100, 95, 330, 250 }, q[4] = { 43, 15, 12, 10 }; for (int m = 0; m < 4; m++) th25[m] = piano::Biquad::band(fs, f[m], q[m], 1.0); }
  // Round 25's (2) "bite25=G": the board's high band (over hb= Hz) heard from the strings' drive itself, G times, in place of the modal
  // board's own output. Over its modal overlap a plate's mobility tends to the infinite plate's, which is real and flat in frequency (Cremer,
  // Heckl and Petersson), so a partial reaches the air at once; the 256 modes here, each building over 1/(pi f eta) - about 6 ms at 2 to
  // 4 kHz, 13 at 1 to 2 - make the bite swell over 9 ms and more. G is set so the high band's body is as loud as the base's (study25.py).
  const bool bite25 = has("bite25="); const double bite25G = bite25 ? std::atof(named("bite25=").c_str()) : 0.0;
  std::vector<int> body23; double body23G = 1;
  if (has("body23=")) { const std::string b = named("body23="); const auto c = b.find(':'); std::stringstream ss(b.substr(0, c)); std::string t; while (std::getline(ss, t, ',')) body23.push_back(std::atoi(t.c_str())); body23G = std::pow(10.0, std::atof(b.substr(c + 1).c_str()) / 20); }
  const bool kkFlat22 = has("+kkflat22"), thumpSm22 = has("+thumpsm22");
  const double thumpG22 = has("thumpdb22=") ? std::pow(10.0, std::atof(named("thumpdb22=").c_str()) / 20) : 1.0;
  const double hMass21 = has("hmass21=") ? std::atof(named("hmass21=").c_str()) : 1.0, hExp21 = has("hexp21=") ? std::atof(named("hexp21=").c_str()) : 0.0;
  const bool hamNb18 = has("+hamnb18"), toneNb18 = has("+tonenb18"); const double atkHb18 = has("atkhb18=") ? std::atof(named("atkhb18=").c_str()) : 0.0;
  const int only18x = has("only18=") ? std::atoi(named("only18=").c_str()) : 0; auto keyOKx = [&](int k) { return only18x == 0 || k == only18x; };
  // One voice set up as the render sets them (the probe uses it too).
  auto setup = [&](piano2::Voice& v, int key, int vel) {
    v.topT60 = 1.5; v.rigaudB = true; v.topHard = 1.5; v.topLight = 1.0; v.bensa = true;
    if (t3) v.bensaShare = shareFix > 0 ? shareFix : piano5::shareOf(key);
    v.bensaHeard = pRatios;
    if (vmap) v.speedOverride = seSpeed(key, vel);
    if (vrange) v.speedOverride = speedOf(vel);
    if (spdFix > 0) v.speedOverride = spdFix;
    v.phantomOnly = phantom; v.bassBensa = dBass; v.bassB = iBass;
    // "noise6": the key and damper noise 6 dB over round 11's quarter, to hear what the switch does (the update's ladder).
    if (noise) { v.noiseScale = has("noise12") ? 1.0 : has("noise6") ? 0.5 : 0.25; v.noPhantom = true; }   // "noise12": 12 dB over
    if (stretch) v.tuneCents = piano6::stretchCents(key);
    { const auto h = hm.find(key); if (h != hm.end()) { v.hP = h->second[0]; v.hEps = h->second[1]; v.hTau = h->second[2]; v.fitOverride = h->second[3]; } }
    { const auto c = cs.find(key); if (c != cs.end()) v.coupleScale = c->second[0]; }
    { const auto h = hr.find(setK(key)); if (h != hr.end()) { v.hK3 = h->second[0]; v.hP = h->second[1]; v.hAlpha3 = h->second[2]; v.hMass = h->second[3];
                                                       v.strikeOverride = h->second[4]; v.recontactHold = true; } }
    if (hamNb18 && keyOKx(key)) {   // round 18: the key's hammer as its neighbours' (K by its log, the rest by their mean)
      const auto a = hr.find(key - 1), b = hr.find(key + 1);
      if (a != hr.end() && b != hr.end()) { v.hK3 = std::sqrt(a->second[0] * b->second[0]); v.hP = 0.5 * (a->second[1] + b->second[1]); v.hAlpha3 = 0.5 * (a->second[2] + b->second[2]);
                                            v.hMass = 0.5 * (a->second[3] + b->second[3]); v.strikeOverride = 0.5 * (a->second[4] + b->second[4]); }
    }
    if (feltK17 != 1) v.hK3 *= feltK17;
    if (hMass21 != 1) v.hMass *= hMass21;
    if (hExp21 != 0) { v.hK3 *= std::pow(1e-3, -hExp21); v.hP += hExp21; }   // round 17's 3: the brightness control as the felt's stiffness, every hammer's K scaled
  };
  // Round 13's diagnosis of the touch-blind treble: "nooff" puts the unison's strings at one height (their offsets nought), and the
  // probe2 verb writes, a sample a frame, each string's force from the hammer and the voice's force on the bridge, 0.4 s.
  const bool noOff = has("+nooff");
  // Round 13's 2 ("smooth"): the board's drive evened along the bridge over 1.1 kHz (piano13.h); set up once the board and its table are.
  const bool smooth = has("+smooth"); piano15::SmoothDrive15 sd;
  const double offScale = has("offs=") ? std::atof(named("offs=").c_str()) : 1.0;   // the strings' offsets scaled (a mated hammer: smaller)
  if (verb == "probe2") {
    const int key = std::atoi(argv[4]), vel = std::atoi(argv[5]);
    piano2::Voice v; setup(v, key, vel); v.start(key, vel / 127.0, fs, piano2::Hammer::Fit, noise);
    if (noOff) for (auto& st : v.u) st.offset = 0; else if (offScale != 1) for (auto& st : v.u) st.offset *= offScale;
    std::vector<float> fr; const int n = static_cast<int>(0.4 * fs);
    for (int i = 0; i < n; i++) { const double y = v.step(); for (int j = 0; j < 3; j++) fr.push_back(static_cast<float>(j < static_cast<int>(v.Fi.size()) ? v.Fi[static_cast<std::size_t>(j)] : 0.0)); fr.push_back(static_cast<float>(y)); }
    std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(fr.data(), sizeof(float), fr.size(), f); std::fclose(f);
    std::printf("{\"strings\":%d,\"offsets\":[%g,%g,%g]}\n", static_cast<int>(v.u.size()), v.u.size() > 0 ? v.u[0].offset : 0.0, v.u.size() > 1 ? v.u[1].offset : 0.0, v.u.size() > 2 ? v.u[2].offset : 0.0);
    return 0;
  }
  if (verb == "keybottom") {   // round 16's 3: when the key meets the keybed, after the hammer meets the string (s), by the knock's own timing
    const int key = std::atoi(argv[4]), vel = std::atoi(argv[5]); piano12::KnockKey kk; kk.start(key, speedOf(vel), fs);
    std::printf("{\"t0\":%.6f,\"width\":%.6f}\n", kk.t0, kk.width); return 0;
  }
  if (verb == "probe") {
    const int key = std::atoi(argv[4]), vel = std::atoi(argv[5]);
    piano2::Probe pr; piano2::Voice v; setup(v, key, vel);
    v.start(key, vel / 127.0, fs, piano2::Hammer::Fit, noise, &pr);
    for (int i = 0; i < static_cast<int>(0.08 * fs); i++) v.step();
    std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(pr.force.data(), sizeof(float), pr.force.size(), f); std::fclose(f);
    std::printf("{\"M\":%.5f,\"K\":%.4g,\"p\":%.3f,\"vIn\":%.4f,\"vOut\":%.4f,\"peak\":%.4f,\"contacts\":[", v.felt.M, v.felt.K, v.felt.p, pr.vIn, pr.vOut, pr.peak);
    for (std::size_t i = 0; i < pr.contacts.size(); i++) std::printf("%s[%.7f,%.7f]", i ? "," : "", pr.contacts[i].first, pr.contacts[i].second);
    std::printf("]}\n"); return 0;
  }
  { const auto pp = model.find("plate=");
    if (pp != std::string::npos) {
      const int K = std::stoi(model.substr(pp + 6));
      if (K == 16) plate.set(16, plate9::U16, plate9::B16); else if (K == 24) plate.set(24, plate9::U24, plate9::B24);
      else if (K == 32) plate.set(32, plate9::U32, plate9::B32); else plate.set(88, plate9::U88, plate9::B88);
      if (board.m.size() != static_cast<std::size_t>(plate9::kModes)) { std::fprintf(stderr, "plate: the table is for %d modes, the board has %zu\n", plate9::kModes, board.m.size()); return 2; }
    } }
  if (smooth && plate.K) sd.make(plate, board, has("smlo=") ? std::atof(named("smlo=").c_str()) : 1100.0, has("smhi=") ? std::atof(named("smhi=").c_str()) : 3000.0, has("+smband"));   // round 13's 2, once the table is set
  // Round 14's 2 ("colo"): the board heard near the bridge over 1.5 kHz, all of it by 3 kHz ("colo=lo,hi" to move them; piano14.h).
  if (has("+colo") && smooth && plate.K) { piano14::NearBridge nb; double lo = 1500, hi = 3000;
    if (has("colo=")) std::sscanf(named("colo=").c_str(), "%lf,%lf", &lo, &hi); nb.make(board, sd.m, lo, hi, fs); }
  if (smooth && !plate.K) { std::fprintf(stderr, "smooth: no plate table\n"); return 2; }
  if (verb == "modes") {
    std::printf("{\"f\": [");
    for (std::size_t i = 0; i < board.m.size(); i++) std::printf("%s%.6f", i ? ", " : "", board.m.f[i]);
    std::printf("], \"eta\": [");
    for (std::size_t i = 0; i < board.m.size(); i++) {
      const double r = std::sqrt(board.m.pr[i] * board.m.pr[i] + board.m.pi[i] * board.m.pi[i]);
      std::printf("%s%.6f", i ? ", " : "", -std::log(r) * fs / (piano::kPi * board.m.f[i]));
    }
    std::printf("], \"gm\": [");
    for (std::size_t i = 0; i < board.m.size(); i++) std::printf("%s%.8g", i ? ", " : "", board.gm[i] * board.scale);
    std::printf("]}\n"); return 0;
  }
  if (verb == "phi") {
    // Each key's push on each mode, as the renderer gives it: ones for one point; round 7's and 8's regions by their
    // placing; the plate through its rank. The bass's force (below) is not in it: this is the map, not the drive.
    std::unique_ptr<piano7::Regions> r7;
    if (has("regions")) r7 = has("balanced") ? std::make_unique<piano8::BalancedRegions>(board) : std::make_unique<piano7::Regions>(board);
    std::printf("{\"phi\": [");
    for (int key = 21; key <= 108; key++) {
      std::printf("%s[", key > 21 ? ", " : "");
      int a = 0, b = 0; double t = 0;
      if (r7) { if (has("balanced")) piano8::BalancedRegions::place(key, a, b, t); else piano7::Regions::place(key, a, b, t); }
      for (std::size_t i = 0; i < board.m.size(); i++) {
        double w = 1;
        if (r7) w = (1 - t) * r7->c[a][i] + t * r7->c[b][i];
        else if (plate.K) { w = 0; for (int k = 0; k < plate.K; k++) w += plate.U[(key - 21) * plate.K + k] * plate.B[i * plate.K + k]; }
        std::printf("%s%.6g", i ? ", " : "", w);
      }
      std::printf("]");
    }
    std::printf("]}\n"); return 0;
  }
  piano4::Frame fr(fs); piano4::Halo hl(fs); piano5::HaloKeyed hk(fs);
  hl.gain = 0.005; hk.gain = 0.005;
  // Round 25's (2) "halo25=dB": the undamped strings' sympathetic ring (G#6 up, round 4's halo) by dB. Driven by the board's sound, each
  // grows as a resonator at its own frequency does, over its decay time, so its share over 2 kHz grows through a note's first 50 ms; at the
  // player it outgrows the struck string's bite there (with the room, the late part of the bite the diagnosis found).
  if (has("halo25=")) { const double g = std::pow(10.0, std::atof(named("halo25=").c_str()) / 20); hl.gain *= g; hk.gain *= g; }
  if (stretch) piano14::tuneHalo(hk, fs);
  // Round 15's 5: the pedal ("ped15": the continuous dampers, the sustain's level, una corda, sostenuto), the sympathetic bank
  // ("bank15=dB"), a voice limit ("voices=N", the quietest stolen over 5 ms), and the knock's and each key's low thump through the
  // board's mean drive ("lowmean"). Measure tokens: "bucz=" scales the dampers' buzz, "land=" their landing.
  const bool ped15 = has("+ped15"), lowMean = has("+lowmean");
  const bool lpFix17 = has("+lpfix17"), gFix17 = has("+gfix17");
  const bool fir17 = has("+fir17");
  // Round 18's diagnoses: "nodamper18" (no damper falls: every note rings on), "nobounce18" (the damper lands without bouncing),
  // "qsm18=s" (the damper's contact smoothed by a one-pole of s seconds).
  const bool noDamper18 = has("+nodamper18"), noBounce18 = has("+nobounce18");
  // "only18=K": the per-voice diagnoses (no damper, no bounce, the contact smoothed, the trim at the neighbours', no knock, and C5's
  // own below) act on key K alone, so a figure can be heard with one note changed.
  const int only18 = has("only18=") ? std::atoi(named("only18=").c_str()) : 0;
  auto keyOK = [&](int k) { return only18 == 0 || k == only18; };
  const double qSmooth18 = has("qsm18=") ? std::atof(named("qsm18=").c_str()) : 0.0;
  const double qA18 = qSmooth18 > 0 ? 1 - std::exp(-1 / (qSmooth18 * fs)) : 0.0;
  const double rubD19 = has("rubd19=") ? std::atof(named("rubd19=").c_str()) : 1.0;
  // Round 21's diagnoses: the room's parts ("rmnotaps21", "rmnotail21", "rmnoeq21", "rmscale21=x"); the hammer's mass and exponent
  // ("hmass21=x" scales every hammer's mass; "hexp21=dp" adds to its exponent, K rescaled so the force at 1 mm is unchanged).
  piano15::Room15::noTaps = has("+rmnotaps21"); piano15::Room15::noTail = has("+rmnotail21"); piano15::Room15::noEq = has("+rmnoeq21");
  piano15::Room15::scale = has("rmscale21=") ? std::atof(named("rmscale21=").c_str()) : 1.0;
  std::vector<int> fund19; if (has("fund19=")) { std::stringstream fs19(named("fund19=")); std::string t; while (std::getline(fs19, t, ',')) fund19.push_back(std::atoi(t.c_str())); }
  const int vlimit = has("voices=") ? std::atoi(named("voices=").c_str()) : 0;
  const double kBuzz = has("bucz=") ? std::atof(named("bucz=").c_str()) : 0.05, kLand = has("land=") ? std::atof(named("land=").c_str()) : 0.05;
  double pedalVal = 0; bool softOn = false; std::vector<char> sostKey(128, 0), dampKey(128, 0); std::vector<double> liftByKey(128, 0.0);
  if (has("bankl=")) piano15::Bank15::lossScale = std::atof(named("bankl=").c_str()); if (has("bankfc=")) piano15::Bank15::fc = std::atof(named("bankfc=").c_str());
  // Round 16's 2 ("bankpair"): each of the bank's strings a pair (piano16.h).
  const bool bankOn = has("bank15="); piano18::Bank18 bank15; if (bankOn) { if (has("+bankfull18")) bank15.dec = 1; if (has("bankc=")) piano16::Bank16::cMax = std::atof(named("bankc=").c_str()); if (has("banksp=")) piano16::Bank16::spreadDb = std::atof(named("banksp=").c_str());
    if (bank15.dec != piano15::Bank15::kDec) bank15.make18(fs, stretch, has("+bankpair")); else if (has("+bankpair")) bank15.make(fs, stretch); else bank15.piano15::Bank15::make(fs, stretch); bank15.gain = std::pow(10.0, std::atof(named("bank15=").c_str()) / 20); }
  const double aFade = std::exp(-1 / (0.005 * fs));
  const bool noHalo = has("+nohalo");
  if (has("dxg=")) dx.gain = std::pow(10.0, std::atof(named("dxg=").c_str()) / 20);   // round 16's 2, above   // a diagnosis: the halo left out
  long frameN = 0;
  HP2 hpDry(fs, has("dhp") ? 500.0 : bBass ? 60.0 : 90.0);
  piano4::Board4 knockBoardR(fs, true, true);
  knockCutAll = has("kn=") ? std::pow(10.0, std::atof(model.substr(model.find("kn=") + 3).c_str()) / 20) : 1.0;
  // The thump's diagnosis (round 11's update): "nolow" silences the main board's modes under 150 Hz, as heard (mid, side and
  // the listening points' weights), leaving them to ring unheard so nothing else moves.
  if (has("+nolow")) for (std::size_t i = 0; i < board.m.size(); i++) if (board.m.f[i] < 150) {
    board.gm[i] = 0; board.gs[i] = 0; if (i < mLr.size()) { mLr[i] = mLi[i] = mRr[i] = mRi[i] = 0; } }
  if (bBass) for (auto* bd : { &board, &knockBoard }) for (std::size_t i = 0; i < bd->m.size(); i++) if (bd->m.f[i] < 70) bd->gm[i] *= 0.3;
  std::unique_ptr<piano5::SideBound> bound;
  if (e1 || e2) bound = std::make_unique<piano5::SideBound>(fs, e2 ? 10.0 : 6.0);
  constexpr double kKnock = 0.03, kFrameShare = 0.15, kFrameBank = 0.02;   // round 4's
  const double dryG = std::cos(piano::kPi / 4);
  const long total = static_cast<long>(secs * fs);
  std::vector<float> out(static_cast<std::size_t>(total) * 2);
  std::size_t next = 0; std::vector<int> sounding;
  const auto t0 = std::chrono::steady_clock::now();
  for (long i = 0; i < total; i++) {
    const double t = i / fs;
    bool changed = false;
    while (nextPedal < pedals.size() && pedals[nextPedal].t <= t) {
      const auto& pe = pedals[nextPedal++];
      if (pe.kind == 0) { pedal = pe.down; pedalVal = std::clamp(pe.val, 0.0, 1.0); }
      else if (pe.kind == 1) softOn = pe.down;
      else if (pe.kind == 3) { dampKey[static_cast<std::size_t>(std::lround(pe.val))] = 1; changed = true; }
      else {   // sostenuto: pressed, it holds the dampers of the keys down now; released, it lets them all go
        std::fill(sostKey.begin(), sostKey.end(), 0);
        if (pe.down) for (auto& l : live) { const auto& nn = notes[static_cast<std::size_t>(l.idx)]; if (t < nn.on + nn.len) sostKey[static_cast<std::size_t>(l.v->key)] = 1; }
        changed = true;
      }
    }
    if (pedal != pedalWas) { changed = true; pedalWas = pedal; }
    while (next < notes.size() && notes[next].on <= t) {
      const auto& n = notes[next];
      if (restrike) {
        // The same key still sounding: strike its strings again rather than starting a fresh set.
        Live* same = nullptr; for (auto& l : live) if (l.v->key == n.key && !l.v->done) same = &l;
        if (same) {
          same->v->restrike(n.vel / 127.0, spdFix > 0 ? spdFix : vmap ? seSpeed(n.key, n.vel) : speedOf(n.vel));
          // A trim by touch follows the new strike (the strings it struck again are the same ones, louder or softer).
          if (!vt.empty()) { same->g = std::pow(10.0, (piano4::trimDb(n.key) + trimAt(n.key, n.vel)) / 20); same->gs = smoothTrim(n.key, n.vel); }
          if (keyKnock) same->kk.start(n.key, speedOf(n.vel), fs);
          same->idx = static_cast<int>(next); next++; changed = true; continue;
        }
      }
      if (vlimit > 0) {   // the limit: the quietest sounding voice (by its level over the last 20 ms) is faded out over 5 ms
        int count = 0; Live* q = nullptr;
        for (auto& l : live) if (!l.fading && !l.v->done) { count++; if (!q || l.lvl < q->lvl) q = &l; }
        if (count >= vlimit && q) q->fading = true;
      }
      Live l; l.idx = static_cast<int>(next);
      l.v = std::make_unique<piano2::Voice>();
      setup(*l.v, n.key, n.vel);
      if (ped15 && softOn) l.v->hK3 *= 0.8;   // una corda: the felt's less-grooved, softer part
      l.v->start(n.key, n.vel / 127.0, fs, piano2::Hammer::Fit, noise);
      if (ped15 && softOn) {   // ... and the hammer moved across: the last struck string only grazed (the research's 0.1, 1, 1)
        int last = -1; for (std::size_t j = 0; j < l.v->u.size(); j++) if (l.v->u[j].share >= 0.5) last = static_cast<int>(j);
        int struck = 0; for (auto& st : l.v->u) if (st.share >= 0.5) struck++;
        if (struck >= 2 && last >= 0) l.v->u[static_cast<std::size_t>(last)].share = 0.1;
      }
      if (fir17 && piano::damped(n.key)) piano17::firDamper(*l.v);   // round 17's 1: the damper's FIR (piano17.h)
      if (noOff) for (auto& st : l.v->u) st.offset = 0; else if (offScale != 1) for (auto& st : l.v->u) st.offset *= offScale;
      if (keyKnock) l.kk.start(kkFlat22 ? 72 : setK(n.key), speedOf(n.vel), fs);   // round 22's null: every key's knock C5's own ("kkflat22")
      // Round 24's (3b) "kkt24": the key reaches the keybed when Askenfelt and Jansson found it does, against the hammer reaching the string -
      // 12 ms after at 1 m/s, 3 ms before at 5 m/s, linear in the hammer's speed between (as the voice's own laid-on knock already has it) -
      // in place of KnockKey's own law (20 ms after at 0.5 m/s, with it from about 1.9 m/s). The knock cannot come before the note starts in
      // this renderer, so where the law says before (over 4.2 m/s) it comes with it, at most 3 ms out.
      if (keyKnock && kkT24) l.kk.t0 = std::clamp(12.0 - 15.0 * (speedOf(n.vel) - 1.0) / 4.0, 0.0, 35.0) * 1e-3;
      if (thumpLp24 > 0) l.thLp24.make(fs, std::min(thumpLp24, 0.7 * piano::hzOf(n.key)), false);
      { const auto t = toneDb.find(setK(n.key)); double db = (t != toneDb.end() ? t->second : 0.0) + toneAll;
        if (toneNb18 && keyOKx(n.key)) { const auto a = toneDb.find(n.key - 1), b = toneDb.find(n.key + 1); if (a != toneDb.end() && b != toneDb.end()) db = 0.5 * (a->second + b->second) + toneAll; } l.tG = db != 0 ? std::pow(10.0, db / 40) - 1 : 0.0; }   // half the dB in each of two shelves
      if (brightDb != 0) l.bright.make(fs, 1800, brightDb, true);
      if (atkHb18 != 0 && keyOKx(n.key)) { l.atk.make(fs, 2000, atkHb18, true); l.atkOn = true; }   // round 18: the attack's high band cut, 40 ms, faded by 80
      if (warmDb != 0) l.warm.make(fs, 300, warmDb, false);
      if (lowMean) { l.lowLR.make(fs, 0.7 * piano::hzOf(n.key), false); l.highLR.make(fs, 0.7 * piano::hzOf(n.key), true); }
      l.g = std::pow(10.0, (piano4::trimDb(setK(n.key)) + (!vt.empty() ? trimAt(setK(n.key), n.vel) : voiced ? plate9::voicingDb(setK(n.key)) : 0.0)) / 20);
      l.gs = !vt.empty() ? smoothTrim(setK(n.key), n.vel) : l.g;
      if (thumpSm22 && !vt.empty()) {   // round 22's (a): the thump's level a smooth function of key - a cubic through every key's trim at this touch
        double S[4][5] = {};
        for (int k = 21; k <= 108; k++) { const double x = (k - 64.5) / 43.5, y = piano4::trimDb(k) + trimAt(k, n.vel); double p[4] = { 1, x, x * x, x * x * x };
          for (int i = 0; i < 4; i++) { for (int j = 0; j < 4; j++) S[i][j] += p[i] * p[j]; S[i][4] += p[i] * y; } }
        for (int i = 0; i < 4; i++) { int b = i; for (int r = i + 1; r < 4; r++) if (std::fabs(S[r][i]) > std::fabs(S[b][i])) b = r; for (int c = 0; c < 5; c++) std::swap(S[i][c], S[b][c]);
          for (int r = 0; r < 4; r++) if (r != i) { const double f = S[r][i] / S[i][i]; for (int c = 0; c < 5; c++) S[r][c] -= f * S[i][c]; } }
        const double x = (n.key - 64.5) / 43.5; double y = 0, xp = 1; for (int i = 0; i < 4; i++) { y += S[i][4] / S[i][i] * xp; xp *= x; }
        l.gs = std::pow(10.0, y / 20);
      }
      l.gs *= thumpG22;   // (b): the thump lower
      if (trimNb16 && keyOK(n.key)) l.g = l.gs;
      if (std::find(fund19.begin(), fund19.end(), n.key) != fund19.end()) {   // round 19's diagnosis: the trim moved onto the fundamental
        const double db = 20 * std::log10(l.g / l.gs); l.g = l.gs; l.fund.make(fs, piano::hzOf(n.key), db, 4.0); l.fundOn = true; }   // round 16's diagnosis: the whole voice at its neighbours' trim, not only its thump
      live.push_back(std::move(l)); next++; changed = true;
    }
    double mono = 0, kn = 0, knR = 0, fin = 0, xr[piano7::Regions::kPoints] = {}, regDrive[3] = {}, blow25 = 0;
    double kbInL[piano12::KeybedBank::kModes] = {}, kbInR[piano12::KeybedBank::kModes] = {}, kkEL = 0, kkER = 0, bfL[4] = {}, bfR[4] = {};
    for (auto& l : live) {
      const auto& n = notes[static_cast<std::size_t>(l.idx)];
      double qRub = 0, gapMm = 0;   // (the voice's own sound is shelved below, after the damper's buzz)
      if (ped15) {
        // the damper's target: a key down lifts it clear; else the larger of the pedal and the sostenuto
        const bool keyDown = t < n.on + n.len;
        const double target = noDamper18 && keyOK(l.v->key) ? 10.0 : dampKey[static_cast<std::size_t>(l.v->key)] ? 0.0 : keyDown || sostKey[static_cast<std::size_t>(l.v->key)] ? 10.0 : pedalVal;
        piano15::Damper::noBounce = noBounce18 && keyOK(l.v->key);
        qRub = piano::damped(l.v->key) ? l.dmp.step(*l.v, target, fs) : 0.0;
        if (rubD19 != 1 && l.dmp.h >= 0.02) qRub *= rubD19;   // round 19's 3: the rub's depth while the damper hovers (part-pedalling), before the smoothing
        if (qSmooth18 > 0 && keyOK(l.v->key)) { l.qs += qA18 * (qRub - l.qs); qRub = l.qs; }   // (round 19: its coefficient computed once, as a port would)   // round 18's diagnosis: the contact smoothed gapMm = l.dmp.h * piano15::Damper::kFullMm;
        // Round 17's diagnosis: "lpfix17" holds the loop's low pass where it was struck (the damper moves the gain only), "gfix17" the gain.
        for (auto& st : l.v->u) { if (!gFix17) st.g = st.g0 + (st.gD - st.g0) * qRub;
                                  if (st.fq >= 0) st.fq = qRub; else if (!lpFix17) st.lpA = st.lp0 + (st.lpD - st.lp0) * qRub; }
        kn += kLand * l.g * l.dmp.landing(fs);
      } else if (t >= n.on + n.len && !pedal) l.v->release();
      double yv0 = l.v->step();
      if (ped15 && qRub > 0) yv0 += kBuzz * 2 * l.v->R * fs * l.dmp.buzz(*l.v, qRub, gapMm);
      if (brightDb != 0) yv0 = l.bright.step(yv0);
      if (warmDb != 0) yv0 = l.warm.step(yv0);
      if (l.fading) { yv0 *= l.fadeG; l.fadeG *= aFade; if (l.fadeG < 1e-4) l.v->done = true; }
      if (l.tG != 0) { l.tLp += toneA * (yv0 - l.tLp); yv0 += l.tG * (yv0 - l.tLp); l.tLp2 += toneA * (yv0 - l.tLp2); yv0 += l.tG * (yv0 - l.tLp2); }   // round 14's 2: the key's treble voiced
      if (l.fundOn) yv0 = l.fund.step(yv0);
      if (body23G != 1 && std::find(body23.begin(), body23.end(), n.key) != body23.end()) { const double ta = t - n.on; yv0 *= ta < 0.03 ? 1.0 : ta < 0.04 ? 1 + (body23G - 1) * (ta - 0.03) / 0.01 : body23G; }
      if (onset24G != 1) yv0 *= onset24At(t - n.on);
      if (l.atkOn) { const double ta = t - n.on, e = ta < 0.04 ? 1.0 : ta < 0.08 ? (0.08 - ta) / 0.04 : 0.0; const double ys = l.atk.step(yv0); yv0 += e * (ys - yv0); if (ta > 0.1) l.atkOn = false; }
      double lowPart = 0;
      double rest = yv0;
      if (lowMean) {   // round 15's 3: the key's sound split at 0.7 of its fundamental (a Linkwitz-Riley pair, which sums flat): the part
        // under, its thump, trimmed as its neighbours are. Two one-poles at 0.8 let the fundamental through at -8 dB (the loudness fit could
        // not reach what its neighbours' trim then carried); a low pass subtracted from the sound left the thump in the rest by its phase.
        lowPart = l.lowLR.step(yv0); rest = l.highLR.step(yv0);
        if (noLow16 || thump25) lowPart = 0;
        if (thumpLp24 > 0) lowPart = l.thLp24.step(lowPart);   // round 24's (3b): the thump kept under the structure's published resonances
      }
      const double yv = l.g * rest + l.gs * lowPart; mono += yv; regDrive[piano12::Occlusion::bus(l.v->key)] += yv;
      l.lvl = 0.999 * l.lvl + 0.001 * yv * yv;
      if (regions) { int a, b; double tt; if (balanced) piano8::BalancedRegions::place(l.v->key, a, b, tt); else piano7::Regions::place(l.v->key, a, b, tt); xr[a] += 0.7071 * yv * (1 - tt); xr[b] += 0.7071 * yv * tt; }
      // The table is the drive as heard: the bass bridge's map 10 dB lower in mobility, its heavier strings pushing 10 dB
      // harder (plate9.py), so a bass key drives the board about as the base's does.
      if (plate.K) {
        if (smooth && lowMean) {   // ... and it reaches the board through the mean drive, the rest through the key's own
          sd.add(l.v->key, 0.7071 * l.g * rest); sd.addLow(0.7071 * l.gs * lowPart);
        } else if (smooth) sd.add(l.v->key, 0.7071 * yv); else plate.add(l.v->key, 0.7071 * yv);
      }
      // Round 4 left the blow untrimmed; t1 trims it with the strings (and k3, k6 add to it).
      if (keyKnock && l.kk.on && !(noKnock16 && has("only18=") && l.v->key == std::atoi(named("only18=").c_str()))) {
        double pl, pr, el, er; l.kk.step(fs, pl, pr, el, er);
        if (onset24G != 1) { const double g = onset24At(t - n.on); pl *= g; pr *= g; el *= g; er *= g; }
        if (!kkNoBank) for (int m = 0; m < piano12::KeybedBank::kModes; m++) { kbInL[m] += l.kk.w[m] * pl; kbInR[m] += l.kk.w[m] * pr; }
        kkEL += el; kkER += er;
        if (kkFew) { for (int m = 0; m < 4; m++) { const double wgt = piano12::BoardFew::weight(l.v->key, m); bfL[m] += wgt * pl; bfR[m] += wgt * pr; } }
        else if (plate.K && !kkNoBoard) { if (smooth && lowMean) sd.addLow(kkBoard * kkG * 0.5 * (pl + pr)); else if (smooth) sd.add(l.v->key, kkBoard * kkG * 0.5 * (pl + pr)); else plate.add(l.v->key, kkBoard * kkG * 0.5 * (pl + pr)); }
      }
      if (thump25) blow25 += l.v->hammerF;
      const double F = keyKnock ? 0.0 : l.v->hammerF * (t1 ? l.g * kLevel : 1.0) * taperOf(l.v->key);
      const double share = std::clamp((l.v->key - 72) / 36.0, 0.0, 1.0);
      const double Fk = (kKnock + kFrameShare * share) * F;
      if (knockPan) {
        // Placed by key (bass to the left at the player): a level difference of +-ildDb at the ends, and the far channel
        // up to itdMax late, through a short line per voice.
        const double p = (l.v->key - 21) / 87.0 - 0.5, gl = std::pow(10.0, -ildDb * 2 * p / 20), gr = std::pow(10.0, ildDb * 2 * p / 20);
        l.kb[static_cast<std::size_t>(l.kw)] = Fk; const int lag = static_cast<int>(std::lround(itdMax * 2 * std::fabs(p) * fs));
        const double late = l.kb[static_cast<std::size_t>((l.kw - lag + 32) % 32)]; l.kw = (l.kw + 1) % 32;
        kn += gl * (p > 0 ? late : Fk); knR += gr * (p > 0 ? Fk : late);
      } else kn += Fk;
      fin += kFrameBank * F;
    }
    const std::size_t before = live.size();
    live.erase(std::remove_if(live.begin(), live.end(), [](const Live& l) { return l.v->done; }), live.end());
    if (changed || live.size() != before) {
      sounding.clear(); for (auto& l : live) sounding.push_back(l.v->key);
      if (t2) { if (stretch) piano14::muteTuned(hk, sounding); else hk.mute(sounding); }
      if (sym) bank.set(pedal, sounding);
    }
    const double dry = hpDry.step(mono);
    double bl, br, M, S, knockM = 0, ownMono = 0;
    if (e3) {
      double kl, kr;
      if (regions) { if (!rg) {
          const auto sp = model.find("seed=");
          if (sp != std::string::npos) rg = std::make_unique<piano8::SeededRegions>(board, static_cast<uint32_t>(std::stoul(model.substr(sp + 5))));
          else rg = balanced ? std::make_unique<piano8::BalancedRegions>(board) : std::make_unique<piano7::Regions>(board);
        } piano7::stepRegions(board, *rg, xr, bl, br); }
      else if (plate.K) { if (smooth) sd.step(board, bl, br); else plate.step(board, bl, br); }
      else board.step(0.7071 * mono, bl, br);
      const double ownL = bl, ownR = br;   // the board's own output, its radiated power law (round 12's high band)
      ownMono = 0.5 * (ownL + ownR);
      if (!mLr.empty()) {
        // Two virtual microphones: each mode heard at each by its own complex weight (plate11.py's Rayleigh integral over
        // the plate's mode shapes), the quadrature part read from the resonator's other component.
        double a = 0, b = 0; const auto& m = board.m;
        for (std::size_t i = 0; i < m.size(); i++) { a += mLr[i] * m.zi[i] + mLi[i] * m.zr[i]; b += mRr[i] * m.zi[i] + mRi[i] * m.zr[i]; }
        bl = a; br = b;
        if (highBand) {
          double hl = hbG * xhL.step(bite25 ? bite25G * 0.7071 * mono : ownL), hr = hbG * xhR.step(bite25 ? bite25G * 0.7071 * mono : ownR);
          hl = tiltL.step(hl); hr = tiltR.step(hr);
          if (hbW != 1) { const double mid = 0.5 * (hl + hr), side = 0.5 * (hl - hr); hl = mid + hbW * side; hr = mid - hbW * side; }   // round 13's 4
          if (occOn) occ.shelf(hl, hr, occ.gain(regDrive));
          bl = xlL.step(a) + hl; br = xlR.step(b) + hr;
        }
      }
      knockBoard.step(kn, kl, kr);
      double KS = 0;
      if (knockPan) { double kl2, kr2; knockBoardR.step(knR, kl2, kr2); const double KL = 0.5 * (kl + kr), KR = 0.5 * (kl2 + kr2); knockM = 0.5 * (KL + KR); KS = 0.5 * (KL - KR); }
      else knockM = 0.5 * (kl + kr);
      M = 0.5 * (bl + br) + knockM; S = 0.5 * (bl - br) + KS;
      if (keyKnock) {
        double kL = 0, kR = 0; if (!kkNoBank) keybed.step(kbInL, kbInR, kL, kR);
        if (kkFew) { double fl, fr; boardFew.step(bfL, bfR, fl, fr); kL += kkFewG * kkBoard * fl; kR += kkFewG * kkBoard * fr; }
        kL = kkG * (kL + kkEL); kR = kkG * (kR + kkER);
        knockM = 0.5 * (kL + kR); M += knockM; S += 0.5 * (kL - kR);
      }
      if (thump25) { double y = 0; for (auto& b : th25) y += b.step(blow25); M += thump25G * y; }
    } else {
      board.step(0.7071 * mono + kn, bl, br); M = 0.5 * (bl + br); S = 0.5 * (bl - br);
    }
    const double dryPart = dryG * dry, framePart = fr.step(fin);
    if (stretch && (frameN++ & 63) == 0) piano14::flushHalo(hk);
    if (bankOn && (changed || (i & 63) == 0)) {
      for (int k = 21; k <= 108; k++) liftByKey[static_cast<std::size_t>(k)] = std::max(pedalVal, sostKey[static_cast<std::size_t>(k)] ? 1.0 : 0.0);
      bank15.set(liftByKey, sounding);
    }
    const double bankPart = bankOn ? bank15.step(0.5 * (bl + br) + knockM) : 0.0;
    const double haloPart = tiltH.step(bankPart + (noHalo ? 0.0 : (t2 ? hk.step(0.5 * (bl + br)) : hl.step(0.5 * (bl + br))) + (sym ? bank.step(0.5 * (bl + br) + knockM) : 0.0)));
    const double boardM = M;
    if (dryStudy) { M = gDry * dryPart + gBoard * (M + framePart + haloPart + (duplex ? dx.step(0.5 * (bl + br)) : 0.0)); }
    else M += dryPart + framePart + haloPart + (duplex ? dx.step(0.5 * (bl + br)) : 0.0);
    if (bound && mLr.empty() && !knockPan) { bound->read(M, S); S = bound->side(board); }   // with e3 the knock's board has no S to bound
    else if (bound && mLr.empty()) { const double ks = S - 0.5 * (bl - br); bound->read(M, S); S = bound->side(board) + ks; }
    if (dryStudy) S *= gBoard;   // the side is the board's, recomputed by the bound, so scaled after it
    // The diagnostic solos: one part, everything else silent (the bound still reads the whole).
    if (soloDry) { M = dryPart; S = 0; }
    else if (soloBoard) { M = boardM + framePart; }
    else if (soloHalo) { M = haloPart; S = 0; }
    else if (soloKnock) { M = knockM + framePart; S = 0; }
    if (lid12On) { const double L = l12L.step(M + S), R = l12R.step(M - S); M = 0.5 * (L + R); S = 0.5 * (L - R); }
    else if (lidOn) { const double L = lidL.step(M + S), R = lidR.step(M - S); M = 0.5 * (L + R); S = 0.5 * (L - R); }
    else if (refl) rf.step(M, S);
    if (roomOn) { double L = M + S, R = M - S; roomStep(ownMono, L, R); M = 0.5 * (L + R); S = 0.5 * (L - R); }
    out[static_cast<std::size_t>(i) * 2] = static_cast<float>((M + S) * 0.004);
    out[static_cast<std::size_t>(i) * 2 + 1] = static_cast<float>((M - S) * 0.004);
  }
  const double work = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
  if (verb == "cost") { std::printf("{\"work\":%.5f}\n", work); return 0; }
  std::FILE* f = std::fopen(argv[6], "wb"); std::fwrite(out.data(), sizeof(float), out.size(), f); std::fclose(f);
  return 0;
}
