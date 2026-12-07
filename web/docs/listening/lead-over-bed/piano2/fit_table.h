// Written by fit_hammer.py: the fitted hammer's felt stiffness, log10 of a factor on Chaigne and
// Askenfelt's K, at these keys (interpolated between), each fitted so a strike at 100 touches the
// strings for contactTarget's time. Edit by running the script, not by hand.
// Contact reached, ms (target): 21 4.00 (4.00), 28 4.00 (4.00), 36 4.02 (4.00), 43 3.25 (3.27), 50 2.67 (2.67), 57 2.17 (2.18), 64 1.83 (1.83), 71 1.58 (1.57), 78 1.33 (1.35), 85 1.17 (1.16), 92 0.98 (0.99), 99 0.85 (0.85), 108 0.71 (0.70)
#pragma once
namespace piano2 {
constexpr int kFitN = 13;
constexpr double kFitKeys[kFitN] = { 21, 28, 36, 43, 50, 57, 64, 71, 78, 85, 92, 99, 108 };
constexpr double kFitLog[kFitN] = { -1.4877, -1.5208, -1.1278, -0.6203, -0.7523, -0.6851, -0.7293, -0.9111, -1.0005, -0.9713, -1.2041, -1.1269, -0.9813 };
}  // namespace piano2
