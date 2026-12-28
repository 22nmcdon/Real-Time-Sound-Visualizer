// The picture's own sources, ported from web/scope.html (stage 4): the
// phosphor grid the photocell reads, the beam's moments for roundness, the
// picture meter (coverage, change, novelty and the verdict), the drawn pair's
// direction, the photocell's slewed reading, and boredom.
// `phosphor`, `makeMoments`, `makePictureMeter`, `shapeOfPair`, `photoStep`
// and `pictureStep`.
//
// What differs from the page, and why, so nobody goes looking:
//
// - What feeds the grid. The page deposits the renderer's own segment walks -
//   the X-Y figure, each Y-T polyline, the peak bars - in canvas pixels, and
//   the grid is mapped through the graticule's rectangle (`plot`). Here the
//   rectangle is handed in with each segment's owner, and what is walked is
//   whoever's business owns the picture; this piece is the arithmetic, held
//   to the page's with segments both are given.
// - The page's grids are Float32Arrays, so every cell is rounded to a float
//   each time it is written. So are these, written the same way, since a
//   difference in the last bit of a cell is a difference in coverage.
// - The time is handed in. The page's deposit times itself to report its
//   cost; nothing here reads a clock.

#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <string>
#include <vector>

#include "scope/loop.h"       // kPhosphorN, kPhotoReach
#include "scope/wave.h"  // jsHypot, as V8 computes it

namespace scope {

constexpr int kBeamK = 8;       // BEAM_K: the beam's steps, which a shaded segment's level is out of

// makeMoments: the beam's path as running second moments, for roundness.
class Moments {
 public:
  // The exact integrals along a straight segment, weighted by its length and
  // by how brightly it was drawn.
  void add(double x0, double y0, double x1, double y1, double level) {
    const double len = jsHypot({ x1 - x0, y1 - y0 }) * level;
    if (!(len > 0)) return;
    w_ += len;
    sx_ += len * (x0 + x1) / 2;
    sy_ += len * (y0 + y1) / 2;
    sxx_ += len * (x0 * x0 + x0 * x1 + x1 * x1) / 3;
    syy_ += len * (y0 * y0 + y0 * y1 + y1 * y1) / 3;
    sxy_ += len * (2 * x0 * y0 + x0 * y1 + x1 * y0 + 2 * x1 * y1) / 6;
  }
  void scale(double k) { w_ *= k; sx_ *= k; sy_ *= k; sxx_ *= k; syy_ *= k; sxy_ *= k; }
  void clear() { w_ = sx_ = sy_ = sxx_ = syy_ = sxy_ = 0; }
  // sqrt(smallest / largest) of the spread, a floor under the largest so
  // that a figure shrinking to nothing is a slope and not a cliff.
  double roundness() const {
    if (!(w_ > 1e-9)) return 0;
    const double mx = sx_ / w_, my = sy_ / w_;
    const double vxx = sxx_ / w_ - mx * mx, vyy = syy_ / w_ - my * my, vxy = sxy_ / w_ - mx * my;
    const double middle = (vxx + vyy) / 2;
    const double split = std::sqrt(std::pow((vxx - vyy) / 2, 2) + vxy * vxy);
    // Math.max's, which keeps a NaN where std::fmax would drop it: a path of
    // samples far past full scale has spreads too large to subtract.
    const auto atLeast0 = [](double v) { return std::isnan(v) ? v : v > 0 ? v : 0; };
    return std::sqrt(atLeast0(middle - split) / (atLeast0(middle + split) + 0.002));
  }

 private:
  double w_ = 0, sx_ = 0, sy_ = 0, sxx_ = 0, syy_ = 0, sxy_ = 0;
};

// The graticule's rectangle in canvas pixels, which the grid lies over.
struct Plot { double x = 0, y = 0, w = 1, h = 1; };

// phosphor: what the phosphor would hold, 64 by 64 over the graticule.
class Phosphor {
 public:
  using Grid = std::array<float, kPhosphorN * kPhosphorN>;
  Phosphor() { grid_.fill(0); }

  // phosphorFade: once a frame, as the canvas fades. Off or a resize clears
  // it; infinite (a negative persistence) leaves it alone.
  void fade(double persistence, bool resized) {
    frames_++;
    hasMoments_ = true;  // the page makes its moments at the first fade
    if (persistence == 0 || resized) {
      grid_.fill(0);
      moments_.clear();
      return;
    }
    if (persistence < 0) return;
    const double keep = 1 - persistence;
    moments_.scale(keep);
    for (auto& c : grid_) c = static_cast<float>(c * keep);
  }

