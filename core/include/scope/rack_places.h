// The places of the core's rack (free-rack R1, 1 Dec; web/docs/free-rack.md):
// one a type in R1, in today's order, which is RACK_DEFAULT's. A place's
// number is the core's own and never stored - the upper hand's own modules
// by bit (1 << place), the routings' slots by place - so it grew into a
// table of instances (R4) without a saved code changing what it means.
//
// Since R4 (3 Dec) the table has a slot for each instance the rack may hold:
// the first seven are the types' own places, where the first-made instance
// of each type - the lowest number the rack holds of it - always stands, so
// a rack of one of each is R1's to the bit and the Picture's pushes and the
// host's knobs (which go to the first-made, decisions 3 and 4) land on the
// slots they always did; every further instance of a type stands in one of
// the slots after them, which the brain gives it while it lives. A slot's
// number is still the core's own and never stored.

#pragma once

namespace scope {

enum RackPlace : int { kRackPlane, kRackSpace, kRackEq, kRackPhaser, kRackChorus, kRackDelay, kRackReverb, kRackRotary, kRackPlaces };
inline constexpr const char* kRackCodes[kRackPlaces] = { "pl", "sp", "eq", "ph", "ch", "dl", "rv", "ro" };
/* Today's seven (free-rack decision 1): the types a rack with no `rack` field
   holds, one of each, the first seven places. The Rotary (8 Dec,
   web/docs/rotary-speaker.md), the eighth type, is not among them: it comes in
   with Add, so the rack nobody grew is what it was and fits as it did. Its
   place is a type's own slot like the others', so a rack's first Rotary stands
   in it; every further module's slot is after the eight. */
inline constexpr int kRackToday = 7;
static_assert(kRackRotary == kRackToday, "the types a new sound starts with are the places before the Rotary");

/* How many modules a rack may hold (decision 7: sixteen on the chord), and
   so the slots: the types' seven, and room for every other module of a rack
   of sixteen of one type. */
inline constexpr int kRackCap = 16;
inline constexpr int kRackSlots = kRackPlaces + kRackCap - 1;
/* How many Planes a rack may hold (R5, 3 Dec; decision 7's four on each
   note): the first-made in its type's own place and up to three further,
   each in a slot after the seven, stacked at the top in the order they were
   made (decision 9). A further Plane acts on each note in Poly, in the voice
   before the sum, and on the pair in Mono and Dyad, as the first does; what
   it costs a voice the governor counts (generator.h), and the cap of four is
   what bounds it, with no ceiling of its own (free-rack.md, R5 as built,
   says why). */
inline constexpr int kRackPlanes = 4;

/* What the rack costs, in the governor's units - the Plane's own pass at 2x
   is 30 (4 Dec, the owner's call; R4 measured and left it). budget.py's rack
   case, natively, eleven rounds alone on the machine, every case once a round
   in a turned order and read against the same round's rig with nothing in the
   rack on and with the Plane at 2x. Three things the measure found:

   - Costs do not add as R4 read them. Each type alone, one hand, was 14.1,
     12.5, 19.7, 13.1, 13.9 and 21.7 a pass (the medians), but all six on
     were 48.8, not the 95 those sum to. The rack has a running cost, paid
     once while any module but a Plane runs - the pairs through the rack's
     loop at all - and the singles and the six agree on it exactly: 95 is six
     of it and the types' shares, 48.8 one and the shares, so it is 9.2 and
     the shares 4.9, 3.3, 10.5, 3.9, 4.7 and 12.5.
   - Two hands are not twice one. A module does part of its work once a rack
     a sample (Rack::tick: the phaser's sweep and its two coefficients, the
     chorus's sine) and part on each pair (Rack::step), and two hands double
     only the pairs. Each type alone in two hands (18.7, 18.0, 24.5, 20.7,
     21.3, 38.6 over the same hands bare) and all six (79.6) split the running
     cost about 6 a rack and 3 a pair, and each type's share into its tick
     and its pair part.
   - A further module is dearer than its type's share. Each type's second
     beside its first, one hand and two: 13.0/14.3, 9.8/14.2, 27.8/38.6,
     14.5/21.1, 17.5/23.5 and 31.8/113.4 in the governor's units over the
     first alone - a further reverb in two hands four times its first's
     pair work, most likely its networks, four pairs of them a reverb,
     crowding the cache the first's use. So the further modules have their
     own two terms, fitted to those as the first-made's are to theirs.
   - The modes on top hold as measured on 1 Dec: Drift 19.6 over the Chorus
     (kDriftCost 20), the shift 6.9 over the Delay (9), Phosphor nothing to
     speak of (2).

   Set in whole units at the dear end, so that every case measured asks the
   governor at least its median and no more than 1.15 of it: a module alone
   15 to 24 a pass (measured 12.5 to 21.7), all six 55 (48.8), all six in two
   hands 90 (79.6), a further module beside its first 14 to 112 (measured 9.8
   to 113.4). The Plane bending beside the rack shares about 5 of the
   running cost, which is still asked. Until 4 Dec the first-made of each
   type were one lump of 5.3 a pass while any of them ran; now every module,
   first-made or further, is costed by these (generator.h's rackTickCost and
   rackPairCost). kRackCost, a further module's whole share a pass, is what
   the ceiling counts, as it always was. */
/* The Rotary's (8 Dec), by the same measure on budget_cpp, seven rounds alone on the machine, each case beside the
   same rack with its Mix at nought: alone 44.9 a pass in one hand and 67.3 in two (asked 46 and 68), a further one
   beside its first 30.6 and 47.2 (asked 32 and 50). The rounds ran from half to twice their medians, as the other
   types' did in a busy container. */
inline constexpr double kRackRunCost = 6, kRackRunPairCost = 4;
inline constexpr double kRackTick[kRackPlaces] = { 0, 3, 1, 9, 0, 1, 0, 6 };
inline constexpr double kRackPair[kRackPlaces] = { 0, 2, 3, 2, 5, 5, 14, 7 };
inline constexpr double kRackFurtherTick[kRackPlaces] = { 0, 6, 3, 9, 4, 6, 0, 7 };
inline constexpr double kRackFurtherPair[kRackPlaces] = { 0, 1, 3, 6, 4, 3, 28, 9 };
inline constexpr double kRackCost[kRackPlaces] = { 0, 7, 6, 15, 8, 9, 28, 16 };
static_assert(kRackCost[1] == kRackFurtherTick[1] + kRackFurtherPair[1] && kRackCost[2] == kRackFurtherTick[2] + kRackFurtherPair[2]
              && kRackCost[3] == kRackFurtherTick[3] + kRackFurtherPair[3] && kRackCost[4] == kRackFurtherTick[4] + kRackFurtherPair[4]
              && kRackCost[5] == kRackFurtherTick[5] + kRackFurtherPair[5] && kRackCost[6] == kRackFurtherTick[6] + kRackFurtherPair[6]
              && kRackCost[7] == kRackFurtherTick[7] + kRackFurtherPair[7],
              "a further module's share is its tick and its pair");
/* The ceiling (decision 7): the further modules may cost at most this much
   at the worst number of passes, two hands and the heard pair apart, each at
   its further module's share (kRackCost: the running cost is the rack's,
   asked once whatever it holds, never a further module's). One of each type
   is every rack's by right, as it always was, and is not counted against it.
   It was half the voice budget, 175, until 5 Dec, when the measure said that
   could not hold with one of each by right: at the worst passes, each hand
   with its rack its own so every module ticks twice, one of each asks the
   governor 208 (2 x (6 + 2 x 14) + 4 x (4 + 31), and measured within its
   noise), so 175 on top asked 383 of the 350 before a voice played, which the
   governor cannot bring under since it never lets the last voice go. Now it
   is what leaves one plain note in each hand room under the budget after one
   of each: 350 - 208 - 2 x 4.5 = 133, set at 132, 33 a pass (the owner's
   call, 5 Dec). What it costs: one further reverb still fits (112), three
   further delays where four did (36 each), four Spaces, five EQs, two
   phasers, four choruses. The Rotary (8 Dec) is not one of each by right:
   as an eighth, one of each asked 260 at the worst passes, over the budget
   with a note a hand, so it is charged its further share (64 of the 132)
   wherever it stands, first-made or not (setup.h's rackByRight; the owner's
   call over a ceiling of 81, which a further reverb would not have fitted). */
inline constexpr double kRackCeiling = 132;
inline constexpr int kRackWorstPasses = 4;

}  // namespace scope
