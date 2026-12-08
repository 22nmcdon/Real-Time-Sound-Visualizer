// Round 14 of the piano (web/docs/lead-over-bed.md): what round 13's piano13.h does not hold.
#pragma once
#include <cmath>
#include <vector>
#include <complex>
#include <algorithm>
#include "piano13.h"
namespace piano14 {

// 2. The board heard near the bridge in the treble ("colo"). The board's own output (round 12's high band at both listening points)
//    reads every mode through a weight of random sign, so over the modes' overlap its response is a sum of random phasors: its level
//    at any one frequency is Rayleigh-distributed (about 5.6 dB about its mean), and a key whose treble is one or two partials steps
//    by as much as 20 dB from its neighbour. Above about 2 kHz the board's bending waves die within a short distance of the bridge
//    (the research's impedance falloff and its apparent modal density falling to 0.01 a hertz by 2.5 kHz), so what radiates is the
//    drive point's neighbourhood, whose response is a sum of same-signed residues - smooth once the modes overlap. Here each mode's
//    mid weight crossfades, at constant power, from its own to the drive's mean weight (round 13's smoothed m_i, positive) scaled to
//    the same power in its third of an octave: none at lo, all at hi. The side is left alone (the treble's width, which round 13's 4
//    narrows).
struct NearBridge {
  // The mid's response at f (Hz) with every mode driven by its mean weight m: Im z through the resonator z = p z + x.
  static double resp(const piano4::Board4& bd, const std::vector<double>& g, const std::vector<double>& m, double f, double fs) {
    std::complex<double> h = 0; const std::complex<double> e = std::polar(1.0, -2 * piano::kPi * f / fs);
    for (std::size_t i = 0; i < bd.m.size(); i++) {
      const std::complex<double> p(bd.m.pr[i], bd.m.pi[i]);
      h += g[i] * m[i] * (1.0 / (1.0 - p * e) - 1.0 / (1.0 - std::conj(p) * e)) / std::complex<double>(0, 2);
    }
    return std::norm(h);
  }
  void make(piano4::Board4& bd, const std::vector<double>& m, double lo, double hi, double fs) {
    const std::size_t n = bd.m.size(); const std::vector<double> g = bd.gm; std::vector<double> out(n);
    for (std::size_t i = 0; i < n; i++) {
      const double f = bd.m.f[i], a = std::clamp(std::log(f / lo) / std::log(hi / lo), 0.0, 1.0);
      if (a <= 0) { out[i] = g[i]; continue; }
      double eg = 0, em = 0;
      for (std::size_t j = 0; j < n; j++) if (std::fabs(std::log2(bd.m.f[j] / f)) < 1.0 / 6) { eg += g[j] * g[j]; em += m[j] * m[j]; }
      const double c = em > 0 ? std::sqrt(eg / em) : 0.0;
      out[i] = std::sqrt(1 - a) * g[i] + std::sqrt(a) * c * m[i];
    }
    // Same-signed residues add where random ones cancel, so the new response is louder: each third of an octave over lo is brought
    // back to the old response's power there (a 48th-octave grid), twice, the gain read at each mode's own frequency.
    for (int pass = 0; pass < 2; pass++) {
      std::vector<double> fc, gc;
      for (double f = lo * std::pow(2.0, -1.0 / 6); f < 0.45 * fs && f < 16000; f *= std::pow(2.0, 1.0 / 3)) {
        double po = 0, pn = 0; for (int k = 0; k < 16; k++) { const double q = f * std::pow(2.0, (k + 0.5) / 48.0 - 1.0 / 6); po += resp(bd, g, m, q, fs); pn += resp(bd, out, m, q, fs); }
        fc.push_back(f); gc.push_back(pn > 0 ? std::sqrt(po / pn) : 1.0);
      }
      for (std::size_t i = 0; i < n; i++) {
        const double f = bd.m.f[i]; if (f <= lo) continue;
        std::size_t k = 0; while (k + 1 < fc.size() && fc[k + 1] <= f) k++;
        const double t = k + 1 < fc.size() ? std::clamp(std::log(f / fc[k]) / std::log(fc[k + 1] / fc[k]), 0.0, 1.0) : 0.0;
        out[i] *= std::exp((1 - t) * std::log(gc[k]) + t * std::log(gc[std::min(k + 1, fc.size() - 1)]));
      }
    }
    bd.gm = out;
  }
};

// 2. The keyboard tuned as a tuner tunes it ("tune14"): each note's octaves stretched so its fundamental meets the second partial of
//    the note an octave under (round 6's stretchCents, by the voices' own inharmonicity), and the undamped treble's strings (the
//    halo, G#6 to C8) tuned with them. With the voices at equal temperament and the halo too, whether a key's fourth or eighth
//    partial falls within an undamped string's two hertz was an accident of its inharmonicity, and the halo rang 30 dB over the
//    board above 2 kHz on some keys and not their neighbours.
inline void tuneHalo(piano5::HaloKeyed& hk, double fs) {
  for (std::size_t i = 0; i < hk.m.size(); i++) {
    const double r = std::sqrt(hk.m.pr[i] * hk.m.pr[i] + hk.m.pi[i] * hk.m.pi[i]);
    hk.m.f[i] *= std::pow(2.0, piano6::stretchCents(hk.key[i]) / 1200); const double w = 2 * piano::kPi * hk.m.f[i] / fs;
    hk.m.pr[i] = r * std::cos(w); hk.m.pi[i] = r * std::sin(w);
  }
}
// A muted halo string's fade weight (HaloKeyed's w, 0.995 a sample towards nought) falls into the denormal numbers about 3 s after
// it is muted, and every multiply by it is then slow on most processors: with the keyboard stretched, more strings coincide with a
// sounding note and are muted, and the halo cost 2 to 5 per cent of a core more. Every 64 samples a weight under 1e-20 is set to
// nought (it is heading there), and the states with it.
inline void flushHalo(piano5::HaloKeyed& hk) {
  for (std::size_t i = 0; i < hk.m.size(); i++) {
    if (hk.w[i] < 1e-20) hk.w[i] = 0;
    if (std::fabs(hk.m.zr[i]) < 1e-30) hk.m.zr[i] = 0; if (std::fabs(hk.m.zi[i]) < 1e-30) hk.m.zi[i] = 0;
  }
}
// HaloKeyed::mute with the sounding notes at their stretched pitch: a sounding note's own strings, and any halo string within 5
// cents of its first three partials, are left out, as before.
inline void muteTuned(piano5::HaloKeyed& hk, const std::vector<int>& sounding, double cents = 5) {
  std::fill(hk.muted.begin(), hk.muted.end(), 0);
  for (int k : sounding) {
    const double f0 = piano::hzOf(k) * std::pow(2.0, piano6::stretchCents(k) / 1200), B = k >= 60 ? std::exp(0.0926 * k - 13.64) : piano::inharmonicity(k);
    for (std::size_t i = 0; i < hk.m.size(); i++) {
      if (hk.key[i] == k) { hk.muted[i] = 1; continue; }
      for (int n = 1; n <= 3; n++) { const double fn = n * f0 * std::sqrt(1 + B * n * n) / std::sqrt(1 + B); if (std::fabs(1200 * std::log2(hk.m.f[i] / fn)) < cents) hk.muted[i] = 1; }
    }
  }
}

// 3. Round 13's near-field room for the studio alone, cheaper (the research asked under 1 per cent of a core; round 13's
//    cost 4.1, this 1.2 measured alone),
//    and corrected where section F found it wrong. What it does is round 13's (piano13.h's Room13): the floor, five first-order taps fed
//    by the lid's room send by class (table E), a velvet tail from 15 to 80 ms, lows shared. What changed:
//    - the gains are worked out once (round 13 took 22 powers of ten a sample), the buffers are a power of two read by a mask;
//    - the tail runs at a third of the rate: its input low-passed (a Linkwitz-Riley at 4.5 kHz, the treated studio's walls already
//      take its top over 3.5 kHz), its three velvet sums every third sample, linearly interpolated back up and low-passed again;
//    - the floor is fed in phase by the board's upper face over 250 Hz, as section F's first dip (400 to 520 Hz at the audience) says
//      it is heard, and by the lower face in antiphase only under it (research section B's dipole);
//    - the ceiling's send over 1 kHz takes an offset ("ceil=" dB, chosen against section F5 in study14.py).
struct Room14 {
  static constexpr int kN = 16384, kMask = kN - 1, kDec = 3;
  std::vector<piano13::Room13::Tap> taps; double T = 0.5, tailDb = -20, t0 = 0.015, t1 = 0.08, fs = 48000, ceilDb = -4.5;
  int onlyCls = -1; bool noTail = false, noTaps = false; double tailX = 700, lpHz = 5500, emph = 0.6, aEmph = 0, sEmph = 0, floorX = 100, itdScale = 0;
  // The lid's send by class as true shelves (RBJ's, a slope of one): round 13's first-order split leaked a third of the band over 1 kHz
  // past its gain, and a high pass added to the signal does as badly near its corner by its phase.
  struct Shelf { double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, z1 = 0, z2 = 0; bool on = false;
    void make(double fs, double f, double db, bool high) {
      on = std::fabs(db) > 1e-9; if (!on) return;
      const double A = std::pow(10.0, db / 40), w = 2 * piano::kPi * f / fs, c = std::cos(w), al = std::sin(w) / 2 * std::sqrt(2.0), sA = 2 * std::sqrt(A) * al;
      double B0, B1, B2, A0, A1, A2;
      if (high) { B0 = A * ((A + 1) + (A - 1) * c + sA); B1 = -2 * A * ((A - 1) + (A + 1) * c); B2 = A * ((A + 1) + (A - 1) * c - sA);
                  A0 = (A + 1) - (A - 1) * c + sA; A1 = 2 * ((A - 1) - (A + 1) * c); A2 = (A + 1) - (A - 1) * c - sA; }
      else { B0 = A * ((A + 1) - (A - 1) * c + sA); B1 = 2 * A * ((A - 1) - (A + 1) * c); B2 = A * ((A + 1) - (A - 1) * c - sA);
             A0 = (A + 1) + (A - 1) * c + sA; A1 = -2 * ((A - 1) + (A + 1) * c); A2 = (A + 1) + (A - 1) * c - sA; }
      b0 = B0 / A0; b1 = B1 / A0; b2 = B2 / A0; a1 = A1 / A0; a2 = A2 / A0;
    }
    double step(double x) { if (!on) return x; const double y = b0 * x + z1; z1 = b1 * x - a1 * y + z2; z2 = b2 * x - a2 * y; return y; }
  };
  Shelf shH[5], shL[5];   // measuring: one class of tap alone, the tail or the taps left out
  double gLo[5] = {}, gHi[5] = {}, tailLid = 0;
  std::vector<double> feed[5], hiBuf, loBuf; int w = 0, wd = 0, ph = 0;
  double s250 = 0, s1k = 0, s300 = 0, a1k = 0, a250 = 0, a300 = 0, aFl = 0, sFl = 0;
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
    a1k = std::exp(-2 * piano::kPi * 1000 / fs); a250 = std::exp(-2 * piano::kPi * 250 / fs); aFl = std::exp(-2 * piano::kPi * floorX / fs);
    for (int c = 0; c < 5; c++) { shH[c].make(fs, 1000, hf[c], true); shL[c].make(fs, 250, c == 0 ? 0.0 : lf[c], false); } a300 = std::exp(-2 * piano::kPi * tailX * kDec / fs); aEmph = std::exp(-2 * piano::kPi * 2500 * kDec / fs);
    t2.clear();
    for (const auto& t : taps) {
      if (noTaps || (onlyCls >= 0 && t.cls != onlyCls)) continue;
      Tap2 q; q.cls = t.cls; q.aLp = std::exp(-2 * piano::kPi * std::min(t.lpHz, 0.45 * fs) / fs);
      q.gl = t.g * std::pow(10.0, t.ild / 40); q.gr = t.g * std::pow(10.0, -t.ild / 40);
      q.floor3 = t.cls == 0 && t.spread > 0; q.ds = static_cast<int>(std::lround(t.spread * fs));
      const double it = itdScale * t.itd, dl = (t.d + std::max(0.0, -it)) * fs, dr = (t.d + std::max(0.0, it)) * fs;
      q.dl = static_cast<int>(std::floor(dl)); q.fl = dl - q.dl; q.dr = static_cast<int>(std::floor(dr)); q.fr = dr - q.dr;
      if (q.floor3) { q.gl = q.gr = t.g / 3; }
      t2.push_back(q);
    }
    inLp.make(fs, lpHz, false); outL.make(fs, lpHz, false); outR.make(fs, lpHz, false);
    // the velvet sequences at the tail's rate: one impulse a 1/1500 s cell, as round 13's, the weight scaled for the rate
    const double fd = fs / kDec;
    auto rnd = [&]() { seed = seed * 1664525u + 1013904223u; return (seed >> 8) / 16777216.0; };
    auto make1 = [&](std::vector<Imp>& q) {
      q.clear(); const double cell = fd / 1500.0; const double gTail = std::pow(10.0, (tailDb + tailLid) / 20);
      for (double c = t0 * fd; c < t1 * fd; c += cell) {
        const int at = static_cast<int>(c + rnd() * cell); const double t = at / fd;
        double env = std::exp(-6.91 * t / T);
        if (t < t0 + 0.003) env *= (t - t0) / 0.003;
        if (t > t1 - 0.015) env *= std::max(0.0, (t1 - t) / 0.015);
        q.push_back({ at, gTail * env * (rnd() < 0.5 ? -1 : 1) * std::sqrt(cell * kDec / 32.0) });
      }
    };
    make1(seqLow); make1(seqL); make1(seqR);
    if (noTail || onlyCls >= 0) { seqLow.clear(); seqL.clear(); seqR.clear(); }
  }
  double rd(const std::vector<double>& b, int d, double fr) const {
    const double x0 = b[static_cast<std::size_t>((w - d) & kMask)], x1 = b[static_cast<std::size_t>((w - d - 1) & kMask)]; return x0 + fr * (x1 - x0);
  }
  void step(double own, double& L, double& R) {
    sFl = (1 - aFl) * own + aFl * sFl;
    for (int c = 0; c < 5; c++) {
      const double x = c == 0 ? own + (gLo[0] - 1) * sFl : own;   // the floor's lows the lower face's, in antiphase
      feed[c][static_cast<std::size_t>(w)] = shH[c].step(shL[c].step(x));
    }
    double oL = 0, oR = 0;
    for (auto& q : t2) {
      const auto& b = feed[q.cls]; double xl, xr;
      if (q.floor3) { xl = xr = rd(b, q.dl - q.ds, q.fl) + rd(b, q.dl, q.fl) + rd(b, q.dl + q.ds, q.fl); }
      else { xl = rd(b, q.dl, q.fl); xr = rd(b, q.dr, q.fr); }
      q.lpL = (1 - q.aLp) * xl + q.aLp * q.lpL; q.lpR = (1 - q.aLp) * xr + q.aLp * q.lpR; oL += q.gl * q.lpL; oR += q.gr * q.lpR;
    }
    // the tail, every third sample
    const double tin = inLp.step(own);
    if (++ph == kDec) {
      ph = 0; s300 = (1 - a300) * tin + a300 * s300;
      sEmph = (1 - aEmph) * tin + aEmph * sEmph;   // the rate's own losses over 2 kHz (the filters and the interpolation, 2.5 to 3 dB) made up
      loBuf[static_cast<std::size_t>(wd)] = s300; hiBuf[static_cast<std::size_t>(wd)] = tin - s300 + emph * (tin - sEmph);
      double low = 0, hl = 0, hr = 0;
      for (const auto& q : seqLow) low += q.g * loBuf[static_cast<std::size_t>((wd - q.at) & kMask)];
      for (const auto& q : seqL) hl += q.g * hiBuf[static_cast<std::size_t>((wd - q.at) & kMask)];
      for (const auto& q : seqR) hr += q.g * hiBuf[static_cast<std::size_t>((wd - q.at) & kMask)];
      prevL = curL; prevR = curR; curL = low + hl; curR = low + hr; wd = (wd + 1) & kMask;
    }
    const double fr = (ph + 1.0) / kDec;
    L += oL + outL.step(prevL + fr * (curL - prevL)); R += oR + outR.step(prevR + fr * (curR - prevR));
    w = (w + 1) & kMask;
  }
};
}  // namespace piano14