  // phosphorSegment: a segment in canvas pixels, laid into the cells it
  // crosses, each keeping the brighter of what it held and what is laid on.
  void segment(const Plot& plot, double x0, double y0, double x1, double y1, double level) {
    constexpr int N = kPhosphorN;
    double ax = (x0 - plot.x) / plot.w * N, ay = (y0 - plot.y) / plot.h * N;
    double bx = (x1 - plot.x) / plot.w * N, by = (y1 - plot.y) / plot.h * N;
    // The path, in half-widths of the screen, for roundness.
    if (hasMoments_) moments_.add(ax / N * 2 - 1, 1 - ay / N * 2, bx / N * 2 - 1, 1 - by / N * 2, level);
    // A point that is not a number, or is off at infinity, lays nothing. The
    // page's `Math.max` carries a NaN through to the count and stops there,
    // where `std::fmax` would drop it - and two ends at the same infinity are
    // a NaN only in their difference, so it is the differences that are
    // asked. An infinite count would never finish.
    const double across = std::fabs(bx - ax), down = std::fabs(by - ay);
    if (std::isnan(across) || std::isnan(down)) return;
    double steps = std::fmax(1.0, std::ceil(std::fmax(across, down) * 2));
    if (!(steps < HUGE_VAL)) return;
    // A long one walked only where it crosses the grid, as the page walks it:
    // cut to the grid's square (Liang and Barsky), then the samples it always
    // took that fall in the cut part, two either side for rounding - so the
    // cells are the whole walk's, and one sample a million times full scale
    // is not a hundred million steps in a host that cannot stop. Past 2^40
    // steps, where a step cannot be counted in a double, the cut part afresh.
    double first = 0, last = steps;
    if (steps > 4 * N) {
      double t0 = 0, t1 = 1;
      const double dx = bx - ax, dy = by - ay;
      const auto keep = [&](double p, double q) {
        if (p == 0) return q >= 0;
        const double r = q / p;
        if (p < 0) { if (r > t1) return false; if (r > t0) t0 = r; }
        else { if (r < t0) return false; if (r < t1) t1 = r; }
        return true;
      };
      if (!keep(-dx, ax) || !keep(dx, N - ax) || !keep(-dy, ay) || !keep(dy, N - ay)) return;
      if (steps <= 1099511627776.0) {  // 2^40
        first = std::fmax(0.0, std::floor(t0 * steps) - 2);
        last = std::fmin(steps, std::ceil(t1 * steps) + 2);
      } else {
        const double cx0 = ax + dx * t0, cy0 = ay + dy * t0;
        bx = ax + dx * t1; by = ay + dy * t1; ax = cx0; ay = cy0;
        steps = std::fmax(1.0, std::ceil(std::fmax(std::fabs(bx - ax), std::fabs(by - ay)) * 2));
        last = steps;
      }
    }
    for (double s = first; s <= last; s++) {
      const double t = s / steps;
      const double cx = std::floor(ax + (bx - ax) * t), cy = std::floor(ay + (by - ay) * t);
      if (cx < 0 || cy < 0 || cx >= N || cy >= N) continue;
      float& cell = grid_[static_cast<std::size_t>(cy * N + cx)];
      if (cell < level) cell = static_cast<float>(level);
    }
  }

  // phosphorDeposit: a polyline; `steps`, when given, is the beam's step for
  // each segment, and a segment deposits what it was drawn at.
  void deposit(const Plot& plot, const double* xs, const double* ys, std::size_t count, const int* steps = nullptr) {
    for (std::size_t i = 0; i + 1 < count; i++) {
      const double level = steps ? (steps[i] + 1.0) / kBeamK : 1;
      segment(plot, xs[i], ys[i], xs[i + 1], ys[i + 1], level);
    }
  }

  // drawSpectrogram's: no beam draws a spectrogram, so the grid holds nothing.
  void blank() {
    grid_.fill(0);
    if (hasMoments_) moments_.clear();
  }

  // phosphorRead: brightness at a point of the graticule, five bilinear
  // reads - the centre and a cross three quarters of a cell out - so it
  // moves smoothly as the reticle does.
  double read(double u, double v) const {
    constexpr int N = kPhosphorN;
    const auto at = [&](double x, double y) {
      const double fx = x * N - 0.5, fy = y * N - 0.5;
      const double x0 = std::floor(fx), y0 = std::floor(fy);
      const double tx = fx - x0, ty = fy - y0;
      const auto cell = [&](double cx, double cy) -> double {
        return (cx < 0 || cy < 0 || cx >= N || cy >= N) ? 0 : grid_[static_cast<std::size_t>(cy * N + cx)];
      };
      return cell(x0, y0) * (1 - tx) * (1 - ty) + cell(x0 + 1, y0) * tx * (1 - ty)
           + cell(x0, y0 + 1) * (1 - tx) * ty + cell(x0 + 1, y0 + 1) * tx * ty;
    };
    const double d = 0.75 / N;
    return (at(u, v) + at(u - d, v) + at(u + d, v) + at(u, v - d) + at(u, v + d)) / 5;
  }

