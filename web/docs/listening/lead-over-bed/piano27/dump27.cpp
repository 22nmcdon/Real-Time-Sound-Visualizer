// Round 27's (1): every per-key input the string voice takes, A4 to E5, as the render sets a voice up (round 25's setup(), line for line,
// for the base's tokens: phantom, vrange, +d, +i, tune14, hr=lt15; the felt and the trims as the base has them). One line of JSON a key.
//   dump27 KEY VEL HRTABLE
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
#include "piano11.h"
#include "piano12.h"
#include "piano15.h"
#include "piano16.h"
#include "piano17.h"
#include "piano18.h"
#include "piano19.h"
#include "../piano4/trim_table.h"
#include "../piano5/bensa_table.h"
int main(int argc, char** argv) {
  const int key = std::atoi(argv[1]), vel = std::atoi(argv[2]); const double fs = 44100;
  std::map<int, std::vector<double>> hr; { std::ifstream in(argv[3]); std::string line; while (std::getline(in, line)) { std::istringstream ls(line); int k; ls >> k; double x; while (ls >> x) hr[k].push_back(x); } }
  piano2::Voice v;
  v.topT60 = 1.5; v.rigaudB = true; v.topHard = 1.5; v.topLight = 1.0; v.bensa = true; v.bensaShare = piano5::shareOf(key); v.bensaHeard = true;
  v.speedOverride = 0.25 * std::pow(28.0, vel / 127.0); v.phantomOnly = true; v.bassBensa = true; v.bassB = true; v.tuneCents = piano6::stretchCents(key);
  const auto& h = hr[key]; v.hK3 = h[0]; v.hP = h[1]; v.hAlpha3 = h[2]; v.hMass = h[3]; v.strikeOverride = h[4]; v.recontactHold = true;
  v.start(key, vel / 127.0, fs, piano2::Hammer::Fit, false);
  piano17::firDamper(v);
  std::printf("{\"key\":%d,\"f0\":%.4f,\"B\":%.4g,\"strings\":%zu,\"loopLp\":%.6f,\"dispA\":%.5f,\"fitErrCents2\":%.6g,\"fitTo\":%d,\"bensaShare\":%.4f,\"tuneCents\":%.3f,"
              "\"feltK\":%.5g,\"feltP\":%.4f,\"mass\":%.5f,\"strike\":%.5f,\"R\":%.5g,\"speed\":%.4f,\"trimDb\":%.3f,\"units\":[",
              key, v.fitF0, v.fitB, v.u.size(), v.fitLa, v.fitA, v.fitErr, v.fitTo_, v.bensaShare, v.tuneCents, v.felt.K, v.felt.p, v.felt.M, v.strikeOverride, v.R, v.speedOverride, piano4::trimDb(key));
  for (std::size_t i = 0; i < v.u.size(); i++) { const auto& u = v.u[i];
    std::printf("%s{\"nA\":%d,\"nBf\":%d,\"nBb\":%d,\"frac\":%.5f,\"g\":%.7f,\"w\":%.3f,\"share\":%.3f,\"offset\":%.3g}", i ? "," : "", u.nA, u.nBf, u.nBb, u.frac.a, u.g, u.w, u.share, u.offset); }
  // the partials as the loop tunes them against the stiff string's, cents, for the first unit's loop
  std::printf("],\"partialCents\":[");
  const auto& u = v.u[0]; const int n = u.nA + u.nBf + u.nBb;
  for (int m = 1; m <= 12; m++) {
    const double target = m * v.fitF0 * std::sqrt(1 + v.fitB * m * m) / std::sqrt(1 + v.fitB);
    if (target > fs * 0.45) break;
    const double got = piano::GuideVoice::resonance(n, u.frac.a, v.fitA, v.fitLa, m, 2 * piano::kPi * target / fs) * fs / (2 * piano::kPi);
    std::printf("%s%.2f", m > 1 ? "," : "", 1200 * std::log2(got / target));
  }
  std::printf("]}\n");
}
