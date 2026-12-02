"""The page: python3 web/docs/listening/turning-fifths-start/page.py, after clips.py."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pagebits import STYLE, esc

R = json.load(open(os.path.join(HERE, "clips.json")))

def level_svg(levels, w=230, h=70, lo=-30, hi=-5):
    n = len(levels) - 1
    pts = " ".join("%.1f,%.1f" % (w * k / n, h * (hi - max(lo, min(hi, v))) / (hi - lo)) for k, v in enumerate(levels))
    grid = "".join('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="var(--grid)"/>' % (h * (hi - d) / (hi - lo), w, h * (hi - d) / (hi - lo)) for d in (-10, -20))
    return ('<svg viewBox="0 0 %d %d" role="img" aria-label="level every 20 ms">%s'
            '<polyline points="%s" fill="none" stroke="var(--ink)" stroke-width="1.2"/></svg>' % (w, h, grid, pts))

B = json.load(open(os.path.join(HERE, "blind.json")))
blind = []
for st in B["sets"]:
    cells = "".join('<div class="clip"><div><b>%s</b></div><audio controls preload="none" src="%s"></audio></div>' % (c["letter"], esc(c["audio"])) for c in st["clips"])
    reveal = "; ".join("%s is %s" % (c["letter"], esc(c["label"])) for c in st["clips"])
    blind.append('<h3>%s</h3><p class="soft">One gain for the set (%+.1f dB). The first note now opens at %.1f dB in its first 54 ms, from a read screen.</p>'
                 '<div class="clips">%s</div><details><summary>Which is which</summary><p>%s.</p></details>' % (esc(st["title"]), st["gain_db"], st["first54"], cells, reveal))

rows = []
for r in R["rows"]:
    cells = "".join('<div class="clip"><div><b>%s</b></div><div class="soft">%s</div>%s'
                    '<div class="soft">first 60 ms %+.1f dB, 0.1 to 0.7 s %+.1f dB, after 1.5 s %+.1f dB</div>'
                    '<audio controls preload="none" src="%s"></audio></div>'
                    % (esc(c["label"]), esc(c["what"]), level_svg(c["level"]), c["first60"], c["body"], c["settled"], esc(c["audio"]))
                    for c in r["clips"])
    rows.append('<h3>%s</h3><p class="soft">One gain for the row (%+.1f dB), set by its first clip.</p><div class="clips">%s</div>'
                % (esc(r["title"]), r["gain_db"], cells))

page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Turning fifths start</title><style>%s
  .clip svg { width: 100%%; height: auto; display: block; margin: 4px 0; background: var(--cream); border-radius: 4px; }
</style></head><body><main>
<h1>What jars at the start of Turning fifths</h1>
<p class="soft">2 December. From the loop study's blind round: in set 1 (an A minor chord held) only A sounded right, "the start of the
other three really threw it off", and set 4 (Am, F, C, G) had the same. Measured on the shipped core, before the limiter as the study recorded it.</p>

<div class="box judgement-box"><span class="tag judgement">What it is</span>
<p>The study made a fresh instrument for every clip and struck the chord 0.2 seconds later. Scan, which plays 60 per cent of
Turning fifths, had not read the screen yet, so for the first 54 ms each note was the plain sine at full level. Then Scan's first table
landed, read off the first frame of a half-drawn figure. The sound fell by about 9 dB inside 0.2 s and wobbled, about 2 dB from one 20 ms
moment to the next, while Scan's read circle crept from that first fragment to the real figure. That takes about a second, because the
circle follows the figure over a second. Then it rose again as the picture's Glow came up. So each clip started with a loud blip, then a gulp, then a swell.</p>
<p>A was no exception: its first four seconds are the same to the bit as C's (the Swing only acts once Memory has gathered, after about two seconds).
All four clips in set 1 got the same gain (within 0.1 dB), the peak cap never acted, and the MP3's error sits about 20 dB under the sound everywhere, with no extra at the onset.
So the page's matching and encoding did not make the start. The renders did, because they start in a state the instrument is rarely played in.</p>
<p>A player meets that same state in the instrument too, for any chord struck within about 0.3 s of loading a scanned preset
over one whose Scan is off. The page opens on the base sine, whose Scan is off, and a load holds Scan still for a quarter of a second (the last row).</p>
</div>
<h2>A fresh blind pair</h2>
<p>Sets 1 and 4 rendered again as every listening rig now renders: the instrument runs %.0f s before the first note, so Scan has
read the screen (the loop study's, the Orbit study's and the Plane prototypes' rigs carry the lead-in, with a check that Scan has a table at the
first note and its null). New letters, and one gain for each set, so no clip is matched alone. Listen before opening the answers.</p>
%s
<h2>Isolating it</h2>
%s
<p class="soft">Each trace is the clip's level every 20 ms, from -5 dB at the top to -30 dB at the bottom, before the row's gain.
Made by clips.py with the core as it is. The "snapping" clips come from patch.py's copy, which with no PATCH_ variable set is the core to the bit (%s).</p>
</main></body></html>""" % (STYLE, B["lead_s"], "\n".join(blind), "\n".join(rows), "checked" if R["idle_is_core"] else "NOT the core")
open(os.path.join(HERE, "index.html"), "w").write(page)
print(len(page))
