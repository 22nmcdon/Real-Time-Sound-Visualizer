"""Write core/include/scope/presets.h out from the page's preset library.

The header holds the library as the page evaluates it - JSON.stringify of
PRESETS, read off the page by page_tables.py - in pieces of 6000 characters,
since the whole is past what MSVC takes in one string literal. core_tests.py holds
the two together character for character, so a preset changed on the page and
not written out here is a failure there rather than a drift.

Until P8g this was done by hand at each change to the library; the bank is
now meant to be tuned in rounds, by ear, so it is a script.

    CHROME=/opt/pw-browsers/chromium python3 core/tests/tools/write_presets.py
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = os.path.join(HERE, "..", "..", "include", "scope", "presets.h")
PIECE = 6000


def through_the_pass(text, one=False):
    """The page's JSON with each setup brought up to version 17 by the core's own
    pass (the free rack's R1): the page writes its presets in today's names until
    its own batch, and the core reads them as instances. rack_pass_cpp is built
    here, from the core as it stands."""
    build = os.path.join(HERE, "..", "..", "build")
    os.makedirs(build, exist_ok=True)
    exe = os.path.join(build, "rack_pass_cpp")
    subprocess.run(["g++", "-std=c++17", "-O1", "-I", os.path.join(HERE, "..", "..", "include"),
                    os.path.join(HERE, "rack_pass_cpp.cpp"), "-o", exe], check=True)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        f.write(text)
        path = f.name
    try:
        return subprocess.run([exe] + (["--setup"] if one else []) + [path], check=True, capture_output=True,
                              text=True, encoding="utf-8").stdout.strip()
    finally:
        os.unlink(path)


def main():
    text = subprocess.run([sys.executable, os.path.join(HERE, "page_tables.py"), "--library"],
                          check=True, capture_output=True, text=True).stdout.strip()
    if not text.startswith("[[") or ")preset\"" in text:
        sys.exit("the page's library did not come back as JSON: %r" % text[:80])
    text = through_the_pass(text)
    with open(HEADER, encoding="utf-8") as f:
        header = f.read()
    start = header.index("    static const char* const pieces[] = {\n") + len("    static const char* const pieces[] = {\n")
    end = header.index("    };\n", start)
    pieces = "".join('      R"preset(%s)preset",\n' % text[i:i + PIECE] for i in range(0, len(text), PIECE))
    header = header[:start] + pieces + header[end:]
    # The base (P8h), beside the bank: one short literal.
    base = subprocess.run([sys.executable, os.path.join(HERE, "page_tables.py"), "--base"],
                          check=True, capture_output=True, text=True).stdout.strip()
    if not base.startswith("{") or ")base\"" in base:
        sys.exit("the page's base did not come back as JSON: %r" % base[:80])
    base = through_the_pass(base, one=True)
    header = re.sub(r'R"base\(.*?\)base"', lambda m: 'R"base(%s)base"' % base, header, flags=re.S)
    with open(HEADER, "w", encoding="utf-8") as f:
        f.write(header)
    print("wrote %d characters in %d pieces to %s, and the base" % (len(text), -(-len(text) // PIECE), os.path.normpath(HEADER)))


if __name__ == "__main__":
    main()
