// Written by fit_trim.py: round 4's per-key level trim, dB, at these keys (interpolated between).
// Raw peak 10 ms RMS at 1 m/s, dB: 21 -30.0, 24 -27.5, 27 -29.4, 30 -30.2, 33 -29.0, 36 -29.2, 39 -28.3, 42 -29.8, 45 -30.3, 48 -31.3, 51 -28.1, 54 -30.7, 57 -29.3, 60 -30.0, 63 -32.9, 66 -35.0, 69 -39.3, 72 -37.3, 75 -40.0, 78 -40.7, 81 -41.3, 84 -43.1, 87 -44.2, 90 -45.4, 93 -49.0, 96 -48.1, 99 -47.8, 102 -48.5, 105 -49.8, 108 -52.9, 108 -52.9
#pragma once
namespace piano4 {
constexpr int kTrimN = 31;
constexpr double kTrimKeys[kTrimN] = { 21, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60, 63, 66, 69, 72, 75, 78, 81, 84, 87, 90, 93, 96, 99, 102, 105, 108, 108 };
constexpr double kTrimDb[kTrimN] = { -8.985, -9.332, -9.465, -9.396, -9.135, -8.693, -8.082, -7.313, -6.397, -5.345, -4.168, -2.878, -1.485, 0.000, 1.565, 3.199, 4.891, 6.630, 7.904, 9.204, 10.517, 11.832, 13.139, 14.425, 15.681, 16.895, 18.055, 19.151, 20.172, 21.105, 21.105 };
inline double trimDb(int key) {
  if (kTrimN == 1 || key <= kTrimKeys[0]) return kTrimDb[0];
  for (int i = 1; i < kTrimN; i++) if (key <= kTrimKeys[i])
    return kTrimDb[i - 1] + (kTrimDb[i] - kTrimDb[i - 1]) * (key - kTrimKeys[i - 1]) / (kTrimKeys[i] - kTrimKeys[i - 1]);
  return kTrimDb[kTrimN - 1];
}
}  // namespace piano4
