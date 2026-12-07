// Written by fit_bensa.py: the share of Bensa et al.'s losses the string takes, by key (interpolated between).
// Fall reached, dB/s (target): 84 42 (42), 90 61 (61), 96 90 (90), 102 120 (120), 108 100 (160)
#pragma once
namespace piano5 {
constexpr int kShareN = 5;
constexpr double kShareKeys[kShareN] = { 84, 90, 96, 102, 108 };
constexpr double kShare[kShareN] = { 0.5172, 0.5202, 0.3078, 0.2541, 0.2515 };
inline double shareOf(int key) {
  if (kShareN == 1 || key <= kShareKeys[0]) return kShare[0];
  for (int i = 1; i < kShareN; i++) if (key <= kShareKeys[i])
    return kShare[i - 1] + (kShare[i] - kShare[i - 1]) * (key - kShareKeys[i - 1]) / (kShareKeys[i] - kShareKeys[i - 1]);
  return kShare[kShareN - 1];
}
}  // namespace piano5