  const Grid& grid() const { return grid_; }
  // The cells to write into, for the page's own reads and writes when the
  // grid is the compiled core's (stage 5d): the page and its tests set cells
  // as they always have, and the core sees them.
  float* cells() { return grid_.data(); }
  const Moments& moments() const { return moments_; }
  int frames() const { return frames_; }

 private:
  Grid grid_;
  Moments moments_;
  bool hasMoments_ = false;
  int frames_ = 0;
};

// The verdict's floors and the meter's history, as the page sets them.
constexpr int kMeterCoarse = 16;                         // METER_COARSE
constexpr double kMeterEvery = 0.25;                     // METER_EVERY, seconds
constexpr std::size_t kMeterDepth = 60, kMeterRecent = 8;  // METER_DEPTH, METER_RECENT
constexpr double kMeterWindow = 4;                       // METER_WINDOW, seconds
constexpr double kMeterDrift = 0.25;                     // METER_DRIFT, seconds; the page says why
constexpr double kChangeFloor = 0.02, kNoveltyFloor = 0.2, kSaturated = 0.35, kStrained = -6;
// METER_EYE and METER_EYE_KEEP (5a): the verdict reads change over the eye's time; the page says why.
constexpr double kMeterEye = 0.045;
constexpr std::size_t kMeterEyeKeep = 8;

// makePictureMeter: what the picture says - how much is lit, how much it
// moved, how new it is - and the verdict on the loop.
class PictureMeter {
 public:
  using Coarse = std::array<float, kMeterCoarse * kMeterCoarse>;

  /* Room for fifteen seconds of pictures and a window of rows at the
     instrument's sixty frames a second, twice over, and for the medians'
     sort: the verdict is asked every frame on the audio thread, and each
     median made its list afresh, twenty-five allocations a block with two
     hands (G8). */
  PictureMeter() {
    history_.reserve(kMeterDepth + 1);
    recent_.reserve(kMeterRows);
    sorted_.reserve(kMeterRows);
  }

  double coverage() const { return coverage_; }
  double lit() const { return lit_; }
  double change() const { return change_; }
  double drift() const { return rate(kMeterDrift); }
  // The change as the eye sees it (kMeterEye), this frame and as the verdict's rate.
  double seen() const { return seen_; }
  double seenRate() const { return rate(kMeterWindow, &Row::seen); }
  double novelty() const { return novelty_; }
  std::size_t depth() const { return history_.size(); }

  // `limiting` is how hard the monitor chains' limiters work, in dB, nought or less.
  void update(const Phosphor::Grid& grid, double dt, double limiting) {
    clock_ += dt;
    limiting_ = limiting;
    // A soft sum, every cell capped at one; a quarter of the screen lit reads one.
    double soft = 0;
    for (const float c : grid) soft += c < 1 ? c : 1;
    lit_ = soft / static_cast<double>(grid.size());
    coverage_ = std::fmin(1.0, lit_ * 4);
    change_ = hasLast_ ? distance(grid.data(), last_.data(), grid.size()) : 0;
    last_ = grid;
    hasLast_ = true;
    /* How far it moved since the newest grid at least the eye's time ago,
       shared out over this frame's part of that time; the oldest kept while
       none is that old, nought before any. The grids are a ring kept from
       frame to frame, so a steady frame allocates nothing (G8). */
    const Kept* ref = keptCount_ ? &kept_[keptFirst_] : nullptr;
    for (std::size_t k = keptCount_; k-- > 0;) {
      const Kept& e = kept_[(keptFirst_ + k) % kMeterEyeKeep];
      if (clock_ - e.t >= kMeterEye) { ref = &e; break; }
    }
    seen_ = ref && clock_ > ref->t ? distance(grid.data(), ref->grid.data(), grid.size()) * dt / (clock_ - ref->t) : 0;
    Kept& slot = kept_[(keptFirst_ + keptCount_) % kMeterEyeKeep];
    if (keptCount_ == kMeterEyeKeep) keptFirst_ = (keptFirst_ + 1) % kMeterEyeKeep; else keptCount_++;
    slot.t = clock_;
    slot.grid = grid;
    // Novelty: how far from the nearest picture of the last fifteen seconds,
    // leaving out the last two.
    since_ += dt;
    if (since_ >= kMeterEvery) {
      since_ = 0;
      const Coarse c = coarse(grid);
      double nearest = 1;
      for (std::size_t k = 0; k + kMeterRecent < history_.size(); k++) {
        nearest = std::fmin(nearest, distance(c.data(), history_[k].data(), c.size()));
      }
      novelty_ = nearest;
      history_.push_back(c);
      if (history_.size() > kMeterDepth) history_.erase(history_.begin());
    }
    recent_.push_back({ clock_, dt, change_, novelty_, lit_, limiting_, seen_ });
    while (!recent_.empty() && clock_ - recent_.front().t > kMeterWindow) recent_.erase(recent_.begin());
  }

