// The chord's voices, ported from inside `makeGeneratorCore` in
// web/scope.html: the quantiser (`nearestAllowed`, `quantise`), the voices
// and their release tails (`reconcileVoices`), and the sum of them a sample
// at a time (`sound`), each voice through its oscillator or noise, its
// shaping, crush and filter, its envelope, the governor's cut, and its gains
// gliding between the picture's roles.
//
// The page builds a voice's noise, oscillator, shaper, crush, filter and
// quantiser the first time each is used. Most of that is only economy and
// they are built with the voice here; the noise is built when first used, as
// there, because building it draws from the random sequence, and drawing at
// the note's birth instead would move every later draw. The shaper too, as
// there, since it is rebuilt when the oversampling factor has changed.

#pragma once

#include <array>
#include <cmath>
#include <limits>
#include <memory>
#include <optional>
#include <string>
#include <vector>

#include "scope/bend.h"
#include "scope/orbit.h"
#include "scope/rack_places.h"
#include "scope/spin.h"
#include "scope/envelope.h"
#include "scope/mseg.h"
#include "scope/noise.h"
#include "scope/osc.h"
#include "scope/voice.h"
#include "scope/wave.h"

namespace scope {

// The core's own one-pole: 63 per cent of the way in `ms`. Not the
// envelope's, which is divided into the time constants its stage needs.
inline double poleFor(double ms, double rate) {
  const double samples = std::fmax(1.0, ms * rate / 1000);
  return 1 - std::exp(-1 / samples);
}

// The quantiser: in MIDI note numbers, a step taken only past a tenth of a
// semitone beyond half-way and never sooner than `hold` samples after the
// last, gliding by `glide` towards the note it has chosen.
constexpr double kQHysteresis = 0.2;
constexpr int kNoNote = std::numeric_limits<int>::min();

struct Quantiser {
  int note = kNoNote;
  double at = 0;
  int held = 0;
};

inline int nearestAllowed(double m, int mask) {
  int best = kNoNote;
  double gap = std::numeric_limits<double>::infinity();
  const int from = static_cast<int>(std::floor(m)) - 6;
  for (int n = from; n <= from + 13; n++) {
    if (!(mask & (1 << (((n % 12) + 12) % 12)))) continue;
    const double d = std::fabs(m - n);
    if (d < gap - 1e-9) { gap = d; best = n; }
  }
  return best;
}

inline double quantise(Quantiser& q, double hz, int mask, int hold, double glide) {
  if (!(hz > 0)) return hz;
  const double m = 69 + 12 * std::log2(hz / 440);
  const int want = nearestAllowed(m, mask);
  if (want == kNoNote) return hz;
  if (q.note == kNoNote) { q.note = want; q.at = want; q.held = 0; }
  else if (want != q.note && q.held >= hold && std::fabs(m - want) + kQHysteresis < std::fabs(m - q.note)) {
    q.note = want; q.held = 0;
  }
  q.held++;
  q.at += (q.note - q.at) * glide;
  return 440 * std::pow(2.0, (q.at - 69) / 12);
}

// A layer's tone as its voices read it: the oscillator and the voice chain,
// the level, the two envelopes' times, and the quantiser's key.
struct LayerTone : VoiceTone {
  bool noise = false;
  Noise noiseShape = Noise::White;
  double amp = 0.5;
  EnvelopeTone env;
  EnvelopeTone fenv { 5, 200, 1, 200 };
};

// What the keyboard asks a layer for: a note, its pitch and strength, and
// its role in the picture - x, y, both alone, or an inner voice (u).
struct NoteWant {
  int note = 60;
  double freq = 261.63, velocity = 1;
  std::string role = "u";
  int strike = 0;  // which strike of its key (keyboard.h's Held::strike): a voice is its key and its strike; last, so a list built in order is as it was
};

// Left and right, which is picture X and picture Y: a voice is drawn where P4
// put it, and since 16 Nov heard apart from where it is drawn (`sound`'s
// heard pair, `c.heard`). The outer notes lean to their sides, full on their own and
// half on the other; an inner voice is on both at an outer note's power. The
// page's ROLES says why leaning and not splitting.
constexpr double kPolyLean = 0.5;
inline std::array<double, 2> roleGains(const std::string& role) {
  const double inner = std::sqrt((1 + kPolyLean * kPolyLean) / 2);  // POLY_INNER
  if (role == "x") return { 1, kPolyLean };
  if (role == "y") return { kPolyLean, 1 };
  if (role == "xy") return { 1, 1 };
  // A against B: hard, so the one figure the two layers make is not sheared.
  if (role == "xonly") return { 1, 0 };
  if (role == "yonly") return { 0, 1 };
  return { inner, inner };
}
inline bool innerRole(const std::string& role) {
  return role != "x" && role != "y" && role != "xy" && role != "xonly" && role != "yonly";
}

constexpr int kPolyTails = 8;
// The quarter turn (polyRound, P8g): a voice on both channels alike - alone,
// or inner - heard on the left a quarter of its period late, from a ring of
// its own output, so the right leads as a dyad's does (15 Nov; `sound` says
// why). A delay rather than a second phase per voice, which would compute
// every voice twice; what it costs is a quarter period's lag on the left.
constexpr int kRoundRing = 4096;
inline bool roundsRole(const std::string& role) { return role == "xy" || role == "u" || innerRole(role); }

/* A further Plane's state on one voice (R5, 3 Dec, free-rack.md): what the
   first-made Plane keeps in the voice itself - the bend's oversampler and how
   it last ran, Spin's and Orbit's instances, the pitch its ring last rang at,
   and its Mallet - one set for each of the three further Planes a rack may
   hold. A voice takes a set from the spares (VoiceContext::spareNotes) when it
   is born into a rack with a further Plane, or the first time one runs on it,
   and gives it back when it is let go, on the spareShapers pattern; the
   spares are all made with the generator, so neither ever allocates. */
struct NoteState {
  BendOversampler bendOs;
  int bendMode = 0, spinMode = 0, orbitMode = 0;
  SpinState spin;
  OrbitState orbit;
  double orbitHz = 0;
  OrbitMallet mallet;
  // As a voice's own are when it is born: each emptied the first time it runs, its Mallet not sounding.
  void fresh() { bendMode = spinMode = orbitMode = 0; mallet.age = -1; }
};
using NoteStates = std::array<NoteState, kRackPlanes - 1>;

struct Voice {
  int note = 0;
  int strike = 0;  // which strike of its key it sounds (NoteWant::strike)
  int restruck = 0;  // the context's `restrikes` when it was last struck again, nought for never
  // `span` is the phase unwrapped, since the voice was born: what a note
  // joining a held chord scales to start in step with it (the page says why).
  // `hz` is where its glide has got to on the way to `freq` (Glide in Poly).
  double phase = 0, span = 0, freq = 0, hz = 0;
  bool held = true, wanted = false, gone = false, inner = false, rounds = false;
  int born = 0, fade = 0;
  /* The quarter its left is heard at once it has fallen silent, let go
     (16 Nov): held where it was, so a voice's last quarter-period heard from
     the pool and from the tails it moves to at a block's end is one value. */
  double stillQuarter = -1;
  // The drawn envelopes (18 Nov, mseg.h): the amplifier's and the filter's, on the layer's shapes.
  Mseg env, fenv;
  // What each put out, carried smoothly into a strike over the sounding voice (mseg.h).
  StrikeSmooth envSmooth, fenvSmooth;
  /* Each note's bend (30 Nov): the Plane's bend on this voice's heard pair,
     before the sum, in an oversampler of its own (bend.h). `bendMode` is how
     it last ran - nought not yet, 1 stepped down by the governor (late at the
     base rate), else the factor - so a change is met once (`eachBend`). */
  BendOversampler bendOs;
  int bendMode = 0;
  /* Spin on this voice (1 Dec, spin.h): its instance, at its own pitch, on its
     heard pair before the sum; `spinMode` nought until it is emptied for a
     Spin coming in (`sound`), so a voice never plays a state left from before. */
  SpinState spin;
  int spinMode = 0;
  // And Orbit on it (1 Dec, orbit.h), emptied as Spin's is the first time it runs.
  OrbitState orbit;
  int orbitMode = 0;
  double orbitHz = 0;  // the pitch its ring last rang at, which its tail keeps (OrbitTails)
  OrbitMallet mallet;  // its strike into the ring (2 Dec), from its birth; never handed to a tail
  // The further Planes' states on it (R5), taken from the spares; none until a further Plane is in the rack.
  std::unique_ptr<NoteStates> more;
  std::array<double, 2> gains {}, targets {};
  std::vector<double> ring;  // the quarter turn's, made the first time it turns
  int at = 0;
  double turn = 0;
  Quantiser q;
  std::optional<NoiseState> nz;
  Osc osc;
  std::optional<Shaper> shp;
  Crush cr;
  VcfState vcf;
  /* Painting (paint.h): the voice's own Scan tables, read off the ring at its
     own pitch - the latest, and the two it fades between, moved on at
     Scan's tick as the layer's are. `painted` once the painter has a brush
     for it; until then, and always on the trace, it plays the layer's. */
  bool painted = false;
  const CycleTables* paintTable = nullptr;
  const CycleTables* paintPrev = nullptr;
  const CycleTables* paintNext = nullptr;
  Voice(double rate, const LayerTone& tone) : env(rate, tone.env), fenv(rate, tone.fenv) {}
};

/* A voice's ring let go with it (16 Nov), still to be heard on the left:
   what is heard of a voice is its left up to a quarter of its period late, so
   a voice dropped - its release over, or the governor's fade done - took that
   much of its sound from the left ear in one sample, and on a low note cut by
   the governor most of its level. And the moment a released voice is dropped
   is the end of the block it fell silent in, so where a host's blocks fell
   decided where its left ear stopped. Its ring is heard out here instead, the
   last of it, apart from the voices: the pools, the governor and the picture
   are as they were (the drawn left reads the same ring, and drops it as it
   always did). One list a layer, room made with the generator, kept in the
   order the voices were born: `sound` sums the tails among the voices in that
   order, so a voice adds the same value at the same place in the sum whether
   it is still in the pool or a tail - otherwise the sum's rounding moved with
   where the host's blocks fell, a bit at a time, and the reverb carried it. */
struct RingTail {
  std::vector<double> ring;
  int at = 0, born = 0, left = 0;
  double quarter = 0, now = 0;
};
struct RingTails {
  std::vector<RingTail> list;
  RingTails() { list.reserve(64); }
};

// The ring read `back` samples behind `at`, between samples: the quarter turn's read.
inline double ringLate(const std::vector<double>& ring, int at, double back) {
  back = std::fmin(kRoundRing - 2, back);
  const int whole = static_cast<int>(std::floor(back));
  const double part = back - whole;
  const int i0 = (at - whole + kRoundRing) % kRoundRing, i1 = (i0 - 1 + kRoundRing) % kRoundRing;
  return ring[static_cast<std::size_t>(i0)] + (ring[static_cast<std::size_t>(i1)] - ring[static_cast<std::size_t>(i0)]) * part;
}

// What `reconcileVoices` and `sound` share with the rest of the core.
struct VoiceContext {
  double rate = 48000;
  int births = 0;
  int restrikes = 0;  // voices struck again while sounding (reconcileVoices), counted as `births` is
  bool chordMoved = true;
  int qMask = 0;            // the key, as a mask of pitch classes; nought is off
  int qHold = 1;
  double qGlide = 1;
  int cutSamples = 1;
  Shaping shaping;
  int shapeFactor = 2;
  std::vector<double> taps2 = lowpassTaps(2), taps4 = lowpassTaps(4);
  Random* random = nullptr;
  std::array<double, 2> mix {};  // left and right, as drawn
  // What is heard (16 Nov): every voice in both ears at the Width, whatever
  // else is held. `sound` says how; filled only when it is asked a width.
  std::array<double, 2> heard {};
  /* Each note (30 Nov): the bend a voice of this hand goes through before the
     sum, or none; the factor the Plane is set to, and whether the governor
     has stepped it down to the base rate (`eachLate`); how far the bend is
     faded in (`eachW`, walked by the generator over the switch time); and the
     heard pair unbent, summed alongside `heard`, which the level match reads. */
  const BendSettings* each = nullptr;
  int eachFactor = 2;
  bool eachLate = false;
  double eachW = 1;
  std::array<double, 2> heardDry {};
  /* Spin on each note (1 Dec): the settings a voice of this hand goes through
     before the sum, or none, and how far it is faded in (`spinW`). */
  const SpinSettings* spin = nullptr;
  double spinW = 1;
  /* The phase's push on this hand, in quarters of each voice's period (21 Dec):
     Poly's turn of a voice's left lane past its right, as the Phase turns a
     dyad's upper lane. Until then gen.phase was read on the dyad's path only,
     so in Poly a third of Memory's push, and any route a player put on the
     phase, did nothing (pieces/picturegrade.py found it on Slow pad). */
  double turnPush = 0;
  /* Orbit on each note (1 Dec): the settings, or none, its fade in, and
     whether the governor has the bank's upper four out (`orbitHighOut`:
     their rings emptied once faded). */
  const OrbitSettings* orbit = nullptr;
  double orbitW = 1;
  bool orbitHighOut = false;
  OrbitTails* orbitTails = nullptr;  // the hand's rings let go, rung out after its voices (orbit.h)
  /* The further Planes on each note (R5): those live on this hand this
     sample, in the rack's order, each what the first-made's fields above are
     for it - its bend, Spin and Orbit or none, their fades and its tails - and
     which of a voice's three sets it reads (`unit`, 1 to 3, as the rack's).
     `dry` and `wet` are the hand's sum just before and after its bend, which
     its level match reads, as `heardDry` and the heard pair are the first's.
     `inRack` says a further Plane stands in the rack at all, so a voice born
     takes its states and its Mallets are struck. */
  struct NoteUnit {
    int unit = 1;
    const BendSettings* each = nullptr;
    int eachFactor = 2;
    bool eachLate = false;
    double eachW = 1;
    const SpinSettings* spin = nullptr;
    double spinW = 1;
    const OrbitSettings* orbit = nullptr;
    double orbitW = 1;
    bool orbitHighOut = false;
    OrbitTails* orbitTails = nullptr;
    std::array<double, 2> dry {}, wet {};
  };
  std::array<NoteUnit, kRackPlanes - 1> more {};
  int moreCount = 0;
  bool inRack = false;
  /* What retired voices leave: a quarter turn's ring and a shaper each, for
     the next voices born to take rather than make. A voice made both the
     first time it turned or was shaped, 33 kilobytes, so every note struck -
     and every step of an arpeggio - allocated on the audio thread (G8). Room
     for as many as are kept is made here, with the generator; one retired
     past that is let go. */
  static constexpr std::size_t kSpares = 64;
  std::vector<std::vector<double>> spareRings;
  std::vector<Shaper> spareShapers;
  /* The further Planes' sets (R5), every one made here, with the generator:
     as many as there are spares of anything, so a voice past them (a chord of
     more than sixty-four, which the governor never lets play with a further
     Plane's cost on each) plays its further Planes as nothing rather than
     making one on the audio thread. */
  std::vector<std::unique_ptr<NoteStates>> spareNotes;

