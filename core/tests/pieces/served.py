"""What the plugin's face reads while the audio plays, under ThreadSanitizer
(10 Dec, the review's A1).

The plugin's message thread copies the picture ring, the grid, the paint ring
and map and the fade's text out of the instrument while its audio thread
writes them, and asks whether it paints or splits its input. Until 10 Dec
the picture ring was plain floats and the two switches plain bools - data
races, undefined behaviour however well x86 behaved - and the seqlocks
around the grid, the map and the fade had no fences, which ARM64 (the
owner's M4, in Logic) needs to keep a copy from mixing two frames. The ring
and the switches are atomic now, and the seqlocks fenced (instrument.h's
gridServed says how).

served_tsan_cpp, built with -fsanitize=thread, plays a chord in Paint and
then in the trace while another thread copies all of it in a loop; any race
is reported and the run exits non-zero. The null is the old build
(PIECES_INCLUDE at a copy of core/include from before the fix), whose picture
ring it reports. ThreadSanitizer cannot see a fence (it says so as it
builds), so the fences themselves are held by the memory model's reasoning
at gridServed, not by this; what this holds is that nothing the face reads is
a plain value.
"""
import os, subprocess

from pieces.kit import BUILD, HERE, INCLUDE


def run(kit):
    check, null = kit.check, kit.null
    os.makedirs(BUILD, exist_ok=True)
    exe = os.path.join(BUILD, "served_tsan")
    built = subprocess.run(["g++", "-std=c++17", "-O1", "-g", "-fsanitize=thread", "-Wno-tsan", "-I", INCLUDE,
                            os.path.join(HERE, "tools", "served_tsan_cpp.cpp"), "-o", exe], capture_output=True, text=True)
    if built.returncode != 0:
        check("served_tsan_cpp builds with ThreadSanitizer", False, built.stderr[-400:])
        return
    ran = subprocess.run([exe, "1"], capture_output=True, text=True)
    races = ran.stderr.count("WARNING: ThreadSanitizer")
    w = ran.stdout.split()
    check("the face's copies of the picture, the grid, the paint and the fade, and its two switches, read while the "
          "audio plays a chord in Paint and in the trace: no data race",
          ran.returncode == 0 and races == 0 and w[:1] == ["1"] and int(w[1]) > 100,
          "exit %d, %d reports, %s" % (ran.returncode, races, ran.stdout.strip()))
    null("the old build's picture ring is a race ThreadSanitizer reports (exit 66)", 66 != 0)
