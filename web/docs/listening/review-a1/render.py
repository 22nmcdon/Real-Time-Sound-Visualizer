"""Before and after the core's review batch A1 (10 Dec), rendered through the
core for the owner's ear: each scenario played by the core as it was at
478692a (before) and as it is on this branch (after), through render_cpp,
nothing recorded from a real instrument.

The keyboard's recorded runs that moved (core/tests/golden/keyboard.json.gz)
are call logs, not sound, so each kind of move is played here as a sound:

  arp-tempo     an arpeggio over C minor at 120, the tempo dropped to 66 at
                4 s (the review's case), then raised to 160 at 9 s
  arp-rate      the same arpeggio at 120, its step changed from a semiquaver
                to a crotchet at 4 s and back to a quaver at 8 s
  mono-low      Mono, A0 then C1 then A0 again: below the old 30 Hz clamp
  mono-high     Mono, C7 then C8 then B7: above the old 4000 Hz clamp
  poly-steal    Poly, nine notes held in turn, then the newest let go at 5 s:
                before, the stolen first note comes back in its attack
  panic-tails   a note through a long delay at high feedback and a large reverb,
                let go at 0.4 s, then All Sound Off (CC 120) at 1.5 s: before, the
                tails ring on; after, they fade out over 3 ms (16 Dec, the owner's)
  first-note    a fifth struck at the first sample after the instrument starts,
                and again at 1.2 s: before, the heard limiter's opening pulls
                the first one's first 50 ms down (15 Dec, the owner's)

    python3 web/docs/listening/review-a1/render.py   # writes wav/ and results.json here

The WAVs are 44.1 kHz 16-bit stereo. A pair the two builds render the same
to the bit says so in results.json.
"""
import base64, json, os, shutil, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CORE = os.path.join(ROOT, "core")
WORK = os.path.join(CORE, "build", "listening-a1")
RATE = 44100
BEFORE = "478692a"


def code(setup):
    return base64.b64encode(json.dumps(dict({"v": 17}, **setup)).encode()).decode().rstrip("=")


def build(include, name):
    exe = os.path.join(WORK, name)
    subprocess.run(["g++", "-std=c++17", "-O2", "-I", include, os.path.join(CORE, "tests", "tools", "render_cpp.cpp"),
                    "-o", exe], check=True)
    return exe


