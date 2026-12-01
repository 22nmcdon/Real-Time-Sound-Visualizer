// The places of the core's rack (free-rack R1, 1 Dec; web/docs/free-rack.md):
// one a type in R1, in today's order, which is RACK_DEFAULT's. A place's
// number is the core's own and never stored - the upper hand's own modules
// by bit (1 << place), the routings' slots by place - so it can grow into a
// table of instances (R4) without a saved code changing what it means.

#pragma once

namespace scope {

enum RackPlace : int { kRackPlane, kRackSpace, kRackEq, kRackPhaser, kRackChorus, kRackDelay, kRackReverb, kRackPlaces };
inline constexpr const char* kRackCodes[kRackPlaces] = { "pl", "sp", "eq", "ph", "ch", "dl", "rv" };

}  // namespace scope
