// The simple Plane study's prototypes (30 Nov): one bend type at a time, an
// Amount and a Mix, in place of the Plane's five stages and Soft.
//
// Nothing here is in the instrument. build.py builds a copy of the core whose
// bend.h calls `proto::typePoint` in place of its own `bendPoint` whenever the
// harness asks for a type, so both places the core bends - the Plane on the
// sum (Chord) and each Poly voice before it (Each note), and Each note's level
// match - hear the prototype, and nothing else in the instrument changes. With
// no type asked for, the copy is the core to the bit (study.py holds it so).
//
// Every type here is a function of the point, its settings, and the sound's
// running size from a follower held by whoever runs it (the oversampler, a
// voice's or the Plane's) - no globals but the harness's question, so any of
// them can be an instance of a rack module later.
#pragma once

#include <cmath>
#include <cstdlib>
#include <cstring>

namespace proto {

/* The sound's running size, measured at the base rate on the bend's input:
   `r` the distance from the centre and `y` the right channel alone, each a
   peak follower - up at once to a new peak (an attack of one sample: the
   oversampler's 31 samples of latency are already in front of it, so it never
   arrives late), down by a one-pole of kReleaseMs. A follower slower than the
   lowest note's cycle holds the peak across the cycle (a 41 Hz E is 24 ms), so
   its reading is the figure's reach, not its instantaneous distance; quicker
   than a note's decay (Plucked wire's 600 ms), so a fading note keeps its
   character rather than unfolding as it goes. Floored at 1e-4, so silence
   divides by something. */
struct Follow {
  static constexpr double kReleaseMs = 150;
  double r = 0, y = 0;
  void update(double px, double py, double rate) {
    static const double fall = std::exp(-1000.0 / (kReleaseMs * rate));  // the harness has one rate
    const double m = std::sqrt(px * px + py * py), ay = std::fabs(py);
    r = m > r ? m : r * fall;
    y = ay > y ? ay : y * fall;
  }
};

inline Follow*& cur() { static Follow* c = nullptr; return c; }

enum Type { kNone = 0, kOctY, kOctX, kCrush, kFold, kTwist, kRound };

/* The harness's question, from the environment once (the render tool takes a
   setup code, which has no field for a prototype):

   PROTO_TYPE    octy, octx, crush, fold, twist, round
   PROTO_AMOUNT  0 to 1
   PROTO_MIX     0 to 1 (1 by default)
   PROTO_LAW     lin (default) or pow: the dry/wet law
   PROTO_CURVE   which Amount curve, 0 or 1 (each type says what they are)
   PROTO_SOFT    Crush's rounded risers, 0 to 1 (bend.h's, unchanged)
   PROTO_REL     1: Crush's grid a share of the running reach rather than of full scale */
struct Config {
  int type = kNone, curve = 0;
  double amount = 0, mix = 1, soft = 0;
  bool power = false, rel = false;
  double rate = 48000;
};
inline const Config& config() {
  static const Config c = [] {
    Config k;
    if (const char* t = std::getenv("PROTO_TYPE")) {
      const char* names[] = { "", "octy", "octx", "crush", "fold", "twist", "round" };
      for (int i = 1; i < 7; i++) if (std::strcmp(t, names[i]) == 0) k.type = i;
    }
    if (const char* a = std::getenv("PROTO_AMOUNT")) k.amount = std::atof(a);
    if (const char* m = std::getenv("PROTO_MIX")) k.mix = std::atof(m);
    if (const char* l = std::getenv("PROTO_LAW")) k.power = std::strcmp(l, "pow") == 0;
    if (const char* c2 = std::getenv("PROTO_CURVE")) k.curve = std::atoi(c2);
    if (const char* s = std::getenv("PROTO_SOFT")) k.soft = std::atof(s);
    if (const char* r = std::getenv("PROTO_RATE")) k.rate = std::atof(r);
    if (const char* r = std::getenv("PROTO_REL")) k.rel = std::atoi(r) != 0;
    return k;
  }();
  return c;
}
inline bool on() { return config().type != kNone; }

inline double jsRoundP(double x) { const double r = std::floor(x); return x - r >= 0.5 ? r + 1 : r; }
inline double softStep(double v, double s) {
  const double n = jsRoundP(v), u = v - n, p = 1 + 1 / s;
  return n + 0.5 * (u < 0 ? -1 : 1) * std::pow(std::fabs(2 * u), p);
}

/* Crush's grid, the step between levels as a share of full scale (+-1), from
   the Amount. 0 is none. Curve 0, "by bits": the step doubles at an even rate,
   from 1/128 to 1/4 - each fifth of the travel a bit, today's Snap 6 (1/32) at
   0.4 and Snap 5 (1/16) at 0.6. Curve 1, "even": the step grows as the Amount
   to the 1.5, so more of the travel is coarse. Both end at a step of a
   quarter. (A first try ran from 1/1024 to a half: it did nothing audible for
   the first half of the travel, and at the top rounded a quiet note to
   silence.) With `rel` the step is that share of twice the running reach, so
   at the top a note has five levels across it however loud it is. */
inline double crushStep(double a, int curve) {
  if (a <= 0) return 0;
  return curve == 0 ? std::pow(2.0, -(7 - 5 * a)) : 0.25 * std::pow(a, 1.5);
}

/* Fold's drive D: the figure's reach is carried D radians round a sine. Under
   pi/2 the sine only bends the edge in (a soft saturation); past it the edge
   folds back in, once more every pi. Linear in the Amount, so the first few
   per cent already bend (D 0.5 at 5 per cent) and the top folds three times.
   (A first try, 14 a^0.8, was folding twice by 15 per cent: the rest of the
   travel changed little.) */
inline double foldDrive(double a) { return 10.0 * a; }

// Round's drive: tanh of the distance at D times the reach, scaled so the reach stays the reach.
inline double roundDrive(double a) { return 6.0 * std::pow(a, 1.5); }

/* One point through the type asked for, in place, with the Mix. */
inline void typePoint(double& x, double& y) {
  const Config& k = config();
  const Follow* f = cur();
  const double envR = f ? std::fmax(f->r, 1e-4) : 1, envY = f ? std::fmax(f->y, 1e-4) : 1;
  const double a = std::fmax(0.0, std::fmin(1.0, k.amount));
  const double dx = x, dy = y;
  double wx = x, wy = y;
  switch (k.type) {
    /* Octave: today's Mirror on one axis, |v|, which on a sine is its octave.
       Curve 0 crossfades the plain axis into the mirrored one, (1 - a) v + a|v|:
       at a half that is a half-wave rectifier. Curve 1 moves the fold line up
       from below the figure to its centre: |v + d| - d with d = (1 - a) times
       the axis's reach, so nothing is folded until the line reaches the
       figure's lowest point, and then more of it. */
    case kOctY: case kOctX: {
      double& v = k.type == kOctY ? wy : wx;
      const double env = k.type == kOctY ? envY : envR;
      if (k.curve == 0) v = (1 - a) * v + a * std::fabs(v);
      else { const double d = (1 - a) * env * 1.02; v = std::fabs(v + d) - d; }
      break;
    }
    /* Crush: today's Snap, on a grid whose step the Amount sets, hard or with
       bend.h's Soft. Fixed, as Snap's is, a coarse grid rounds a quiet voice
       to nothing (a pad's note in Each note went silent at Amount 1); `rel`
       makes the step a share of the running reach instead, so the same Amount
       makes as many steps of a quiet note as of a loud one. */
    case kCrush: {
      const double st = crushStep(a, k.curve) * (k.rel ? 2 * envR : 1);
      if (st > 0) {
        if (k.soft > 0) { wx = softStep(wx / st, k.soft) * st; wy = softStep(wy / st, k.soft) * st; }
        else { wx = jsRoundP(wx / st) * st; wy = jsRoundP(wy / st) * st; }
      }
      break;
    }
    /* Fold: Soft 1's sine folder, on the distance from the centre, with its
       radius a share of the running reach rather than of full scale, so it
       does the same to a loud note and a quiet one, and to a note as it fades.
       to = reach sin(D m / reach) / min(D, 1): while D is under one, small
       figures pass at unity and the edge is only bent in; past one the folded
       figure fills the reach, so the level holds as it folds more. */
    case kFold: {
      const double m = std::sqrt(wx * wx + wy * wy), D = foldDrive(a);
      if (m > 0 && D > 0) {
        const double to = envR * std::sin(D * m / envR) / std::fmin(D, 1.0);
        wx *= to / m; wy *= to / m;
      }
      break;
    }
    /* Twist: today's, turned by the distance from the centre, but a share of
       the running reach: at Amount 1 the figure's edge is turned a whole turn
       against its centre. (Today's Twist 50 turns a figure of reach a half by
       a quarter turn: about Amount 0.25 here.) */
    case kTwist: {
      const double ang = 2 * 3.14159265358979323846 * a * std::sqrt(wx * wx + wy * wy) / envR;
      const double c = std::cos(ang), s = std::sin(ang), tx = wx * c - wy * s;
      wy = wx * s + wy * c; wx = tx;
      break;
    }
    /* Round (new): a soft clip of the distance from the centre, relative to
       the reach and scaled so the reach stays where it is, tanh(D m / reach) /
       tanh(D): the figure's outer parts pulled in towards its middle's slope,
       a line rounded at its ends, a square towards a circle. Gentler than
       Clip, whose radius is fixed; on a circle it does nothing at all. */
    case kRound: {
      const double m = std::sqrt(wx * wx + wy * wy), D = roundDrive(a);
      if (m > 0 && D > 1e-6) {
        const double to = envR * std::tanh(D * m / envR) / std::tanh(D);
        wx *= to / m; wy *= to / m;
      }
      break;
    }
    default: break;
  }
  const double mix = std::fmax(0.0, std::fmin(1.0, k.mix));
  if (mix >= 1) { x = wx; y = wy; return; }
  // Linear: the two add as amplitudes. Equal power: as if they were unrelated, which they are not.
  const double gd = k.power ? std::cos(1.5707963267948966 * mix) : 1 - mix;
  const double gw = k.power ? std::sin(1.5707963267948966 * mix) : mix;
  x = gd * dx + gw * wx; y = gd * dy + gw * wy;
}

}  // namespace proto
