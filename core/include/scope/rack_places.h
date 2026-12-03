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

enum RackPlace : int { kRackPlane, kRackSpace, kRackEq, kRackPhaser, kRackChorus, kRackDelay, kRackReverb, kRackPlaces };
inline constexpr const char* kRackCodes[kRackPlaces] = { "pl", "sp", "eq", "ph", "ch", "dl", "rv" };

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

/* What a module costs a pass, by type (R4, the free rack's section 5), in
   the governor's units - the Plane's own pass at 2x is 30: budget.py's rack
   case, each type's module timed in its plain mode beside the same rig with
   it off, natively, at the dear end of eleven rounds (the medians were 13,
   11, 19, 12, 13 and 20). The types' own are still costed as the governor's
   one lump (5.3 while any of them runs, generator.h), so a rack of one of
   each asks it what it always did and every older sound plays to the bit;
   each further module adds its type's cost while it runs. The measure says
   the lump costs one of each far cheaper than it is (all six on are about
   90 a pass natively, not 5.3) - refitting it changes what every sound
   gives up under load, which is the owner's to hear, so R4 leaves it. The
   ceiling (setup.h's rackOver) is worked out from the same numbers. */
inline constexpr double kRackCost[kRackPlaces] = { 0, 14, 12, 20, 13, 14, 21 };
/* The ceiling (decision 7): the further modules may cost at most half the
   voice budget (generator.h's kVoiceBudget, 350) at the worst number of
   passes, two hands and the heard pair apart. One of each type is every
   rack's by right, as it always was, and is not counted against it. */
inline constexpr double kRackCeiling = 175;
inline constexpr int kRackWorstPasses = 4;

}  // namespace scope
