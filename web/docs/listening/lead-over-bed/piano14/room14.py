"""Round 14's 3: the studio's geometry for Room14 (piano14.h), round 13's room13.py with the floor's image from the board's upper face.

    python3 web/docs/listening/lead-over-bed/piano14/room14.py     # tables/room_studio14.txt

Round 13 fed the floor from the board's underside (0.65 m up), in antiphase; section F's first floor dip at the audience, 400 to 520 Hz,
is the upper face's sound reflected in phase (path difference over 343 m/s, the dip at half its inverse). Room14 feeds the floor in
phase over 250 Hz and in antiphase under it, so its image here is the upper face's, 0.72 m up. Everything else is round 13's studio,
its tail level included (Room14 matches round 13's tail within a decibel from 200 Hz to 4 kHz).
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "piano13"))
import room13 as R13
R13.TABLES = os.path.join(HERE, "tables")

def taps14(r, point):
    out = R13.taps(r, point); xp, yp = r["xp"], r["yp"]
    ear = (xp, yp - 1.0, 1.2) if point == "player" else (xp + 4.0, yp, 1.2); src = (xp, yp, 0.72); img = (xp, yp, -0.72)
    r0, ri = math.dist(src, ear), math.dist(img, ear); cls, d, gdb, lp, ild, itd, sp = out[0]; assert cls == 0
    out[0] = (0, (ri - r0) / R13.C, 20 * math.log10(r0 / ri * 10 ** (r["floor"][0] / 20)), lp, ild, itd, sp)
    return out

# the null: the audience's floor dip in phase lands in section F's 400 to 520 Hz, and round 13's underside image would not
def dip(point, z):
    r = R13.ROOMS["studio"]; xp, yp = r["xp"], r["yp"]; ear = (xp + 4.0, yp, 1.2) if point == "audience" else (xp, yp - 1.0, 1.2)
    return R13.C / (2 * (math.dist((xp, yp, z), ear) - math.dist((xp, yp, 0.72), ear)))
assert 400 <= dip("audience", -0.72) <= 520

def main():
    r = R13.ROOMS["studio"]; old = open(os.path.join(HERE, "tables", "room_studio.txt")).read().splitlines()
    lines = ["T 0 %.3f" % r["T"]]
    for pi, point in ((2, "player"), (3, "audience")):
        lines.append([l for l in old if l.startswith("tail %d " % pi)][0])
        for cls, d, gdb, lp, ild, itd, sp in taps14(r, point): lines.append("tap %d %d %.6f %.3f %.0f %.3f %.6f %.6f" % (pi, cls, d, gdb, lp, ild, itd, sp))
    open(os.path.join(HERE, "tables", "room_studio14.txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
    print("floor dip in phase: audience %.0f Hz, player %.0f Hz" % (dip("audience", -0.72), dip("player", -0.72)))

if __name__ == "__main__":
    main()