  // Medians over the window, and the change as a rate over it; nothing said until "been here before" can mean anything.
  std::string verdict() const {
    if (clock_ < kMeterWindow || history_.size() <= kMeterRecent + 4) return "listening";
    if (median(&Row::lit) > kSaturated || median(&Row::limiting) < kStrained) return "running away";
    if (rate(kMeterWindow, &Row::seen) < kChangeFloor) return "settled";
    return median(&Row::novelty) < kNoveltyFloor ? "cycling" : "wandering";
  }

  void reset() {
    hasLast_ = false; keptCount_ = 0; keptFirst_ = 0; history_.clear(); recent_.clear();
    clock_ = 0; since_ = kMeterEvery;
    coverage_ = 0; lit_ = 0; change_ = 0; novelty_ = 1; seen_ = 0;
  }

 private:
  struct Row { double t, dt, change, novelty, lit, limiting, seen; };
  static Coarse coarse(const Phosphor::Grid& grid) {
    constexpr int N = kPhosphorN, C = kMeterCoarse, B = N / C;
    Coarse c;
    c.fill(0);
    for (int y = 0; y < N; y++) {
      const int row = (y / B) * C;
      for (int x = 0; x < N; x++) {
        float& cell = c[static_cast<std::size_t>(row + x / B)];
        cell = static_cast<float>(static_cast<double>(cell) + grid[static_cast<std::size_t>(y * N + x)]);
      }
    }
    return c;
  }
  // L1 distance over the two pictures' summed energy; nought when both are dark.
  static double distance(const float* a, const float* b, std::size_t n) {
    double d = 0, s = 0;
    for (std::size_t i = 0; i < n; i++) { d += std::fabs(static_cast<double>(a[i]) - b[i]); s += static_cast<double>(a[i]) + b[i]; }
    return s > 1e-9 ? d / s : 0;
  }
  double median(double Row::*key) const {
    sorted_.clear();
    for (const auto& r : recent_) sorted_.push_back(r.*key);
    std::sort(sorted_.begin(), sorted_.end());
    return sorted_[sorted_.size() >> 1];
  }
  // The change over the last `seconds`, per sixtieth of a second (METER_DRIFT).
  double rate(double seconds, double Row::*key = &Row::change) const {
    double sum = 0, span = 0;
    for (std::size_t k = recent_.size(); k-- > 0 && span < seconds;) { sum += recent_[k].*key; span += recent_[k].dt; }
    return span > 0 ? sum / span / 60 : 0;
  }

  Phosphor::Grid last_ {};
  bool hasLast_ = false;
  // The last few grids and when each was, for the eye's baseline (kMeterEye): a ring, oldest at keptFirst_.
  struct Kept { double t = 0; Phosphor::Grid grid {}; };
  std::array<Kept, kMeterEyeKeep> kept_ {};
  std::size_t keptFirst_ = 0, keptCount_ = 0;
  double seen_ = 0;
  std::vector<Coarse> history_;
  std::vector<Row> recent_;
  static constexpr std::size_t kMeterRows = static_cast<std::size_t>(kMeterWindow * 60 * 2);
  mutable std::vector<double> sorted_;  // the median's list, kept so a verdict allocates nothing
  double clock_ = 0, since_ = kMeterEvery;
  double coverage_ = 0, lit_ = 0, change_ = 0, novelty_ = 1, limiting_ = 0;
};

// shapeOfPair: the drawn pair, turned and scaled as it is drawn, for which
// way round the beam goes (signed). Strided to 2048 points, which the page
// keeps as floats. Edge contact went in P5; the page's comment says why.
struct PairShape { double signed_ = 0; };
inline PairShape shapeOfPair(const float* left, const float* right, std::size_t n, double gx, double gy,
                             double ox, double oy, double spinTurns) {
  static constexpr std::size_t kShape = 2048;
  std::array<float, kShape> sx {}, sy {};
  const double angle = spinTurns * 2 * 3.14159265358979323846;
  const double rc = std::cos(angle), rs = std::sin(angle);
  const std::size_t stride = std::max<std::size_t>(1, (n + kShape - 1) / kShape);
  std::size_t m = 0;
  double mx = 0, my = 0;
  for (std::size_t i = 0; i < n && m < kShape; i += stride, m++) {
    const double l = left[i], r = right[i];
    const double x = (spinTurns != 0 ? l * rc - r * rs : l) * gx + ox;
    const double y = (spinTurns != 0 ? l * rs + r * rc : r) * gy + oy;
    sx[m] = static_cast<float>(x); sy[m] = static_cast<float>(y); mx += x; my += y;
  }
  if (m < 3) return {};
  mx /= static_cast<double>(m); my /= static_cast<double>(m);
  double swept = 0, path = 0;
  for (std::size_t i = 0; i + 1 < m; i++) {
    const double x = sx[i] - mx, y = sy[i] - my;
    const double dx = static_cast<double>(sx[i + 1]) - sx[i], dy = static_cast<double>(sy[i + 1]) - sy[i];
    swept += x * dy - y * dx;
    path += jsHypot({ x, y }) * jsHypot({ dx, dy });
  }
  return { path > 1e-9 ? std::fmax(-1.0, std::fmin(1.0, swept / (path + 1e-6))) : 0 };
}

// The photocell and the picture's sources, with their defences: half the
// reach any other source may have, a start that is enough to see, and a
// slew of two whole swings a second on every one of them.
constexpr double kPhotoStart = 0.2, kPhotoSlew = 2;  // and PHOTO_REACH, in loop.h
constexpr double kBoredReach = 0.3, kBoredRise = 0.25, kBoredLeak = 0.2;

struct PictureValues { double round = 0, cover = 0, change = 0, novelty = 0, signed_ = 0, bored = 0; };

// photo and picture, stepped once a frame: photoStep, then pictureStep.
class PictureSources {
 public:
  bool on = false;
  double u = 0.75, v = 0.5;

