"""Scan's freeze on a load (2 Dec, web/docs/listening/turning-fifths-start/): a setup
landing holds Scan still for a quarter of a second (scan.h, ScanReader::freeze),
but only for a layer that has a table to go on playing.

The fault this guards: loading a scanned sound over one whose Scan was off - the
page opens on the base sine - left the layer with no table for the quarter
second, so a chord struck then played the plain shape at full level and then
dropped 5 to 9 dB as the first table landed. What is checked, by when the
layer's first new table arrives after the load, read every 1/240 s:

- over a sound with Scan off, it arrives within 60 ms (a frame or three of the
  lit screen), where the freeze for everyone made it 254 ms;
- over a scanned sound, the table the layer had plays on untouched for the
  whole quarter second, as it always did - the freeze kept where it has
  something to keep.

- and the load that makes the instrument keeps the whole freeze, as it always
  did (every recorded render starts there): a scanned sound made and played at
  once reads its first table no sooner than 250 ms in.

Each of the first two is the other's null: the same reading on the other case
must fail each threshold, so neither passes whatever the core does. The third's
is the later load over Scan off, which reads at once.
"""
import base64, json

RATE = 48000
LOAD = 3.0
TF = {"shape": "sine", "freq": 220, "timebase": 3, "midiMode": "poly", "amp": 40, "atk": 30, "dec": 600, "sus": 80,
      "rel": 800, "display": "xy", "persistence": "0.12", "oscScan": 60, "scanStrike": 60, "pictureAmount": 48}
BASE = {"shape": "sine", "midiMode": "poly", "pictureAmount": 0, "display": "xy", "persistence": "0.3", "timebase": 3}


def code(setup):
    return base64.b64encode(json.dumps(dict({"v": 16}, **setup)).encode()).decode().rstrip("=")


def run(kit):
    check, null = kit.check, kit.null

    def first_new(before, after):
        """When, after the load, layer A's table is first other than it was at the load, in ms; None for never."""
        # A chord held through the load, so the figure moves and each fresh read is a table of its own.
        rows = kit.render([["make", RATE, code(before)], ["to", 1.0]] + [["midi", 0x90, k, 85] for k in (57, 64, 69, 72)] +
                          [["to", LOAD - 1 / 240], ["every", 1 / 240, "table"],
                           ["to", LOAD], ["setup", code(after)], ["to", LOAD + 0.5]])
        at_load = [r for r in rows if r["t"] <= LOAD + 1e-9][-1]["tableA"]
        for r in rows:
            if r["t"] > LOAD + 1e-9 and r["tableA"] is not None and r["tableA"] != at_load:
                return (r["t"] - LOAD) * 1000, at_load
        return None, at_load

    fresh, none_before = first_new(BASE, TF)
    kept, some_before = first_new(TF, dict(TF, oscScan=55))
    check("loaded over Scan off, the layer had no table at the load", none_before is None)
    check("and its first table comes within 60 ms of the load, not after the quarter second's freeze",
          fresh is not None and fresh <= 60, "%s ms" % fresh)
    null("the same threshold fails over a scanned sound, which is held", not (kept is not None and kept <= 60), "%s ms" % kept)
    check("loaded over a scanned sound, the layer had a table at the load", some_before is not None)
    check("and it plays on untouched for the whole quarter second", kept is not None and kept >= 250, "%s ms" % kept)
    null("the same threshold fails over Scan off, which reads at once", not (fresh is not None and fresh >= 250), "%s ms" % fresh)

    # The load that makes the instrument: a chord struck 10 ms after, Scan's first table no sooner than the freeze ends.
    rows = kit.render([["make", RATE, code(TF)], ["to", 0.01]] + [["midi", 0x90, k, 85] for k in (57, 64, 69, 72)] +
                      [["every", 1 / 240, "table"], ["to", 0.5]])
    made = next((r["t"] * 1000 for r in rows if r["tableA"] is not None), None)
    check("made with a scanned sound and played at once, the instrument reads its first table no sooner than 250 ms in, as it always did",
          made is not None and made >= 250, "%s ms" % made)
    null("the same threshold fails on a later load over Scan off", not (fresh is not None and fresh >= 250), "%s ms" % fresh)