  explicit VoiceContext(double r)
      : rate(r), qHold(std::max(1, static_cast<int>(jsRound(0.025 * r)))),
        cutSamples(std::max(1, static_cast<int>(jsRound(r * 0.01)))) {
    spareRings.reserve(kSpares);
    spareShapers.reserve(kSpares);
    spareNotes.reserve(kSpares);
    for (std::size_t k = 0; k < kSpares; k++) spareNotes.push_back(std::make_unique<NoteStates>());
  }
};

/* A voice's ring handed to the tails, where it is heard out on the left:
   as long as the Width puts its left behind, and two samples. Where there is
   no room, or no ring, it goes as it did. */
inline std::size_t tailRing(Voice& v, RingTails* tails, double quarter) {
  if (tails == nullptr || v.ring.empty() || tails->list.size() >= tails->list.capacity()) return std::numeric_limits<std::size_t>::max();
  RingTail t;
  t.ring = std::move(v.ring);
  v.ring.clear();
  t.at = v.at;
  t.born = v.born;
  t.quarter = quarter;
  // Long enough for its left at any Width, a quarter at most.
  t.left = 2 + static_cast<int>(std::ceil(std::fmin(kRoundRing - 2, quarter)));
  auto& list = tails->list;
  std::size_t at = 0;
  while (at < list.size() && list[at].born < t.born) at++;
  list.insert(list.begin() + static_cast<long>(at), std::move(t));
  return at;
}
// The quarter a voice let go is heard at: held once it fell silent, or its own now.
inline double quarterOf(const Voice& v, double rate) {
  if (v.stillQuarter >= 0) return v.stillQuarter;
  const double hz = std::fabs(v.hz);
  return hz > 0 ? rate / (4 * hz) : 0;
}

// A voice let go: what it made is kept for the next voice born.
inline void retireVoice(Voice& v, VoiceContext& c) {
  if (v.ring.capacity() > 0 && c.spareRings.size() < c.spareRings.capacity()) c.spareRings.push_back(std::move(v.ring));
  if (v.shp && c.spareShapers.size() < c.spareShapers.capacity()) {
    c.spareShapers.push_back(std::move(*v.shp));
    v.shp.reset();
  }
  if (v.more && c.spareNotes.size() < c.spareNotes.capacity()) c.spareNotes.push_back(std::move(v.more));
}

// The voices against what the keyboard now asks of this layer: notes kept
// where they are held, new ones born at nought - or, joining notes already
// held, in step with them (P6, harmony as geometry) - released ones let go into
// their tails, and the oldest tails cut past `kPolyTails`. No list at all is
// the layer switched off, and empties it.
inline void reconcileVoices(std::vector<Voice>& voices, const std::vector<NoteWant>* list, const LayerTone& tone,
                            double& glideFrom,
                            VoiceContext& c) {
  c.chordMoved = true;
  // Each let go into the spares first (R5: a further Plane's sets are kept, never freed here).
  if (list == nullptr) { for (auto& v : voices) retireVoice(v, c); voices.clear(); return; }
  // Copied before any birth: a voice born below may move the vector. The
  // lowest held voice is the reference only where held voices are out of step
  // (a key retuned under it); in step, any would do. See the page's comment.
  double refSpan = 0, refFreq = 0;
  for (const auto& v : voices) {
    if (v.held && !v.gone && v.freq > 0 && (refFreq == 0 || v.freq < refFreq)) { refFreq = v.freq; refSpan = v.span; }
  }
  for (auto& v : voices) v.wanted = false;
  // Orbit's Mallet shifts each voice struck in the same sample as others: a
  // burst not yet sounded (age nought) was struck this sample, whether in this
  // call or an earlier one - a chord from MIDI arrives a note per call.
  int struckTogether = 0;
  for (const auto& v : voices) if (v.mallet.age == 0) struckTogether++;
  for (const auto& want : *list) {
    const auto gains = roleGains(want.role);
    Voice* voice = nullptr;
    for (auto& v : voices) if (v.held && v.note == want.note) { voice = &v; break; }
    /* A key struck again while its voice still sounds - under the sustain
       pedal, its key up (7 Dec, the owner's "its latched") - strikes that
       voice again, as a piano's hammer strikes its own strings: its
       envelopes climb again from where they are, at the new velocity (the
       Retrigger's restrike), and Orbit's Mallet is struck as at a birth. Not
       a second voice beside it: in step with the first, a sustained sound
       doubled for the length of its release. */
    if (voice != nullptr && voice->strike != want.strike) {
      voice->strike = want.strike;
      voice->restruck = ++c.restrikes;
      voice->envSmooth.arm(c.rate); voice->fenvSmooth.arm(c.rate);  // over a sounding voice (mseg.h, StrikeSmooth)
      voice->env.restrike(want.velocity);
      voice->fenv.restrike(want.velocity);
      const double malletAt = kOrbitMalletTurn * struckTogether++;
      voice->mallet.strike(want.velocity, malletAt);
      if (voice->more) for (auto& n : *voice->more) n.mallet.strike(want.velocity, malletAt);
    }
    if (voice == nullptr) {
      // Glide in Poly: the newest voice, held or in its tail, is where the
      // last note had got to, and a new one slides from there (the page says
      // why). Read before the birth, which may move the vector.
      double from = 0;
      int newest = -1;
      for (const auto& v : voices) if (v.born > newest) { newest = v.born; from = v.hz; }
      // With none left - each is dropped once its release is over - the
      // layer's last note's pitch, as Dyad's and Mono's glide remembers it.
      if (newest < 0) from = glideFrom;
      glideFrom = want.freq;
      voices.emplace_back(c.rate, tone);
      voice = &voices.back();
      voice->note = want.note;
      voice->strike = want.strike;
      voice->span = refFreq > 0 ? refSpan * (want.freq / refFreq) : 0;
      voice->phase = voice->span - kPhaseWrap * std::floor(voice->span / kPhaseWrap);
      voice->gains = gains; voice->targets = gains;
      voice->born = ++c.births;
      voice->bendMode = 0;
      const double malletAt = kOrbitMalletTurn * struckTogether++;
      voice->mallet.strike(want.velocity, malletAt);
      // A further Plane's sets (R5), struck with the first's.
      if (c.inRack && !c.spareNotes.empty()) {
        voice->more = std::move(c.spareNotes.back());
        c.spareNotes.pop_back();
        for (auto& n : *voice->more) { n.fresh(); n.mallet.strike(want.velocity, malletAt); }
      }
      voice->hz = from > 0 ? from : want.freq;
      voice->env.reset(0);
      voice->env.gate(true, want.velocity);
      voice->fenv.reset(0);
      voice->fenv.gate(true, want.velocity);
    }
    voice->wanted = true;
    voice->freq = want.freq;
    voice->inner = innerRole(want.role);  // the budget cuts an inner voice first
    voice->targets = gains;
    voice->rounds = roundsRole(want.role);
  }
  for (auto& v : voices) {
    if (v.held && !v.wanted) { v.held = false; v.env.gate(false, 0); v.fenv.gate(false, 0); }
  }
  /* Past kPolyTails, the oldest tails are faded out over the governor's
     cut (`cutSamples`, 10 ms) rather than erased: until 24 Nov they were taken
     out in one sample, mid-release, which is a click on every fast chord past
     eight tails (the owner's, on Harmonic tone). A tail already fading is not
     counted, and leaves once its fade is done, as the governor's do. Only
     past twice the number, keys struck faster than a fade can finish, is the
     oldest still erased, so the voices never outgrow the room kept for them. */
  int tails = 0, fading = 0;
  for (const auto& v : voices) {
    if (v.held) continue;
    if (v.gone || v.fade > 0) fading++; else tails++;
  }
  for (std::size_t v = 0; v < voices.size() && tails + fading > 2 * kPolyTails; v++) {
    if (!voices[v].held) {
      if (voices[v].gone || voices[v].fade > 0) fading--; else tails--;
      retireVoice(voices[v], c); voices.erase(voices.begin() + static_cast<long>(v)); v--;
    }
  }
  for (auto& v : voices) {
    if (tails <= kPolyTails) break;
    if (!v.held && !v.gone && v.fade == 0) { v.fade = c.cutSamples; tails--; }
  }
}

/* Each note (30 Nov): one voice's heard pair through the Plane's bend, before
   the voices are summed, so no note bends against another. At the Plane's
   factor in the voice's own oversampler, as late as the Plane's; stepped down
   by the governor, the bend at the base rate on the pair as late as that
   (BendOversampler::stepLate), and the high-rate ring filled again from the
   history on the way back up. At 1x it is the bend alone, with no delay, as
   the Plane's is. Faded in and out over the switch time, as the Plane's own
   stage is, against the pair as it came. */
// A bend on one voice's pair, with its oversampler and how it last ran: the first-made Plane's or a further one's (R5).
inline void eachBendOf(BendOversampler& os, int& mode, const BendSettings& b, int factor, bool late, double w,
                       const VoiceContext& c, double& x, double& y) {
  const double dx = x, dy = y;
  const auto op = [&b](double& px, double& py) { bendPoint(b, px, py); };
  if (factor <= 1) {
    bendPoint(b, x, y);
  } else {
    const int want = late ? 1 : factor;
    if (mode != want) {
      const int f = factor == 4 ? 4 : 2;
      if (mode == 0 || os.factor != f) os.reset(f, f == 4 ? c.taps4 : c.taps2);
      else if (mode == 1) os.refill(op);
      mode = want;
    }
    if (want == 1) os.stepLate(x, y, op);
    else os.step(x, y, op);
    x = os.outX; y = os.outY;
  }
  if (w < 1) { x = switchBlend(dx, x, w); y = switchBlend(dy, y, w); }
}
inline void eachBend(Voice& v, const VoiceContext& c, double& x, double& y) {
  eachBendOf(v.bendOs, v.bendMode, *c.each, c.eachFactor, c.eachLate, c.eachW, c, x, y);
}

/* The further Planes on one voice (R5), after the first-made's, in the
   rack's order: each its bend, its Spin and its Orbit, as the first's are run
   above them, on the pair as it comes, with its own state in the voice's set.
   An Orbit rings what comes to it: where no Plane before it has acted on the
   note this sample (`touched`), that is the voice itself, read at its full
   quarter turn as the first's Orbit reads it (`full`), so a lone Orbit sounds
   the same whichever Plane it is; after another Plane, the pair those made,
   at the Width it is heard at, as the first's Orbit on a Dyad's pair is. */
inline void noteUnits(Voice& voice, VoiceContext& c, double f, double amp, Cplx full, bool touched, double& hx, double& hy) {
  for (int k = 0; k < c.moreCount; k++) {
    VoiceContext::NoteUnit& u = c.more[static_cast<std::size_t>(k)];
    NoteState& n = (*voice.more)[static_cast<std::size_t>(u.unit - 1)];
    if (u.each) {
      u.dry[0] += hx; u.dry[1] += hy;
      eachBendOf(n.bendOs, n.bendMode, *u.each, u.eachFactor, u.eachLate, u.eachW, c, hx, hy);
      u.wet[0] += hx; u.wet[1] += hy;
    }
    if (u.spin) {
      if (n.spinMode == 0) { n.spin.clear(); n.spinMode = 1; }
      double nx = hx, ny = hy;
      spinStep(*u.spin, n.spin, std::fabs(f), c.rate, nx, ny);
      if (u.spinW < 1) { hx = switchBlend(hx, nx, u.spinW); hy = switchBlend(hy, ny, u.spinW); }
      else { hx = nx; hy = ny; }
    }
    if (u.orbit) {
      if (n.orbitMode == 0) { n.orbit.clear(); n.orbitMode = 1; }
      if (u.orbitHighOut) n.orbit.clearHigh();
      n.orbitHz = std::fabs(f);
      const Cplx z = orbitStrike(*u.orbit, n.mallet, c.rate, voice.phase, n.orbitHz, amp, touched ? Cplx(hx, hy) : full);
      const Cplx ring = orbitRing(*u.orbit, n.orbit, n.orbitHz, c.rate, z);
      const double dry = 1 - u.orbitW * (1 - n.orbit.trim);
      hx = dry * hx + u.orbitW * ring.real(); hy = dry * hy + u.orbitW * ring.imag();
    }
    touched = true;
  }
}

// One sample of a layer: every voice summed into the picture's pair, `c.mix`,
// and, given a `width` of nought to one, into the heard pair, `c.heard`.
//
// The heard pair (16 Nov, the owner's, after web/docs/both-ears.md): each
// voice in both ears at full, its left `width` of a quarter of its own period
// behind its right, read from the same ring the quarter turn reads. So at
// nought a voice is the same in both ears, at one it is the quarter turn - a
// lone note as it was drawn and heard before - and between, a turn of the
// note's own cycle rather than a fixed delay, which would leave a low note
// nearly mono and comb-filter a high one. None of it depends on what else is
// held: the roles' lean (P4) and the turn's glide are the picture's, and a
// note no longer moves between the ears as others join it. The picture is
// `c.mix` as it was, to the bit (core/tests/pieces/ears.py).
//
// `round` is the quarter turn (polyRound until 16 Nov): the generator always
// asks it now, and it stays a switch here for the functions' recordings.
/* A shaper run over the wave's own past before it takes `w`, so its history
   continues the wave rather than holding what went in before (Shaper::prime
   says why a step into it clicks through a fold): the plain shape at the
   kShaperPast phases before `phase`, at `f` hertz, moved to meet `w` where
   the oscillator or Scan made it something else, so the join has no step.
   A Poly voice born in step with held ones (24 Nov), and Dyad's and Mono's
   shapers when a note from silence starts the phase again (9 Dec). */
inline void runOverPast(Shaper& shp, const Shaping& sh, Shape shape, double phase, double f, double rate,
                        const WaveTables& bars, double amount, double w) {
  const double step = std::fabs(f) / rate, now = waveAt(shape, phase, step, bars, amount);
  for (int k = kShaperPast; k >= 1; k--) {
    double at = phase - k * kTwoPi * f / rate;
    at -= kPhaseWrap * std::floor(at / kPhaseWrap);
    shp.step(waveAt(shape, at, step, bars, amount) + (w - now), sh);
  }
}

inline void sound(std::vector<Voice>& voices, const LayerTone& tone, const WaveTables& bars, double amount,
                  double bend, double duck, double dt, double roleGlide, const VoiceFx& vx, VoiceContext& c,
                  bool round = false, double glide = 1, double width = -1, RingTails* tails = nullptr) {
  c.mix = { 0, 0 };
  c.heard = { 0, 0 };
  c.heardDry = { 0, 0 };
  const bool hearing = width >= 0;
  const bool bending = hearing && c.each != nullptr;
  const bool spinning = hearing && c.spin != nullptr;
  const bool orbiting = hearing && c.orbit != nullptr;
  /* Orbit's rings let go (orbit.h), before the voices, so a ring a voice
     hands over in this sample rings on from the next: nothing is added where
     there are none, so no other sound's sum moves. */
  if (orbiting && c.orbitTails != nullptr && c.orbitTails->n > 0) {
    const Cplx ring = orbitTailsStep(*c.orbit, *c.orbitTails, c.rate, c.orbitHighOut);
    c.heard[0] += c.orbitW * ring.real(); c.heard[1] += c.orbitW * ring.imag();
  }
  // And the further Planes' (R5), each its own, after the first's; their level matches' sums from nought.
  const int more = hearing ? c.moreCount : 0;
  for (int k = 0; k < more; k++) {
    auto& u = c.more[static_cast<std::size_t>(k)];
    u.dry = { 0, 0 }; u.wet = { 0, 0 };
    if (u.orbit && u.orbitTails != nullptr && u.orbitTails->n > 0) {
      const Cplx ring = orbitTailsStep(*u.orbit, *u.orbitTails, c.rate, u.orbitHighOut);
      c.heard[0] += u.orbitW * ring.real(); c.heard[1] += u.orbitW * ring.imag();
    }
  }
  // The rings of voices let go, heard out on the left (RingTail says why),
  // summed among the voices in the order they were born.
  const bool tailing = hearing && tails != nullptr;
  std::size_t nextTail = 0;
  if (tailing) {
    for (auto& t : tails->list) {
      t.ring[static_cast<std::size_t>(t.at)] = 0;
      t.now = ringLate(t.ring, t.at, std::fmax(0.0, width + c.turnPush) * t.quarter);
      t.at = (t.at + 1) % kRoundRing;
      t.left--;
    }
  }
  const auto tailsBefore = [&](int born) {
    if (!tailing) return;
    while (nextTail < tails->list.size() && tails->list[nextTail].born < born) {
      // A tail is a voice already cut and faded to nothing, heard out unbent (its oversampler went with it).
      const double now = tails->list[nextTail++].now;
      c.heard[0] += now;
      if (bending) c.heardDry[0] += now;
      for (int k = 0; k < more; k++) {
        auto& u = c.more[static_cast<std::size_t>(k)];
        if (u.each) { u.dry[0] += now; u.wet[0] += now; }
      }
    }
  };
  for (auto& voice : voices) {
    if (voice.gone) continue;
    if (glide >= 1) voice.hz = voice.freq;
    else voice.hz += (voice.freq - voice.hz) * glide;
    const double f = c.qMask ? quantise(voice.q, voice.hz * bend, c.qMask, c.qHold, c.qGlide) : voice.hz * bend;
    voice.phase += kTwoPi * f * dt;
    voice.span += kTwoPi * f * dt;
    if (voice.phase >= kPhaseWrap) voice.phase -= kPhaseWrap;
    if (voice.phase < 0) voice.phase += kPhaseWrap;
    double wave;
    if (tone.noise) {
      if (!voice.nz) voice.nz.emplace(*c.random);
      wave = noiseStep(*voice.nz, tone.noiseShape, voice.phase, std::fabs(f) / c.rate, *c.random);
    } else if (vx.on && voice.painted && vx.scanW > 0) {
      // The oscillator mixes Scan in itself, so a painted voice hands it a copy with its own tables.
      VoiceFx own = vx;
      own.scanPrev = voice.paintPrev; own.scanNext = voice.paintNext;
      wave = oscStep(voice.osc, voice.phase, 0, f, tone, bars, amount, own, c.rate);
    } else if (vx.on) {
      wave = oscStep(voice.osc, voice.phase, 0, f, tone, bars, amount, vx, c.rate);
    } else {
      wave = waveAt(tone.shape, voice.phase, std::fabs(f) / c.rate, bars, amount);
    }
    double w = wave;
    // Scan, where the oscillator is off: under it, `oscStep` has mixed it in.
    // A painted voice reads its own ring's tables in place of the layer's.
    if (vx.scanW > 0 && !vx.on && !tone.noise) {
      // The oscillator's first copy's memo of Scan's level, which is idle while the oscillator is off.
      ScanLevelMemo* memo = &voice.osc.scanLevel[0];
      w = voice.painted ? scanMix(w, voice.paintPrev, voice.paintNext, voice.phase, std::fabs(f) / c.rate, vx.scanX, vx.scanW, memo)
                        : scanMix(w, vx.scanPrev, vx.scanNext, voice.phase, std::fabs(f) / c.rate, vx.scanX, vx.scanW, memo);
    }
    if (vx.shapeRun) {
      if (!voice.shp || voice.shp->factor() != c.shapeFactor) {
        const auto& taps = c.shapeFactor == 4 ? c.taps4 : c.taps2;
        if (!voice.shp && !c.spareShapers.empty()) { voice.shp.emplace(std::move(c.spareShapers.back())); c.spareShapers.pop_back(); }
        if (voice.shp) voice.shp->reset(c.shapeFactor, taps);
        else voice.shp.emplace(c.shapeFactor, taps);
        /* A voice born in step with held ones starts at a sample that is not
           nought: its shaper is run first over the wave's own past, so the
           first sample continues a wave rather than stepping out of silence
           (Shaper::prime says why). The past is the plain shape's, moved to
           meet this sample where the oscillator or Scan made it something else,
           so the join has no step; noise has no past and holds its sample. */
        if (tone.noise) voice.shp->prime(w, c.shaping);
        else runOverPast(*voice.shp, c.shaping, tone.shape, voice.phase, f, c.rate, bars, amount, w);
      } else if (vx.shapeFresh) {
        voice.shp->clear();
      }
      w = switchBlend(w, voice.shp->step(w, c.shaping), vx.shapeW);
    }
    if (vx.crushing) w = crushStep(voice.cr, w, tone, vx, c.rate);
    if (vx.filtering) w = svfStep(voice.vcf, w, vcfCoef(voice.vcf, tone, f, voice.fenvSmooth(voice.fenv.step()), vx.vcfPush, vx.cut, c.rate), vx.vcfK, tone.vcfType);
    // The voice's level and amp envelope by name, which the Mallet's burst follows: the same product, to the bit.
    const double amp = vx.level * duck * voice.envSmooth(voice.env.step());
    double a = amp * w;
    // A voice born or sounding while Orbit is out is never struck late, when Orbit comes in.
    if (!orbiting) voice.mallet.age = -1;
    // And a further Plane's (R5), on each set whose Orbit is not ringing on this hand now.
    if (voice.more) {
      int ringing = 0;
      for (int k = 0; k < more; k++) if (c.more[static_cast<std::size_t>(k)].orbit) ringing |= 1 << (c.more[static_cast<std::size_t>(k)].unit - 1);
      for (std::size_t k = 0; k < voice.more->size(); k++) if (!(ringing & (1 << k))) (*voice.more)[k].mallet.age = -1;
    }
    bool cut = false;
    if (voice.fade > 0) {
      a *= 0.5 - 0.5 * std::cos(kPi * voice.fade / c.cutSamples);
      if (--voice.fade == 0) { voice.gone = true; cut = true; }
    }
    auto& g = voice.gains;
    const auto& t = voice.targets;
    g[0] += (t[0] - g[0]) * roleGlide;
    g[1] += (t[1] - g[1]) * roleGlide;
    const double turnTo = round && voice.rounds ? 1 : 0;
    voice.turn += (turnTo - voice.turn) * roleGlide;
    /* The quarter turn delays the LEFT channel, so the right leads by a
       quarter of the period, as a dyad's lone note's right channel leads at
       its default Phase of a quarter turn. Until 15 Nov it delayed the right,
       which put the right a quarter LATE: the same circle traced the other way
       round, so a note alone in Poly drew the mirror of the one in Dyad or
       Mono, and Scan and the picture, reading the figure, made a different
       sound of it (the owner heard it: after-stage-5.md, Owner's list). A
       right channel three quarters late would lead by a quarter on a sine,
       but the drawbars' 16' runs the phase over two cycles, so it would have
       to be seven quarters late, and that is a silent right ear for a low
       note's first fifteen milliseconds; a quarter's lag on the left is the
       dyad exactly, whatever the wave, the whole voice a quarter of its
       period later on the left. Written whenever the switch is on, and glided
       over the mix's length (the page says why). */
    double left = a;
    if (round || hearing || voice.turn > 1e-9) {
      if (voice.ring.empty()) {
        if (!c.spareRings.empty()) { voice.ring = std::move(c.spareRings.back()); c.spareRings.pop_back(); }
        voice.ring.assign(kRoundRing, 0.0);
        voice.at = 0;
      }
      voice.ring[static_cast<std::size_t>(voice.at)] = a;
      const auto lateBy = [&](double back) { return ringLate(voice.ring, voice.at, back); };
      const double quarter = f > 0 ? c.rate / (4 * std::fabs(f)) : 0;
      /* The drawn quarter turned further by the phase's push, a full push a
         half turn more, as the dyad's Phase reads it (push x pi). Never
         earlier than now: a ring is read back, not ahead. */
      const double late = lateBy(std::fmax(0.0, 1 + c.turnPush) * quarter);
      // At one, with the pitch its own, the drawn quarter's read: a lone note heard as it was, to the bit.
      if (hearing) {
        if (!voice.held && voice.env.stage() == Mseg::Stage::Idle && voice.stillQuarter < 0) voice.stillQuarter = quarter;
        const double heardQuarter = voice.stillQuarter >= 0 ? voice.stillQuarter : quarter;
        tailsBefore(voice.born);
        /* And the heard turn with it. A known limitation (21 Dec, the owner's
           choice over scaling it down): a deep route of a player's on the
           phase, half its travel or more, turns a voice's ears towards
           opposite, so a Poly pad folded to mono loses 5 to 7 dB; Memory's own
           push, 0.3 at most, stays within what a dyad does at the same amount. */
        double hx = lateBy(std::fmax(0.0, width + c.turnPush) * heardQuarter), hy = a;
        if (bending) {
          c.heardDry[0] += hx; c.heardDry[1] += hy;
          eachBend(voice, c, hx, hy);
        }
        // Spin (1 Dec) at the voice's own pitch, its state emptied the first time it runs.
        if (spinning) {
          if (voice.spinMode == 0) { voice.spin.clear(); voice.spinMode = 1; }
          double nx = hx, ny = hy;
          spinStep(*c.spin, voice.spin, std::fabs(f), c.rate, nx, ny);
          if (c.spinW < 1) { hx = switchBlend(hx, nx, c.spinW); hy = switchBlend(hy, ny, c.spinW); }
          else { hx = nx; hy = ny; }
        }
        /* Orbit (1 Dec): its ring worked out from the voice at its full quarter
           turn, whatever the Width (orbit.h says why), and added to what is heard. */
        if (orbiting) {
          if (voice.orbitMode == 0) { voice.orbit.clear(); voice.orbitMode = 1; }
          if (c.orbitHighOut) voice.orbit.clearHigh();
          voice.orbitHz = std::fabs(f);
          // The Mallet's burst into what the modes hear, never into the dry (orbit.h).
          const Cplx z = orbitStrike(*c.orbit, voice.mallet, c.rate, voice.phase, voice.orbitHz, amp, Cplx(lateBy(heardQuarter), a));
          const Cplx ring = orbitRing(*c.orbit, voice.orbit, voice.orbitHz, c.rate, z);
          const double dry = 1 - c.orbitW * (1 - voice.orbit.trim);
          hx = dry * hx + c.orbitW * ring.real(); hy = dry * hy + c.orbitW * ring.imag();
        }
        // The further Planes (R5), on a set taken now if the voice was born before them.
        if (more > 0) {
          if (!voice.more && !c.spareNotes.empty()) {
            voice.more = std::move(c.spareNotes.back());
            c.spareNotes.pop_back();
            for (auto& n : *voice.more) n.fresh();
          }
          if (voice.more) noteUnits(voice, c, f, amp, Cplx(lateBy(heardQuarter), a), bending || spinning || orbiting, hx, hy);
        }
        c.heard[0] += hx;
        c.heard[1] += hy;
      }
      voice.at = (voice.at + 1) % kRoundRing;
      const double t = voice.turn, u = 1 - t;
      if (t > 0) left = (u * a + t * late) / std::sqrt(u * u + t * t);
    } else if (voice.turn != 0) {
      voice.turn = 0;
    }
    c.mix[0] += left * g[0]; c.mix[1] += a * g[1];
    /* A voice faded out by the governor or past kPolyTails is skipped from
       the next sample, though it is erased only at the block's end: its Orbit
       ring goes to the tails now, so it is not missing for the block's rest. */
    if (cut && orbiting && c.orbitTails != nullptr && voice.orbitMode != 0) {
      if (orbitLoudest(voice.orbit) >= 1e-5) c.orbitTails->keep(voice.orbit, voice.orbitHz, voice.born, c.cutSamples);
      voice.orbitMode = 0;
    }
    if (cut && voice.more) {
      for (int k = 0; k < more; k++) {
        auto& u = c.more[static_cast<std::size_t>(k)];
        NoteState& n = (*voice.more)[static_cast<std::size_t>(u.unit - 1)];
        if (!u.orbit || u.orbitTails == nullptr || n.orbitMode == 0) continue;
        if (orbitLoudest(n.orbit) >= 1e-5) u.orbitTails->keep(n.orbit, n.orbitHz, voice.born, c.cutSamples);
        n.orbitMode = 0;
      }
    }
    // The governor's fade done: the ring heard out from the next sample, and not in this one's sum again.
    if (cut && tailing) {
      const std::size_t at = tailRing(voice, tails, f > 0 ? c.rate / (4 * std::fabs(f)) : 0);
      if (at != std::numeric_limits<std::size_t>::max() && at <= nextTail) nextTail++;
    }
  }
  tailsBefore(std::numeric_limits<int>::max());
  // Tails heard out: their rings back to the spares, the rest kept in order.
  if (tailing) {
    auto& list = tails->list;
    std::size_t keep = 0;
    for (std::size_t k = 0; k < list.size(); k++) {
      if (list[k].left > 0) { if (keep != k) list[keep] = std::move(list[k]); keep++; continue; }
      if (c.spareRings.size() < c.spareRings.capacity()) c.spareRings.push_back(std::move(list[k].ring));
    }
    while (list.size() > keep) list.pop_back();
  }
}

}  // namespace scope