  // photoStep: the reading under the reticle, slewed. Nothing on the spectrogram.
  void photoStep(const Phosphor& phosphor, double elapsedMs, bool spectrogram) {
    if (!on || spectrogram) { photoRaw_ = 0; photo_ = 0; return; }
    photoRaw_ = phosphor.read(u, v);
    /* A reticle that is not a number - the reticle's control with no comma,
       or a value that does not read - reads as no reading, as a reticle off
       the screen does, and the slewed value falls to nought. Until 14 Nov
       the reading was NaN and std::fmin dropped it, so the slewed value
       climbed by the slew limit every frame, past one to eight in four
       seconds (the page's Math.min would have kept the NaN instead). */
    if (!std::isfinite(photoRaw_)) photoRaw_ = 0;
    const double most = kPhotoSlew * std::fmax(0.0, elapsedMs) / 1000;
    photo_ += std::fmax(-most, std::fmin(most, photoRaw_ - photo_));
  }

  // pictureStep: the meter fed, boredom risen or drained, each value slewed.
  // `shape` is the drawn pair's, or nothing when there is no frame.
  // Whether or not the photocell is on (P3): the readings are the picture
  // stage's, which is always on. The switch is the reticle's.
  void pictureStep(const Phosphor& phosphor, const PairShape* shape, double elapsedMs, bool spectrogram, double limiting) {
    if (spectrogram || !shape) { values_ = {}; raw_ = {}; bored_ = 0; return; }
    const double dt = std::fmax(0.0, elapsedMs) / 1000;
    meter_.update(phosphor.grid(), dt, limiting);
    const double stuck = std::fmax(0.0, std::fmin(1.0, 1 - std::fmax(meter_.drift() / (2 * kChangeFloor),
                                                                     meter_.novelty() / (2 * kNoveltyFloor))));
    bored_ += dt * (kBoredRise * stuck - kBoredLeak * bored_);
    bored_ = std::fmax(0.0, std::fmin(1.0, bored_));
    raw_.round = phosphor.moments().roundness();
    raw_.signed_ = shape->signed_;
    raw_.cover = meter_.coverage();
    raw_.change = meter_.change();
    raw_.novelty = meter_.novelty();
    raw_.bored = bored_;
    const double most = kPhotoSlew * std::fmax(0.0, elapsedMs) / 1000;
    const auto slew = [&](double& value, double target) { value += std::fmax(-most, std::fmin(most, target - value)); };
    slew(values_.round, raw_.round); slew(values_.cover, raw_.cover); slew(values_.change, raw_.change);
    slew(values_.novelty, raw_.novelty); slew(values_.signed_, raw_.signed_);
    slew(values_.bored, raw_.bored);
  }

  // The page's slewed values handed back in before a step (stage 5d): the
  // page's `photo` and `picture` are the truth on its side, as a worklet's
  // oscillators are on its, so whatever the page set them to is what the next
  // step slews from.
  void carry(double photo, const PictureValues& values) { photo_ = photo; values_ = values; }
  // The meter alone started afresh, as the page's `pictureMeter.reset()` does.
  void resetMeter() { meter_.reset(); }

