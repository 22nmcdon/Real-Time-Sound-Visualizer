// Round 15 of the piano (web/docs/lead-over-bed.md): the knock's low thump evened, the room at half rate, and the pedal - a continuous
// damper with its gap, buzz and landing, a shared sympathetic bank at a quarter of the rate, una corda, sostenuto, a voice limit.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
#include "piano14.h"
namespace piano15 {
using piano::kPi;

// 3. The board's drive with a mean path for what lies under a key's own fundamental ("lowmean"). Round 13's SmoothDrive, and one more
//    input: each mode also takes the drive's mean weight (positive, the RMS over the keys, smoothed by a third of an octave) times
//    sumLow, where a voice sends the part of its sound under 0.8 of its fundamental (its attack's thump: nothing of its own partials)
//    and the knock its board share. Round 14's C5 struck the board's 141 and 223 Hz modes through its own drive point 10 dB harder than
//    its neighbours did, which the owner heard as its knock; through the mean weights no key's low thump stands out.
struct SmoothDrive15 {
  piano9::PlateDrive* plate = nullptr; std::vector<double> a, m; double sumX = 0, sumLow = 0;
  static inline std::size_t use34 = static_cast<std::size_t>(-1);   // round 34: the board's modes run, the lowest first (all unless set; the cheaper board)
  // Round 35 (switch 53): the drive evened from 350 Hz, not lo - the board's modes between them driven by each key's own point made
  // the string at the player swing 6 to 9 dB between neighbours there (C5 and C#5 quiet; piano35/after35.py). The crossfade's weights
  // for both are made here and one is chosen at once; the modes' state is kept, so the change is heard as a change of colour, no cut.
  std::vector<double> aBase, aLow35; bool low35 = false;
  void make(piano9::PlateDrive& p, const piano4::Board4& bd, double lo = 1100, double hi = 3000, bool band = false) {
    piano13::SmoothDrive s; s.make(p, bd, lo, hi, band); plate = &p; a = s.a; m = s.m;
    aBase = a; aLow35.assign(a.size(), 0.0); const double lo35 = std::min(lo, 350.0);
    for (std::size_t i = 0; i < a.size(); i++) aLow35[i] = std::clamp(std::log(bd.m.f[i] / lo35) / std::log(hi / lo35), 0.0, 1.0);   // piano13's law from 350 Hz
  }
  void lower35(bool on) { if (on == low35 || aBase.empty()) return; low35 = on; a = on ? aLow35 : aBase; }
  void add(int key, double x) { plate->add(key, x); sumX += x; }
  void addLow(double x) { sumLow += x; }
  void step(piano4::Board4& bd, double& L, double& R) {
    auto& md = bd.m; auto& pl = *plate; double A = 0, B = 0;
    const std::size_t nUse = std::min(md.size(), use34);
    for (std::size_t i = 0; i < nUse; i++) {
      const double* r = pl.B + i * static_cast<std::size_t>(pl.K);
      double in = 0; for (int k = 0; k < pl.K; k++) in += r[k] * pl.bus[static_cast<std::size_t>(k)];
      in = 1e-18 + std::sqrt(1 - a[i]) * in + std::sqrt(a[i]) * m[i] * sumX + m[i] * sumLow;
      const double zr = md.pr[i] * md.zr[i] - md.pi[i] * md.zi[i] + in, zi = md.pr[i] * md.zi[i] + md.pi[i] * md.zr[i];
      md.zr[i] = zr; md.zi[i] = zi; A += bd.gm[i] * zi; B += bd.gs[i] * zi;
    }
    L = bd.scale * A + bd.sScale * B; R = bd.scale * A - bd.sScale * B;
    std::fill(pl.bus.begin(), pl.bus.end(), 0.0); sumX = 0; sumLow = 0;
  }
};

// 4. Round 14's studio (Room14) with its tail's rate a choice: a third (round 14's, 0.6 per cent of a core less) or half ("rmdec=2",
//    the tail low-passed at 9.5 kHz in and out instead of 5.5, so its colour reaches section F's 8 kHz). Otherwise Room14 line for line.
struct Room15 {
  static constexpr int kN = 16384, kMask = kN - 1;
  // Round 21's diagnoses (off: every earlier round to the bit): the early taps, the tail or the shelves and emphasis taken out, the whole scaled.
  static inline bool noTaps = false, noTail = false, noEq = false; static inline double scale = 1.0;
  int dec = 3;
  std::vector<piano13::Room13::Tap> taps; double T = 0.5, tailDb = -20, t0 = 0.015, t1 = 0.08, fs = 48000, ceilDb = -4.5;
  double tailX = 700, lpHz = 5500, emph = 0.6, aEmph = 0, sEmph = 0, floorX = 100, itdScale = 0;
  double gLo[5] = {}, gHi[5] = {}, tailLid = 0;
  piano14::Room14::Shelf shH[5], shL[5];
  std::vector<double> feed[5], hiBuf, loBuf; int w = 0, wd = 0, ph = 0;
  double s300 = 0, a300 = 0, aFl = 0, sFl = 0;
  struct Tap2 { double gl, gr; int dl, dr; double fl, fr; double aLp, lpL = 0, lpR = 0; int cls; bool floor3; int ds; };
  std::vector<Tap2> t2;
  struct Imp { int at; double g; };
  std::vector<Imp> seqLow, seqL, seqR;
  piano12::LR4 inLp, outL, outR; double prevL = 0, prevR = 0, curL = 0, curR = 0;
  void make(double rate, int lidState, uint32_t seed) {
    fs = rate; double hf[5], lf[5]; piano13::Room13::lidSend(lidState, hf, lf, tailLid); hf[1] += ceilDb;
    for (int c = 0; c < 5; c++) { gLo[c] = std::pow(10.0, lf[c] / 20) * (c == 0 ? -1.0 : 1.0); gHi[c] = std::pow(10.0, hf[c] / 20); }
    for (auto& f : feed) f.assign(kN, 0.0);
    hiBuf.assign(kN, 0.0); loBuf.assign(kN, 0.0);
    a300 = std::exp(-2 * kPi * tailX * dec / fs); aEmph = std::exp(-2 * kPi * 2500 * dec / fs); aFl = std::exp(-2 * kPi * floorX / fs);
    for (int c = 0; c < 5; c++) { shH[c].make(fs, 1000, hf[c], true); shL[c].make(fs, 250, c == 0 ? 0.0 : lf[c], false); }
    t2.clear();
    for (const auto& t : taps) {
      Tap2 q; q.cls = t.cls; q.aLp = std::exp(-2 * kPi * std::min(t.lpHz, 0.45 * fs) / fs);
      q.gl = t.g * std::pow(10.0, t.ild / 40); q.gr = t.g * std::pow(10.0, -t.ild / 40);
      q.floor3 = t.cls == 0 && t.spread > 0; q.ds = static_cast<int>(std::lround(t.spread * fs));
      const double it = itdScale * t.itd, dl = (t.d + std::max(0.0, -it)) * fs, dr = (t.d + std::max(0.0, it)) * fs;
      q.dl = static_cast<int>(std::floor(dl)); q.fl = dl - q.dl; q.dr = static_cast<int>(std::floor(dr)); q.fr = dr - q.dr;
      if (q.floor3) { q.gl = q.gr = t.g / 3; }
      t2.push_back(q);
    }
    inLp.make(fs, lpHz, false); outL.make(fs, lpHz, false); outR.make(fs, lpHz, false);
    const double fd = fs / dec;
    auto rnd = [&]() { seed = seed * 1664525u + 1013904223u; return (seed >> 8) / 16777216.0; };
    auto make1 = [&](std::vector<Imp>& q) {
      q.clear(); const double cell = fd / 1500.0; const double gTail = std::pow(10.0, (tailDb + tailLid) / 20);
      for (double c = t0 * fd; c < t1 * fd; c += cell) {
        const int at = static_cast<int>(c + rnd() * cell); const double t = at / fd;
        double env = std::exp(-6.91 * t / T);
        if (t < t0 + 0.003) env *= (t - t0) / 0.003;
        if (t > t1 - 0.015) env *= std::max(0.0, (t1 - t) / 0.015);
        q.push_back({ at, gTail * env * (rnd() < 0.5 ? -1 : 1) * std::sqrt(cell * dec / 32.0) });
      }
    };
    make1(seqLow); make1(seqL); make1(seqR);
  }
  double rd(const std::vector<double>& b, int d, double fr) const {
    const double x0 = b[static_cast<std::size_t>((w - d) & kMask)], x1 = b[static_cast<std::size_t>((w - d - 1) & kMask)]; return x0 + fr * (x1 - x0);
  }
  void step(double own, double& L, double& R) {
    sFl = (1 - aFl) * own + aFl * sFl;
    for (int c = 0; c < 5; c++) { const double x = c == 0 ? own + (gLo[0] - 1) * sFl : own; feed[c][static_cast<std::size_t>(w)] = noEq ? x : shH[c].step(shL[c].step(x)); }
    double oL = 0, oR = 0;
    for (auto& q : t2) {
      const auto& b = feed[q.cls]; double xl, xr;
      if (q.floor3) { xl = xr = rd(b, q.dl - q.ds, q.fl) + rd(b, q.dl, q.fl) + rd(b, q.dl + q.ds, q.fl); }
      else { xl = rd(b, q.dl, q.fl); xr = rd(b, q.dr, q.fr); }
      q.lpL = (1 - q.aLp) * xl + q.aLp * q.lpL; q.lpR = (1 - q.aLp) * xr + q.aLp * q.lpR; oL += q.gl * q.lpL; oR += q.gr * q.lpR;
    }
    const double tin = inLp.step(own);
    if (++ph == dec) {
      ph = 0; s300 = (1 - a300) * tin + a300 * s300; sEmph = (1 - aEmph) * tin + aEmph * sEmph;
      loBuf[static_cast<std::size_t>(wd)] = s300; hiBuf[static_cast<std::size_t>(wd)] = tin - s300 + (noEq ? 0.0 : emph * (tin - sEmph));
      double low = 0, hl = 0, hr = 0;
      for (const auto& q : seqLow) low += q.g * loBuf[static_cast<std::size_t>((wd - q.at) & kMask)];
      for (const auto& q : seqL) hl += q.g * hiBuf[static_cast<std::size_t>((wd - q.at) & kMask)];
      for (const auto& q : seqR) hr += q.g * hiBuf[static_cast<std::size_t>((wd - q.at) & kMask)];
      prevL = curL; prevR = curR; curL = low + hl; curR = low + hr; wd = (wd + 1) & kMask;
    }
    const double fr = (ph + 1.0) / dec;
    const double tl = outL.step(prevL + fr * (curL - prevL)), tr = outR.step(prevR + fr * (curR - prevR));
    L += scale * ((noTaps ? 0.0 : oL) + (noTail ? 0.0 : tl)); R += scale * ((noTaps ? 0.0 : oR) + (noTail ? 0.0 : tr));
    w = (w + 1) & kMask;
  }
};

// 5. The dampers, continuous (the research, piano6/research.md 1c: Lehtonen, Askenfelt and Välimäki 2009; Askenfelt and Jansson). Each
//    voice's damper height is the largest of its key's lift, the sustain pedal's and the sostenuto's, through a lag (15 ms up, 8 down,
//    with a small bounce when it lands). Lifted by a key it is clear of the string; by the pedal, CC64's 0 to 1 is a gap of 0 to 1.2 mm
//    (full pedal about 1 to 1.35 mm), the musical part about 0.3 to 0.7. While the string's swing at the damper line exceeds the gap the
//    felt rubs: the loop's gain and low pass move toward the damped ones by how far over (round 2's damper, piano2.h's gD and lpD),
//    which gives part-pedalling's three stages - free, a fast decay while it rubs, free again under the gap. While it rubs it also
//    buzzes: the swing's clipped excess, differentiated, a little of it in the voice's sound. At a landing (the gap closing on a
//    swinging string) a felt-contact burst goes to the knock, by the swing at contact. The string's swing is the voice's own
//    displacement at the hammer line (Unit::y), followed by its envelope.
struct Damper {
  double h = 1, hv = 0, env = 0, ePrev = 0, buzzLp = 0; bool wasClear = true; int landN = 0; double landAmp = 0; uint32_t seed = 12345u;
  static constexpr double kFullMm = 1.2, kSoft = 0.15;   // the pedal's full gap (mm); the rub's softness, a share of the gap
  static inline bool noBounce = false;   // round 18's diagnosis (off: round 15 to the bit): the damper lands critically damped, no bounce
  // target: 0 resting on the string, 1 the pedal fully down, 10 a key's lift (well clear). Returns the rub q in [0, 1].
  double step(piano2::Voice& v, double target, double fs) {
    // the lag: up fast (15 ms), down a little faster (8 ms) with a bounce, as a damped spring
    const double tau = target > h ? 0.015 : 0.008, w0 = 1 / tau, zeta = target > h || noBounce ? 1.0 : 0.55;
    hv += (w0 * w0 * (target - h) - 2 * zeta * w0 * hv) / fs; h += hv / fs; if (h < 0) { h = 0; hv = noBounce ? 0.0 : -0.3 * hv; }
    double y = 0; for (const auto& st : v.u) if (st.share >= 0.5) y = std::max(y, std::fabs(st.y - st.offset));
    const double a = std::exp(-1.0 / (0.004 * fs)); env = std::max(y, a * env);
    const double gap = h * kFullMm * 1e-3;
    double q;
    if (h < 0.02) q = 1.0;
    else q = std::clamp((env - gap) / (kSoft * gap + 2e-6), 0.0, 1.0);
    const bool clear = q <= 0.0;
    if (wasClear && !clear && h < 0.95) { landN = static_cast<int>(0.008 * fs); landAmp = std::min(1.0, env / 2e-4); }
    wasClear = clear;
    return q;
  }
  double buzz(const piano2::Voice& v, double q, double gapMm) {
    if (q <= 0 || q >= 1) { ePrev = 0; return 0; }
    double y = 0; for (const auto& st : v.u) if (st.share >= 0.5) { y = st.y - st.offset; break; }
    const double gap = gapMm * 1e-3, e = y > gap ? y - gap : y < -gap ? y + gap : 0.0;
    const double d = e - ePrev; ePrev = e; return d;
  }
  double landing(double fs) {   // the felt meeting the string: 8 ms of noise low-passed at 800 Hz, falling
    if (landN <= 0) return 0;
    seed = seed * 1664525u + 1013904223u; const double n = static_cast<int32_t>(seed) / 2147483648.0;
    const double a = 1 - std::exp(-2 * kPi * 800 / fs); buzzLp += a * (n - buzzLp);
    const double env = landN / (0.008 * fs); landN--; return landAmp * env * buzzLp;
  }
};

// 5. The pedal's sympathetic bank, grown from round 6's PedalBank and round 4's halo: A0 to G6, each string's partials under 4 kHz
//    at their own inharmonic frequencies, tuned with the keyboard's stretch (round 14), Bensa's losses (round 6's floors), driven by
//    the board and heard beside it. Shared (one bank for the instrument, never a voice per string) and at a quarter of the rate: its
//    input low-passed at 4.5 kHz (a Linkwitz-Riley), every fourth sample in, its output linearly interpolated back up and low-passed
//    again. Each string's damper is the pedal's and the sostenuto's lift (open over a gap, closed under it: Lehtonen's register free
//    to vibrate), less the keys sounding, whose own strings are their voices'. A closed string dies at 0.5 s (Repp). Its denormals are
//    flushed, as round 14 flushes the halo's.
struct Bank15 {
  static constexpr int kDec = 4;
  static inline double lossScale = 1.0, fc = 0;   // the strings' losses scaled (the voices' own ring longer in the bass); a corner over which the bank's partials couple less
  piano4::Modes m; std::vector<int> key; std::vector<double> norm, w, open, fr; double gain = 0, damp = 0, aLag = 0; int ph = 0;
  double prev = 0, cur = 0; piano12::LR4 inLp, outLp; long n = 0;
  void make(double fs, bool stretch) {
    const double fd = fs / kDec;
    for (int k = 21; k <= 91; k++) {
      const double f0 = piano::hzOf(k) * (stretch ? std::pow(2.0, piano6::stretchCents(k) / 1200) : 1.0);
      const double B = k >= 60 ? std::exp(0.0926 * k - 13.64) : piano::inharmonicity(k), Ls = piano2::lengthOf(k);
      const double b1 = std::max(0.25, 4.4e-3 * f0 - 0.04), b2 = 1.0e-6 * f0 + 1.1e-5;
      for (int nn = 1; nn <= 8; nn++) {
        const double fn = nn * f0 * std::sqrt(1 + B * nn * nn) / std::sqrt(1 + B);
        if (fn > 4000) break;
        m.add(fn, lossScale * (b1 + b2 * (nn * kPi / Ls) * (nn * kPi / Ls)), fd); key.push_back(k); fr.push_back(fn);
      }
    }
    for (std::size_t i = 0; i < m.size(); i++) norm.push_back((1 - std::sqrt(m.pr[i] * m.pr[i] + m.pi[i] * m.pi[i])) * (fc > 0 ? 1 / (1 + std::pow(fr[i] / fc, 2)) : 1.0));
    w.assign(m.size(), 0.0); open.assign(m.size(), 0.0);
    damp = std::exp(-6.91 / (0.5 * fd)); aLag = std::exp(-1 / (0.015 * fd));
    inLp.make(fs, 4500, false); outLp.make(fs, 4500, false);
  }
  // lift by key: 0 closed .. 1 open (the pedal's, the sostenuto's); sounding keys closed here (their voices carry them)
  void set(const std::vector<double>& liftByKey, const std::vector<int>& sounding) {
    for (std::size_t i = 0; i < m.size(); i++) {
      double o = std::clamp((liftByKey[static_cast<std::size_t>(key[i])] - 0.25) / 0.25, 0.0, 1.0);
      for (int k : sounding) if (k == key[i]) o = 0;
      open[i] = o;
    }
  }
  double step(double x) {
    const double xin = inLp.step(x);
    if (++ph == kDec) {
      ph = 0; double y = 0; const double xi = xin + 1e-30;
      for (std::size_t i = 0; i < m.size(); i++) {
        w[i] = aLag * w[i] + (1 - aLag) * open[i];
        const double a = m.pr[i] * m.zr[i] - m.pi[i] * m.zi[i] + w[i] * norm[i] * xi, b = m.pr[i] * m.zi[i] + m.pi[i] * m.zr[i];
        const double d = w[i] > 0.999 ? 1.0 : w[i] < 0.001 ? damp : std::pow(damp, 1 - w[i]);
        m.zr[i] = a * d; m.zi[i] = b * d; y += m.zi[i];
      }
      if ((++n & 63) == 0) for (std::size_t i = 0; i < m.size(); i++) { if (std::fabs(m.zr[i]) < 1e-25) m.zr[i] = 0; if (std::fabs(m.zi[i]) < 1e-25) m.zi[i] = 0; if (w[i] < 1e-20) w[i] = 0; }
      prev = cur; cur = y;
    }
    return gain * outLp.step(prev + (ph + 1.0) / kDec * (cur - prev));
  }
};
}  // namespace piano15
