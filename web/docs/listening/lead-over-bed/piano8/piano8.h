// Round 8 of the lead-over-bed study's piano (7 Dec): the board regions balanced. Study-only; nothing under core/ includes it.
#pragma once
#include "../piano7/piano7.h"

namespace piano8 {

// Round 7's regions gave each mode at each drive point a weight sqrt2 cos(2 pi (s u + phi)): anywhere from nought to
// 1.41, at random. Where modes are dense (the treble) that averages out across a third of an octave; where they are
// sparse (the bass) a key's band hangs on two or three modes, so one point can all but miss the board's modes near C3's
// fundamental and another find them at full size - C3's fundamental stood 15 dB over its strongest partial. Balanced:
//  - each mode keeps only its sign at each point (+1 or -1, the side of its nodal line the point is on), so every key
//    drives every mode at the base's strength and the regions change only which modes push together and which against;
//  - under 300 Hz every point drives as the base's one point does, all +1. Signs alone still swung a bass key's
//    fundamental against its partials by up to 17 dB (D#1), since there a few modes overlap and their signs decide
//    whether they add or cancel between their peaks; the board's lowest modes are also the longest waves, the least
//    changed from one point to the next. With it the bass's fundamentals stay within a few dB of the base's (RMS 5.8
//    dB key to key, A0 to B4, against 7.4 for signs alone and 8.0 for round 7's regions);
//  - a key takes its nearest point whole, since a blend of two points of opposite sign is a node, a mode lost again.
struct BalancedRegions : piano7::Regions {
  explicit BalancedRegions(const piano4::Board4& bd, double lowSame = 300) : piano7::Regions(bd) {
    for (auto& w : c) for (std::size_t i = 0; i < w.size(); i++) w[i] = bd.m.f[i] < lowSame ? 1.0 : w[i] < 0 ? -1.0 : 1.0;
  }
  static void place(int k, int& a, int& b, double& t) { piano7::Regions::place(k, a, b, t); t = t < 0.5 ? 0.0 : 1.0; }
};

}  // namespace piano8