  // setPhoto: off, the photocell reads nothing. The meter no longer starts
  // afresh when it comes on, because since the picture stage it never stopped.
  void setOn(bool want) {
    on = want;
    if (!on) { photo_ = 0; photoRaw_ = 0; }
  }

  double photo() const { return photo_; }
  double photoRaw() const { return photoRaw_; }
  const PictureValues& values() const { return values_; }
  const PictureValues& raw() const { return raw_; }
  double bored() const { return bored_; }
  const PictureMeter& meter() const { return meter_; }

 private:
  double photo_ = 0, photoRaw_ = 0, bored_ = 0;
  PictureValues values_, raw_;
  PictureMeter meter_;
};

// The picture stage (P3 of making-it-one-instrument.md): three reads of the
// picture that move the sound always, with no routing made by hand. The
// page's `pictureStageStep`, held to it by parity, and its comment over
// STAGE_LEVEL_EPS gives the reasons for each read (11 Nov, the-picture-amount.md).
//
// Glow is how the hand's picture responds, by its Responds to: Level, how
// much is lit on a fixed scale that compresses as more is lit; Change, the
// level above where it has lately settled; or Both. Then smoothed by the
// hand's Rise and Fall, and, with Swell on, breathing by a designed wave at
// a rate the Persistence sets. Motion is the light that changed from one
// frame to the next, on a fixed scale, smoothed alike. Memory is how long it
// has been repeating itself, still or cycling, and never less than boredom.
constexpr double kStageLevelEps = 0.003;     // STAGE_LEVEL_EPS: the coverage the level's log scale is out of
constexpr double kStageChangeSpan = 0.6;     // STAGE_CHANGE_SPAN: the level a full Change is, the span's floor
constexpr double kStageSettle = 0.1;         // STAGE_SETTLE: a second, the base rising to a level kept up
constexpr double kStageChangeDead = 0.1;     // STAGE_CHANGE_DEAD: a rise in the level too small to be a gesture
constexpr double kStageRelease = 3;          // STAGE_RELEASE: a second, the base falling to a level let go
constexpr double kStageBothBase = 0.5;       // STAGE_BOTH_BASE: Both's share of the level
constexpr double kStageMotionScale = 0.05;   // STAGE_MOTION_SCALE: the changed light a full Motion is
constexpr double kStageSwellDepth = 0.5;     // STAGE_SWELL_DEPTH: the breath's share of the push at a full level
constexpr double kStageSwellLeast = 2, kStageSwellPerHalf = 8, kStageSwellMost = 20;  // STAGE_SWELL_*: the period, seconds
constexpr double kStageLitFloor = 0.02;      // STAGE_LIT_FLOOR: a level under it is a dark screen, the breath starting again
constexpr double kStageDefault = 36;   // the Picture slider's start, in per cent: STAGE_DEFAULT, 36 since setup version 18
// The hold on the stage's push while the meter says the loop is running away:
// the page's STAGE_HOLD_*, and its comment says why these.
constexpr double kStageHoldFall = 0.5, kStageHoldRise = 0.1, kStageHoldFloor = 0.25;

// How a hand's picture responds (the Picture's Advanced): the page's
// `pictureResponse` for a hand, as the stage reads it.
struct StageResponse {
  int respondsTo = 0;           // 0 Change, 1 Level, 2 Both
  double riseMs = 80, fallMs = 800;
  bool swell = false;
  double persistence = 0;       // the screen's, which the breath's period follows
};

// The level's scale: nought dark, one with a quarter of the screen lit, and
// half of it by a fiftieth of that.
inline double stageLevel(double cover) {
  static const double top = std::log(1 + 1 / kStageLevelEps);
  return std::fmax(0.0, std::fmin(1.0, std::log(1 + std::fmax(0.0, cover) / kStageLevelEps) / top));
}
// The breath's period: a picture that lingers breathes slowly. Off is the
// quickest, held for ever the slowest.
inline double stageSwellPeriod(double persistence) {
  if (persistence == 0) return kStageSwellLeast;
  if (persistence < 0 || persistence >= 1) return kStageSwellMost;
  const double half = -1 / (60 * std::log2(1 - persistence));
  return std::fmax(kStageSwellLeast, std::fmin(kStageSwellMost, kStageSwellLeast + kStageSwellPerHalf * half));
}
// A one-pole towards `to`, at the rise's time going up and the fall's going down.
inline double stageToward(double from, double to, double dt, double riseMs, double fallMs) {
  const double ms = to > from ? riseMs : fallMs;
  if (!(ms > 0)) return to;
  return from + (to - from) * (1 - std::exp(-dt * 1000 / ms));
}

class PictureStage {
 public:
  // `values` slewed, as the sources read them; `raw` for the reads, as the
  // page's pictureStageStep says why.
  void step(const PictureValues& values, const PictureValues& raw, double elapsedMs, bool spectrogram, bool running,
            const StageResponse& r = {}) {
    if (spectrogram) { glow_ = motion_ = memory_ = familiar_ = 0; return; }
    const double repeating = std::fmax(0.0, std::fmin(1.0, 1 - raw.novelty / (2 * kNoveltyFloor)));
    advance(values.bored, repeating, raw.cover, elapsedMs, running, r, [&](double lastCover) {
      return std::fmax(0.0, std::fmin(1.0, raw.change * (raw.cover + lastCover) / 2 / kStageMotionScale));
    });
  }

