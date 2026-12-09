"""Round 24's (3b): the candidates for the onset's kind, each a part brought to the published range that (2) found ours outside, and each
read again by measure24.py's reading to show it landed there.

    python3 web/docs/listening/lead-over-bed/piano24/cands24.py     # cands24.json, cands24_reads.json
"""
import json, os, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import measure24 as M
# The knock 11.1 dB lower: ours stands 13.9 dB under the string's loudest 5 ms at worst (C5, player) where the touch-dependent noises stand
# about 25 under the string precursor (Askenfelt 1993), which is itself under the tone - so this is the least cut the number asks for.
CANDS = [{"id": "kl", "tokens": "+kk=-2.69", "label": "The keybed knock 11 dB lower (25 dB under the string's onset)"},
         {"id": "kt", "tokens": "+kkt24", "label": "The keybed knock when the key reaches the keybed (Askenfelt and Jansson's timing)"},
         {"id": "tl", "tokens": "+thumplp24=330", "label": "The thump kept under 330 Hz (the structure's published resonances)"},
         {"id": "all", "tokens": "+kk=-2.69+kkt24+thumplp24=330", "label": "All three together", "blind": True}]
def _j(a): m, k, v = a; return a, M.read(m, k, v)
def main():
    jobs = [("r24" + c["tokens"] + mic, k, v) for c in CANDS for mic in ("", M.AUD) for k in M.KEYS for v in M.VELS.values()]
    out = {}
    with ProcessPoolExecutor(4) as E:
        for (m, k, v), r in E.map(_j, jobs): out["%s|%d|%d" % (m, k, v)] = r
    json.dump(out, open(os.path.join(HERE, "cands24_reads.json"), "w"), indent=1, default=float)
    json.dump(CANDS + [{"id": "a6", "tokens": "+onset24=-6", "label": "Every onset -6 dB ((a), in the blind only)", "blind": True, "blind_only": True}], open(os.path.join(HERE, "cands24.json"), "w"), indent=1)
    print("cands24.json")
if __name__ == "__main__": main()
