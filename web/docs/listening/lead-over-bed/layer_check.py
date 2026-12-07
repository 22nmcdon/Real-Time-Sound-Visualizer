"""Today's way, checked: the owner's bed in the lower hand and Felt piano in the upper, layered, in one setup.

    python3 web/docs/listening/lead-over-bed/layer_check.py

Proves the setup study.py renders as "today, in one instrument" is what it says:
the upper hand alone (the lower muted) against Felt piano alone in one hand with
the same unread Scan, and the lower hand alone against the bed alone.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

FELT = C.PRESET["Felt piano"]
# Felt piano's fields as the upper hand's twins (the names the bank's own split presets use).
TWIN = {"shape": "bShape", "amp": "bAmp", "vcfType": "bVcf", "vcfCut": "bVcfCut", "vcfTrack": "bVcfTrack",
        "vcfEnvAmt": "bVcfEnv", "vcfAtk": "bVcfAtk", "vcfDec": "bVcfDec", "vcfSus": "bVcfSus", "vcfRel": "bVcfRel",
        "vcfVel": "bVcfVel", "atk": "bAtk", "dec": "bDec", "sus": "bSus", "rel": "bRel"}
RACK_B = {k + ".b": v for k, v in FELT.items() if k[:3] in ("ch1", "eq1")}

def layered(reads="A"):
    s = dict(C.BASE, **C.BED)
    s.update({"layers": "layer", "layerPair": "each", "bPlane": True, "scanReadsA": reads, "bScan": 0, "bScanStrike": 0, "bPictureAmount": 0})
    s.update({TWIN[k]: v for k, v in FELT.items() if k in TWIN})
    s.update(RACK_B)
    # The bed's ambience off in the upper hand: each module its own there, at rest.
    s.update({"dl1.mix.b": 0, "ph1.mix.b": 0, "rv1.mix.b": 0, "sp1.width.b": 100, "sp1.turn.b": 0, "sp1.swing.b": 0, "sp1.offset.b": 0})
    return s

def mute(bits): return [["control", "handMute", str(bits)]]

def edits_today():
    """Every field the upper hand needs that differs from the lower's, which is a turn of a control on today's face."""
    s = layered(); bed = dict(C.BASE, **C.BED)
    return {k: v for k, v in s.items() if k not in bed or bed[k] != v}

if __name__ == "__main__":
    ns = C.phrase()
    upper = C.render(layered(), ns, mute(1))
    felt_alone = C.render(dict(C.BASE, **dict(FELT, oscScan=0, soundWidth=100)), ns)
    d = np.max(np.abs(upper - felt_alone)); print("upper hand alone vs Felt piano alone, unread: max diff %.3g, peak %.3g" % (d, np.max(np.abs(felt_alone))))
    lower = C.render(layered(), ns, mute(2))
    bed = C.render(dict(C.BASE, **C.BED), ns)
    print("lower hand alone vs the bed alone: max diff %.3g, peak %.3g" % (np.max(np.abs(lower - bed)), np.max(np.abs(bed))))
    e = edits_today(); print(len(e), "fields differ:", sorted(e))