  /* The same stage read off the paint map (paint.h) rather than the
     phosphor: `cover` is the wet coverage, on the trace's scale, for Glow;
     `moved` the paint being laid, nought to one, for Motion; `repaint` how
     much of what was laid landed on paint already there, which Memory
     gathers as it gathers the trace's repeating. Responds to, Rise and Fall,
     Swell and the hold are the trace's, unchanged. */
  void stepPaint(double cover, double moved, double repaint, double elapsedMs, bool running, const StageResponse& r = {}) {
    advance(0, std::fmax(0.0, std::fmin(1.0, repaint)), cover, elapsedMs, running, r,
            [moved](double) { return std::fmax(0.0, std::fmin(1.0, moved)); });
  }

 private:
  /* One frame of the stage, whatever it reads: `bored` and `repeating` for
     Memory, `cover` for Glow, and `motion(lastCover)` for Motion, asked after
     the first frame's cover is taken as the last, as the trace's always was. */
  template <class Motion>
  void advance(double bored, double repeating, double cover, double elapsedMs, bool running, const StageResponse& r, Motion&& motion) {
    const double dt = std::fmax(0.0, elapsedMs) / 1000;
    hold_ = running ? std::fmax(kStageHoldFloor, hold_ - kStageHoldFall * dt) : std::fmin(1.0, hold_ + kStageHoldRise * dt);
    familiar_ += dt * (kBoredRise * repeating - kBoredLeak * familiar_);
    familiar_ = std::fmax(0.0, std::fmin(1.0, familiar_));
    level_ = stageLevel(cover);
    if (!seen_) { base_ = level_; lastCover_ = cover; seen_ = true; }
    base_ += (level_ - base_) * (1 - std::exp(-dt * (level_ > base_ ? kStageSettle : kStageRelease)));
    change_ = std::fmax(0.0, std::fmin(1.0, (level_ - base_ - kStageChangeDead) / kStageChangeSpan));
    const double want = r.respondsTo == 1 ? level_ : r.respondsTo == 2 ? std::fmin(1.0, kStageBothBase * level_ + change_) : change_;
    smooth_ = stageToward(smooth_, want, dt, r.riseMs, r.fallMs);
    const double moved = motion(lastCover_);
    lastCover_ = cover;
    motionSmooth_ = stageToward(motionSmooth_, moved, dt, r.riseMs, r.fallMs);
    double breath = 0;
    if (r.swell && level_ >= kStageLitFloor) {
      phase_ += dt / stageSwellPeriod(r.persistence);
      phase_ -= std::floor(phase_);
      const double wave = (1 - std::cos(2 * 3.14159265358979323846 * phase_)) / 2;
      breath = kStageSwellDepth * level_ * (wave - smooth_);
    } else phase_ = 0;
    glow_ = std::fmax(0.0, std::fmin(1.0, smooth_ + breath));
    motion_ = motionSmooth_;
    memory_ = std::fmax(bored, familiar_);
  }

 public:
  double glow() const { return glow_; }
  double motion() const { return motion_; }
  double memory() const { return memory_; }
  double hold() const { return hold_; }
  double level() const { return level_; }
  double change() const { return change_; }
  // What each read hands the matrix: the read, held back while the loop runs
  // away. The page's stage sources' value.
  double pushGlow() const { return glow_ * hold_; }
  double pushMotion() const { return motion_ * hold_; }
  double pushMemory() const { return memory_ * hold_; }
  // A harness's reads and hold put in, as the page's tests write `pictureStage`.
  void put(double glow, double motion, double memory, double hold) { glow_ = glow; motion_ = motion; memory_ = memory; hold_ = hold; }

