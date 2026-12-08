"""Round 13's 3: the near-field room's geometry, by image sources (research-room.md: model, not measurement).

    python3 web/docs/listening/lead-over-bed/piano13/room13.py     # tables/room_<preset>.txt (the tail's level: roomfit13.py)

Three rooms of the research's volumes and reverberation times, a shoebox each (x along the room, y across, z up): the piano's board
centred at (xp, yp), its top 0.72 m up, its underside 0.65, the open lid's treble mouth 1.0; the player 1.0 m in front of it (facing
+y), the audience 4 m out on the lid's side (+x, facing the piano), ears 1.2 m up. Each first-order image of the board in the floor (from
the underside), the ceiling (from the lid's mouth) and the four walls gives a tap: its delay and level against the direct path
(spreading alone, then the surface's |R| as a gain and its loss over 1 kHz as a low pass), its class for the lid's room send (the
research's table E), and its place between the ears (a level difference of 6 dB and a delay of 0.65 ms at 90 degrees, by the sine of
its azimuth). The floor is three sub-taps spread +-0.2 ms at the audience and +-1 ms at the player, and at the player 4 dB further down
over 1 kHz for the keybed and case (the research's -3 to -6), as a low pass.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TABLES = os.path.join(HERE, "tables")
C = 343.0
ROOMS = {   # X, Y, Z (m), T (s), the piano's centre (xp, yp), floor |R| dB and its low pass (Hz), walls' |R| dB and low pass, ceiling's
    "living":  dict(X=6.0, Y=3.5, Z=2.5, T=0.45, xp=1.2, yp=1.9, floor=(-0.3, 9000), walls=(-0.5, 12000), ceil=(-0.3, 15000)),   # thin carpet, plaster
    "studio":  dict(X=9.0, Y=5.4, Z=3.5, T=0.50, xp=2.0, yp=2.4, floor=(-0.2, 18000), walls=(-1.5, 3500), ceil=(-1.5, 4000)),    # parquet, treated
    "recital": dict(X=20.0, Y=12.0, Z=8.0, T=1.40, xp=4.0, yp=5.0, floor=(-0.3, 15000), walls=(-0.8, 8000), ceil=(-0.8, 8000)),  # a wooden stage
}

def taps(r, point):
    xp, yp = r["xp"], r["yp"]
    if point == "player": ear, face = (xp, yp - 1.0, 1.2), (0.0, 1.0)
    else: ear, face = (xp + 4.0, yp, 1.2), (-1.0, 0.0)
    src = (xp, yp, 0.72); r0 = math.dist(src, ear); out = []
    def side(img):                     # the sine of the image's azimuth, left positive
        vx, vy = img[0] - ear[0], img[1] - ear[1]; h = math.hypot(vx, vy) or 1.0
        return (face[0] * vy - face[1] * vx) / h
    def tap(cls, img, R, extra_lp=None, spread=0.0):
        ri = math.dist(img, ear); d = (ri - r0) / C; g = r0 / ri * 10 ** (R[0] / 20); lp = R[1] if extra_lp is None else min(R[1], extra_lp)
        s = side(img); out.append((cls, d, 20 * math.log10(g), lp, 6.0 * s, 0.00065 * s, spread))
    tap(0, (xp, yp, -0.65), r["floor"], 1500 if point == "player" else None, 0.001 if point == "player" else 0.0002)
    tap(1, (xp, yp, 2 * r["Z"] - 1.0), r["ceil"])
    tap(2, (2 * r["X"] - xp, yp, 0.72), r["walls"])     # the wall beyond the lid's side: the audience-side wall
    tap(3, (-xp, yp, 0.72), r["walls"])                  # the wall at the bass end, behind
    tap(3, (xp, -yp, 0.72), r["walls"])                  # the wall behind the player
    tap(4, (xp, 2 * r["Y"] - yp, 0.72), r["walls"])      # the wall beyond the piano's tail
    return out

# ---- the null: a source and a listener with a wall between them at the same distance as... the floor's image is the mirror ----
assert abs(math.dist((0, 0, -0.65), (0, 0, 1.2)) - 1.85) < 1e-9

def main():
    for name, r in ROOMS.items():
        path = os.path.join(TABLES, "room_%s.txt" % name)
        old = {l.split()[1]: l for l in open(path)} if os.path.exists(path) else {}
        lines = ["T 0 %.3f" % r["T"]]
        for pi, point in ((2, "player"), (3, "audience")):
            lines.append(old.get(str(pi), "tail %d -18" % pi).strip() if False else ("tail %d %s" % (pi, [l.split()[2] for l in old.values() if l.startswith("tail %d" % pi)][0] if any(l.startswith("tail %d" % pi) for l in old.values()) else "-18")))
            for cls, d, gdb, lp, ild, itd, sp in taps(r, point):
                lines.append("tap %d %d %.6f %.3f %.0f %.3f %.6f %.6f" % (pi, cls, d, gdb, lp, ild, itd, sp))
        open(path, "w").write("\n".join(lines) + "\n")
        print(name, "\n".join(lines))

if __name__ == "__main__":
    main()
