#!/usr/bin/env python3
"""Two AU presets for the Logic checklist's newer-project step (plugin/MAC.md,
"Before a release", A3): one holding a state from a plugin newer than any
there is - setup version 99, a field nobody has heard of and the shape
"hyperwave" - and its null, the same state at today's version, 17.

An .aupreset is a property list; JUCE's AU hands its `jucePluginState` bytes
to the plugin's setStateInformation unchanged (juce_audio_plugin_client_AU_1.mm,
RestoreState), so loading the first in Logic is a project from a newer plugin
opened, without needing one. The type, subtype and manufacturer are the
plugin's (`aumu Scop Rtsv`), which the AU's own RestoreState requires.

    python3 plugin/tools/newer_project_presets.py [folder]

writes both into the folder (by default the one Logic reads Scope's presets
from: ~/Library/Audio/Presets/Real-Time Sound Visualizer/Scope).
"""
import base64
import json
import os
import plistlib
import sys

FOURCC = lambda s: int.from_bytes(s.encode("ascii"), "big")


def state(version):
    # A setup code as the plugin writes one: base64 of the JSON, padding taken off.
    setup = {"v": version, "shape": "hyperwave", "futureField": 7, "pictureAmount": 0}
    return base64.b64encode(json.dumps(setup, separators=(",", ":")).encode()).decode().rstrip("=").encode()


def preset(name, version):
    return {
        "version": 0, "type": FOURCC("aumu"), "subtype": FOURCC("Scop"), "manufacturer": FOURCC("Rtsv"),
        "name": name, "jucePluginState": state(version),
    }


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
        "~/Library/Audio/Presets/Real-Time Sound Visualizer/Scope")
    os.makedirs(folder, exist_ok=True)
    for name, version in (("A3 newer project (v99)", 99), ("A3 same project at today's version (v17)", 17)):
        path = os.path.join(folder, name + ".aupreset")
        with open(path, "wb") as f:
            plistlib.dump(preset(name, version), f)
        print("wrote", path)


if __name__ == "__main__":
    main()