 private:
  double glow_ = 0, motion_ = 0, memory_ = 0, familiar_ = 0, hold_ = 1;
  double level_ = 0, change_ = 0, base_ = 0, smooth_ = 0, motionSmooth_ = 0, lastCover_ = 0, phase_ = 0;
  bool seen_ = false;
};

/* EACH LAYER'S PICTURE (P6, the owner's): the page's `layerPictures`. Split
   into two sounds, the keyboard draws a figure for each, and each figure is
   also laid into a grid of its own behind the shown one, with its own meter,
   values, stage and hold; `moves` says whose sound each picture moves - its
   own, the other's, or both. The page's comment over `layerPictures` gives
   the reasons: a sound hearing both takes their average, never more than one
   picture's worth; a crossed pair's cross terms are held by the lower of the
   two holds, so either governor reins the crossing in.

   Live only while the layers draw a figure each in X-Y. The test is whether
   there are layers, not whether two figures are drawn: the second generator
   laid out two figures too until G2 took it, and with no layers they stayed
   on the one picture.
   Both grids are made up front, where the page makes them the first time a
   split needs them, since nothing on the audio thread may allocate. */
inline std::string pictureMovesOf(const std::string& value, const std::string& own) {
  // LAYER_MOVES: each layer's menu offers its own, the other's and both.
  static const char* const allowed[2][3] = { { "A", "B", "both" }, { "B", "A", "both" } };
  for (const char* option : allowed[own == "A" ? 0 : 1]) if (value == option) return value;
  return own;
}

class LayerPictures {
 public:
  std::array<std::string, 2> moves { { "A", "B" } };  // whose sound A's picture moves, and B's

  bool live() const { return live_; }

  /* layerPicturesFade: with the shown grid, once a frame, wiped rather than
     faded when they come back after a frame without them, so a split taken
     up again does not read what was left from last time. `on` is the page's
     layerPicturesOn. */
  void fade(bool on, double persistence, bool resized) {
    if (on) {
      const bool wipe = resized || !live_;
      for (auto& grid : grids_) grid.fade(persistence, wipe);
    }
    live_ = on;
  }

  // Where figure `figure`'s deposits go as well as the shown grid: nowhere unless live.
  Phosphor* grid(std::size_t figure) { return live_ && figure < 2 ? &grids_[figure] : nullptr; }
  const Phosphor& layerGrid(int layer) const { return grids_[layer == 1 ? 1 : 0]; }

  /* layerPicturesStep: each grid measured and staged on its own, from each
     figure's own shape - nothing for a figure with no frame. Not two figures
     any more, and the layers are not live until the next fade finds them. */
  void step(bool two, const PairShape* a, const PairShape* b, double elapsedMs, bool spect, double limiting,
            const std::array<StageResponse, 2>& responses = {}) {
    if (!live_) return;
    if (!two) { live_ = false; return; }
    const PairShape* shapes[2] = { a, b };
    for (std::size_t l = 0; l < 2; l++) {
      pics_[l].pictureStep(grids_[l], shapes[l], elapsedMs, spect, limiting);
      stages_[l].step(pics_[l].values(), pics_[l].raw(), elapsedMs, spect, pics_[l].meter().verdict() == "running away",
                      responses[l]);
    }
  }

  /* layerPush: what a read hands the matrix for one layer's sound - the
     pictures that sound hears, each through its hold, averaged when it hears
     both; the shared stage's push while the layers are not live. */
  double push(const std::string& key, int layer, const PictureStage& shared) const {
    if (!live_) return read(shared, key) * shared.hold();
    const std::string& movesA = moves[0];
    const std::string& movesB = moves[1];
    // Whether this sound hears A's picture, and B's.
    const bool hears[2] = { layer == 0 ? movesA != "B" : movesA != "A", layer == 0 ? movesB != "B" : movesB != "A" };
    const bool crossed = movesA != "A" && movesB != "B";
    const double both = std::fmin(stages_[0].hold(), stages_[1].hold());
    const auto term = [&](int picture) {
      const PictureStage& st = stages_[static_cast<std::size_t>(picture)];
      return read(st, key) * (picture != layer && crossed ? both : st.hold());
    };
    if (hears[0] && hears[1]) return (term(0) + term(1)) / 2;
    if (hears[0]) return term(0);
    if (hears[1]) return term(1);
    return 0;
  }

  const PictureSources& pictures(int layer) const { return pics_[layer == 1 ? 1 : 0]; }
  const PictureStage& stage(int layer) const { return stages_[layer == 1 ? 1 : 0]; }
  // For a harness: a stage's reads and hold put in, as the page's tests write them.
  PictureStage& stage(int layer) { return stages_[layer == 1 ? 1 : 0]; }
  void setLive(bool on) { live_ = on; }

  // A stage's read by its source's key, before the hold.
  static double read(const PictureStage& s, const std::string& key) {
    if (key == "glow") return s.glow();
    if (key == "motion") return s.motion();
    return s.memory();
  }

 private:
  std::array<Phosphor, 2> grids_ {};
  std::array<PictureSources, 2> pics_ {};
  std::array<PictureStage, 2> stages_ {};
  bool live_ = false;
};

}  // namespace scope