def old_include():
    root = os.path.join(WORK, "before")
    if os.path.isdir(root): shutil.rmtree(root)
    os.makedirs(root)
    tar = subprocess.run(["git", "-C", ROOT, "archive", BEFORE, "core/include"], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", root], input=tar, check=True)
    return os.path.join(root, "core", "include")


def play(exe, lines, tag):
    wav = os.path.join(WORK, tag + ".f32")
    script = os.path.join(WORK, tag + ".txt")
    lines = [lines[0], ["record", "heard", wav]] + lines[1:] + [["record", "heard"]]
    with open(script, "w") as f: f.write("\n".join(json.dumps(l) for l in lines) + "\n")
    subprocess.run([exe, script], check=True, capture_output=True)
    return np.fromfile(wav, dtype=np.float32).reshape(-1, 2)


def write(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def arp(rate="1/16"):
    return code({"midiMode": "poly", "shape": "triangle", "pictureAmount": 0, "arpMode": "up", "arpRate": rate,
                 "arpOctaves": 2, "atk": 2, "dec": 120, "sus": 40, "rel": 80, "bpm": 120})


C_MINOR = [["midi", 0x90, 60, 100], ["midi", 0x90, 63, 100], ["midi", 0x90, 67, 100]]
SCENES = {
    "arp-tempo": [["make", RATE, arp()]] + C_MINOR + [["to", 4], ["slider", "tempo", "66"], ["to", 9],
                                                       ["slider", "tempo", "160"], ["to", 13]],
    "arp-rate": [["make", RATE, arp()]] + C_MINOR + [["to", 4], ["control", "arpRate", "1/4"], ["to", 8],
                                                      ["control", "arpRate", "1/8"], ["to", 12]],
    "mono-low": [["make", RATE, code({"midiMode": "mono", "shape": "ramp", "pictureAmount": 0, "sus": 100})],
                 ["midi", 0x90, 21, 100], ["to", 2], ["midi", 0x80, 21, 0], ["midi", 0x90, 24, 100], ["to", 4],
                 ["midi", 0x80, 24, 0], ["midi", 0x90, 21, 100], ["to", 6], ["midi", 0x80, 21, 0], ["to", 6.5]],
    "mono-high": [["make", RATE, code({"midiMode": "mono", "shape": "sine", "pictureAmount": 0, "sus": 100, "amp": 30})],
                  ["midi", 0x90, 96, 100], ["to", 1.5], ["midi", 0x80, 96, 0], ["midi", 0x90, 108, 100], ["to", 3],
                  ["midi", 0x80, 108, 0], ["midi", 0x90, 107, 100], ["to", 4.5], ["midi", 0x80, 107, 0], ["to", 5]],
    "first-note": [["make", RATE, code({"midiMode": "poly", "shape": "harmonic", "pictureAmount": 0, "atk": 2, "sus": 100,
                                        "rel": 200})],
                   ["midi", 0x90, 57, 110], ["midi", 0x90, 64, 110], ["to", 0.6], ["midi", 0x80, 57, 0], ["midi", 0x80, 64, 0],
                   ["to", 1.2], ["midi", 0x90, 57, 110], ["midi", 0x90, 64, 110], ["to", 1.8], ["midi", 0x80, 57, 0],
                   ["midi", 0x80, 64, 0], ["to", 2.4]],
    "panic-tails": [["make", RATE, code({"midiMode": "poly", "shape": "ramp", "pictureAmount": 0, "atk": 2, "sus": 100,
                                         "rel": 20, "dl1.mix": 60, "dl1.ms": 330, "dl1.feedback": 85, "rv1.mix": 50,
                                         "rv1.size": 90})],
                    ["midi", 0x90, 57, 110], ["to", 0.4], ["midi", 0x80, 57, 0], ["to", 1.5], ["midi", 0xB0, 120, 0],
                    ["to", 3.5]],
    "poly-steal": [["make", RATE, code({"midiMode": "poly", "shape": "triangle", "pictureAmount": 0, "atk": 400,
                                        "dec": 500, "sus": 60, "rel": 400, "amp": 30})]]
                  + [x for k, n in enumerate([48, 52, 55, 59, 62, 65, 69, 72, 76])
                     for x in (["to", 0.3 * k + 0.01], ["midi", 0x90, n, 90])]
                  + [["to", 5], ["midi", 0x80, 76, 0], ["to", 8]],
}


def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(os.path.join(HERE, "wav"), exist_ok=True)
    before, after = build(old_include(), "render_before"), build(os.path.join(CORE, "include"), "render_after")
    results = {}
    for name, lines in SCENES.items():
        a, b = play(before, lines, name + "-before"), play(after, lines, name + "-after")
        write(os.path.join(HERE, "wav", name + "-before.wav"), a)
        write(os.path.join(HERE, "wav", name + "-after.wav"), b)
        n = min(len(a), len(b))
        apart = float(np.abs(a[:n] - b[:n]).max())
        first = int(np.argmax(np.abs(a[:n] - b[:n]).max(axis=1) > 1e-6)) / RATE if apart > 1e-6 else None
        results[name] = {"apart": apart, "first": first, "seconds": n / RATE}
        print("%-11s largest difference %.4f%s" % (name, apart, "" if first is None else ", from %.3f s" % first))
    with open(os.path.join(HERE, "results.json"), "w") as f: json.dump(results, f, indent=1)


if __name__ == "__main__":
    main()
