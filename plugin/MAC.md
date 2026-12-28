# The plugin on a Mac: the checklist

For the owner and a Claude session, the first time the plugin is built and
played on the owner's Mac (a Mac mini, Apple M4 Pro, Xcode installed) in
Logic Pro. The plugin had only been built on Linux and on GitHub's macOS
runner before; what was done to prepare it is in `PLAN.md`, stage 6. Each step
says what it is for, so a step that fails says where to look, and *If
something fails*, at the end, says what to bring back to the session.

Written on 17 Nov and brought up to date on 22 Nov, at `testing` 722da4c:
since the first version the instrument has gained the drawn envelopes on
Play's figures, the keyboard band, Ink's figures, the drawn LFOs, the Paint
view and the player's controllers on its brush, and Scope & measure, the
Picture strip and Perform as the UI review laid them out.

## 0. Connect the Mac to the session

On the Mac, in the Claude desktop app: **Settings → Claude Code → Remote
Control**, turn it on and share a folder - the checkout of this repository
(clone it first if there is none: step 1). A cloud session can then run the
commands below on the Mac and read what they print. A folder under a hidden
directory in your home (one whose name starts with a dot), your home itself
or `~/Library` cannot be shared, so keep the checkout somewhere like
`~/Code/Real-Time-Sound-Visualizer`.

## 1. What the Mac needs

```sh
xcode-select -p                      # Xcode's tools are found (else: xcode-select --install)
sudo xcodebuild -license accept      # once, if Xcode has never been opened
brew install cmake ninja             # CMake 3.22 or later; Ninja is optional but quicker
cmake --version
git clone https://github.com/22nmcdon/real-time-sound-visualizer.git ~/Code/Real-Time-Sound-Visualizer
cd ~/Code/Real-Time-Sound-Visualizer
git fetch origin testing && git checkout testing     # testing is what to build; main moves only on the owner's word
git log --oneline -1                                 # 722da4c or later
```

JUCE is fetched by CMake at the tag the plugin pins (8.0.15) on the first
configure. To keep one checkout across build folders instead:

```sh
git clone --depth 1 --branch 8.0.15 https://github.com/juce-framework/JUCE.git ~/Code/JUCE-8.0.15
# and add -DSCOPE_JUCE_DIR=$HOME/Code/JUCE-8.0.15 to the configure lines below
```

## 2. Configure and build

Quick, for trying things (Apple Silicon only, half the compile):

```sh
cmake -S plugin -B plugin/build-mac -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64
cmake --build plugin/build-mac --target ScopeInstrument_AU ScopeInstrument_VST3 ScopeInstrument_Standalone ScopeShellTest
```

As shipped (universal, arm64 and x86_64, which is the CMake file's default):

```sh
cmake -S plugin -B plugin/build-universal -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build plugin/build-universal --target ScopeInstrument_AU ScopeInstrument_VST3
```

Without Ninja, leave out `-G Ninja` and add `-j 12` to the build line. The
bundles land in `plugin/build-mac/ScopeInstrument_artefacts/Release/`:
`AU/Scope.component`, `VST3/Scope.vst3`, `Standalone/Scope.app`. Check them:

```sh
B=plugin/build-mac/ScopeInstrument_artefacts/Release
lipo -archs $B/AU/Scope.component/Contents/MacOS/Scope        # arm64 (and x86_64 for the universal build)
vtool -show-build $B/AU/Scope.component/Contents/MacOS/Scope   # minos 13.3
```

## 3. The shell test

```sh
plugin/build-mac/ScopeShellTest_artefacts/Release/ScopeShellTest | tee shell-mac.log
grep -c '  PASS  ' shell-mac.log; grep '  FAIL  ' shell-mac.log
```

No xvfb on a Mac: its face checks open a real window on the desktop for a
few seconds (leave the Mac unlocked). It ends with "the shell plays, serves
the page, and hands it the picture" or FAILED. On Linux under `xvfb-run -a`
it is 233 checks passed and none failed at 722da4c (22 Nov); a check that
passes there and fails here is the day's real finding. (GitHub's macOS
runner also read 233 and none failed on 22 Nov, so a failure here would be
this Mac's, not macOS's.) The paint check prints a
line of its own, `(the face in WebKitGTK, painting: {...})` - the label is the
Linux one, but on the Mac it is WKWebView's answer: `"mode":"gpu"` is the
painting on the graphics card, `"mode":"plain"` with a `why` is the fallback,
and `fps` the face's frame rate while it painted. Keep that line whatever it
says.

## 4. Install

```sh
B=plugin/build-mac/ScopeInstrument_artefacts/Release
mkdir -p ~/Library/Audio/Plug-Ins/Components ~/Library/Audio/Plug-Ins/VST3
rm -rf ~/Library/Audio/Plug-Ins/Components/Scope.component ~/Library/Audio/Plug-Ins/VST3/Scope.vst3
cp -R $B/AU/Scope.component ~/Library/Audio/Plug-Ins/Components/
cp -R $B/VST3/Scope.vst3   ~/Library/Audio/Plug-Ins/VST3/
killall -9 AudioComponentRegistrar 2>/dev/null; true    # the system's AU list, read again
```

Remove the old copy before copying, as above: `cp -R` onto an existing bundle
puts the new one inside the old.

**Signing.** A copy built on this Mac needs none: the linker signs each
binary ad hoc, which is all Apple Silicon asks of code built where it runs,
and a file made locally carries no quarantine. A bundle **downloaded** (the
GitHub workflow's artifact, below) is quarantined, and macOS will refuse to
load it, often with no more than Logic saying it failed validation. Take the
quarantine off after copying it into place:

```sh
xattr -dr com.apple.quarantine ~/Library/Audio/Plug-Ins/Components/Scope.component ~/Library/Audio/Plug-Ins/VST3/Scope.vst3
```

(The right-click → Open route is for apps: it works for the standalone
`Scope.app`, not for a plugin bundle, which is never opened from the Finder.
If a load was refused, System Settings → Privacy & Security may offer *Open
Anyway* once.) Signing with a Developer ID and notarising, so nobody has to
do this, is prepared since A3 and waits on the owner's Apple developer
account: *Signing and notarising*, below.

## 5. auval

```sh
auval -a | grep Rtsv                 # listed: aumu Scop Rtsv - Real-Time Sound Visualizer: Scope
auval -v aumu Scop Rtsv              # ends "AU VALIDATION SUCCEEDED."
```

`aumu` is the type (an instrument), `Scop` the plugin's code, `Rtsv` the
manufacturer's. If it is not listed, run the `killall` again and wait a few
seconds. If it fails, the lines before the failure name the test; keep the
whole output.

## 6. Logic

Open **Logic Pro → Settings → Plug-in Manager**, find *Real-Time Sound
Visualizer*, and if Scope is there with a failure, select it and **Reset &
Rescan Selection** (Logic runs its own auval). If Logic insists on an old
result after a rebuild, reset the cache with Logic closed:

```sh
killall -9 AudioComponentRegistrar
rm -f ~/Library/Caches/AudioUnitCache/com.apple.audiounits.cache
```

and open Logic again. The cure that lasts is the rule in `PLAN.md`
("Releasing"): every build handed over raises the version, which is what
tells Logic to look again. This one is **0.3.2** (18 Dec: the Picture knob's
default from 60 to 36, as the fold's route came to follow the amount's root;
0.3.1 was A3's, 16 Dec, the release blockers' fixes; 0.3.0 was 22 Nov, 0.2.0 19 Nov,
before LFO 1 rate joined the host's knobs), which the Plug-in Manager shows
beside Scope: an older number there is an old build or an old cache. Since
A3 the shell test fails if what a host can see changes and the number does
not (`plugin/host-face.txt`), and every state the plugin saves says which
version wrote it (`pluginVersion`).

Then, on a new **Software Instrument** track, instrument slot → *AU
Instruments → Real-Time Sound Visualizer → Scope*. What to try, roughly in
this order, writing down what happens at each.

**The host's knobs.** Eighteen, in four groups, in this order (the plugin's
`kKnobs`; a gold dot before the name marks each on the face):

| Group | Knobs | On the face |
|---|---|---|
| Instrument | Picture, Scan, Strike, Softness, Persistence, Output, Width | the Picture strip along the bottom |
| | Level, Cutoff, Warp, Twist | Play's Wave header; Play's Filter; Ink's Oscillator; the rack's Plane |
| | Delay mix, Phaser mix, Reverb mix | Space & Memory's rack |
| Setups | Morph | Perform's crossfader |
| Amp envelope | Attack, Release | Play's Amp figure |
| LFO 1 | LFO 1 rate | LFO 1's card, its editor's Rate |

Persistence is the trace's in Trace and the painting's own in Paint (the knob
reads back when the view changes). Output and Width are what is heard alone
and no setup's: a preset or the morph never moves them, the project does.

1. **The face opens** and draws: the page, not the "no web view" sentence.
   The type is the fallback faces (Georgia and the system's sans), not the
   site's web fonts, by design; a tab that scrolls with them is a finding.
2. **Play** from a MIDI keyboard and from Logic's Musical Typing (Window →
   Show Musical Typing): sound, and the figure on the screen moving with it.
   With the face's window focused, do the computer's keys reach the page or
   Logic? (The page's on-screen keys are the site's only, by design: their
   row is hidden and M does nothing.) The keyboard band's keys light with each
   held note in its hand's ink.
3. **Ctrl-click and right-click a knob**: the page's own menu, never the
   web view's (Reload, Back). Over the setup code's text box, the web view's
   menu with Paste is right.
4. **Drag a knob**, and automate a gold-dotted one in Logic - Cutoff on
   Play's Filter, Attack on the Amp figure, LFO 1 rate (open LFO 1's card to
   see its Rate turn): the knob moves with the automation, the Amp figure's
   drawing stretches with Attack, and a drag writes automation in Latch.
   Logic shows them in the plugin window's controls view by group, as in the
   table.
5. **Undo and redo.** The page's own: Cmd-Z, Shift-Cmd-Z or Cmd-Y with the
   face focused, and its header's arrows. Logic's: Cmd-Z with the track or
   the arrange window focused, and Edit → Undo. Turn a knob, wait half a
   second, then try each. Write down which history Cmd-Z reaches with the
   face focused (the page's, Logic's, or both - JUCE hands the web view key
   equivalents first, but Logic's menu may take Cmd-Z before it), and whether
   Logic's undo of a host knob's move puts the face's knob back. Two
   histories that undo one move twice, or a Cmd-Z that does nothing with the
   face focused, is the finding.
6. **Presets**: Logic's settings menu at the top of the plugin window lists
   the bank as factory programs; choosing one changes the face, and the
   header's preset name and the browser's (Browse) agree.
7. **Save the project, close Logic, open it again**: the sound, the face's
   size and the Output and Width come back; and a setup with Paint shown
   opens in Paint.
8. **The face at 960x600 and in the fallback fonts.** Resize the window down
   to the minimum (it opens at 1200x680, will not go under 960x600, and is
   the compact face there, at Auto's 90 per cent). At 960x600 and again at
   1200x680, open each and look for a cut word, an overlap, a scrollbar or a
   box that moves when something is chosen:
   - **Play's keyboard band**: Dyad · Mono · Poly, *Two hands* and the split
     row (Key · Notes · Layer, *Split at*, *learn from a key* - press a key on
     the controller), the three octaves of keys and the one line under them
     on one line.
   - **Play's figure area**: the Amp, Filter and Wave subtabs; drag a point
     on the Amp envelope and on the Filter's (the drawing follows the pointer,
     the knobs under it turn with it), *Sustain here* and *No sustain* from a
     point's menu; each Filter type; Wave across a few shapes, the drawbars
     and the Drawn cycle's band.
   - **Ink's figures**: Oscillator (both channels drawn, Wave · Figure) and
     Shaping; with Unison on, *Hold to watch it drift* moves it only while
     held.
   - **The drawn LFOs**: press LFO 1's card; the shape the editor's width,
     drag a point, the Grid, a shape from the seven, Rate through the note
     values with Tempo on; the card's dot follows.
   - **Scope & measure** (the toolbar over the screen): Run, Auto · Normal ·
     Single and Autoset on top, and the four subtabs, Trigger, Time,
     Vertical and Measure, each in one box with nothing scrolling.
   - **The Picture strip's info line**: point at a strip knob; the top row
     (gold dot, name, value, More) and its lines fit over the strip, and More
     opens the rest. *Draw width* switches and Width's reading follows.
   - **Perform** (the header's menu): Pattern, Step and Octaves over their
     menus, the bar of what a held chord plays, the clock's sentence and its
     Start or Stop, the morph's crossfader with its ends named. With Logic
     playing, does the clock follow the host's tempo and transport?
   Then close and open the face: it opens at the size left.
9. **Paint, in WKWebView.** The display switch above the screen: Y–T · X–Y ·
   Spect · **Paint**. Play a chord and hold it.
   - *Does it draw, and how?* The painting on the graphics card is in the
     lane inks - charcoal, slate and terracotta for the lower hand, olive,
     sage and plum for the upper - with wet paint glossy and drying. The
     fallback, where WKWebView gives no WebGL 2 or no float (or half-float)
     render target, is the core's map plain: charcoal on the paper and
     nothing else. It still plays, since the map is the sound. Either is a
     finding; the shell test's paint line (step 3) says which and why, in
     words.
   - *At what frame rate?* Hold a chord for ten seconds and watch the
     painting build: smooth or stepping. The shell test's line gives the
     face's `fps` and the cost of a paint frame (`ms`, `worst`); Linux's
     software renderer is the floor to beat.
   - *Clear* (above the screen) empties the painting at once, and a note
     after it starts on clean paper.
   - *Persistence* on the Picture strip, in Paint, is the painting's own
     half-life (16 s to start): at the bottom it holds, turned up it fades
     faster. Switch to Y–T and back: the trace's Persistence and the
     painting's are kept apart.
   - *Scan reads the painting*: with the Picture strip's Amount and Scan up
     and a chord held in Paint, the sound changes as the paint builds, and
     after a Clear it goes back towards the plain chord and changes again.
10. **The controllers on the brush**, in Paint, from a MIDI keyboard through
    Logic (Musical Typing has velocity but no wheel or pressure):
    - a **hard strike** (from about a third of full impact up) throws drops
      round where the brush lands; a soft one does not;
    - the **mod wheel**, at the bottom, leaves the brush as it was; up, it
      loads it - heavier, wider marks that last longer;
    - **pressure** (aftertouch, if the keyboard sends it) presses the brush
      wider while held;
    - the **pitch wheel**'s bend moves the stroke with the pitch and pushes
      the wet paint aside the way it went, like a palette knife;
    - the **sustain pedal** joins a hand's notes into one stroke while down,
      and does nothing else to the brush;
    - on Expression (Play), the wheel's and pressure's menus set to
      **Nothing** leave them painting only: the sound does not change as
      they move, and the brush still does.
11. **Side chain**: the plugin window's *Side Chain* menu set to an audio
    track or input, then the face's input source: the picture draws the
    host's input. (Logic takes the plugin's MIDI out only from MIDI FX, so the
    arpeggio's notes go nowhere here; that is Logic, not a fault.)
12. **Buffer size and rate**: Logic → Settings → Audio, 32 to 1024 samples,
    44.1 / 48 / 96 kHz; and **Bounce** a region offline. The sound and the
    picture should not care, in Trace or Paint; a bounce of a Paint project
    with Scan up should sound as it played.
13. **Two instances**, each with its face open, one in Paint, and CPU in
    Logic's meter.
14. **The standalone**, `Scope.app`: macOS asks for the microphone once, with
    the plugin's sentence. Inside Logic the plugin never asks: Logic holds
    the microphone permission, with its own words, and the plugin gets
    audio only through its buses.

## 7. Before a release: the Logic checklist

Written for A3 (16 Dec), the last of the review's release blockers: what the
owner runs by hand in Logic before a build goes to anyone else. Each step
names what to see; write down what was seen wherever it differs, with the
version the Plug-in Manager shows. Step 6 above is the first look; this is
the list to pass.

**A past result: static through the Mac's built-in output (mid-November,
0.3.0).** The owner ran the plugin in Logic about a month before A3 and heard
static on a sine wave, and on most presets. It was not there on Windows, nor
on the same Mac playing through an audio interface: it came with the Mac's
built-in sound output. What is known stops there. The sample rate and I/O
buffer size Logic was set to, the Mac's model, and whether the static was in
the plugin's output (a bounce would show it) or only on its way to the
speakers were not written down. No earlier note on it exists in `plugin/` or
`web/docs/` (searched for A3), and **its cause was never found**: nothing
here should be read as a diagnosis. So every check below is run through
both outputs, and step 9 looks for the static itself.

**Two outputs, every check.** Run each step twice: once through the Mac's
built-in output (Logic → Settings → Audio → Output Device: the Mac's own
speakers or headphone socket), at the sample rate and I/O buffer size that
output comes up at on its own - read them from that same settings pane
before changing anything, and leave them - and once through an audio
interface at the same rate and buffer. Write down for each result which
output was used, with the rate and buffer, so a difference between the two
can be told from a difference between builds. Step 6 changes rate and
buffer on purpose; run it on both outputs too.

1. **The version and auval.** The Plug-in Manager shows Scope at the version
   in `plugin/CMakeLists.txt`, *successfully validated*. Then
   `auval -strict -v aumu Scop Rtsv`, which ends "AU VALIDATION SUCCEEDED".
   For a build from *Sign and notarise the plugin for macOS* (below):
   `xcrun stapler validate` and `codesign --verify --strict -vv` on each
   installed bundle, and the downloaded bundle loads in Logic with no `xattr`
   step.
2. **Load, save and reopen a project.** A new project, Scope on a software
   instrument track. Choose a bank sound from Logic's settings menu; then on
   the face turn a knob, change a menu (Play's filter type), press Two hands
   and one section's link, drag a point on Play's Amp figure, move a
   modulation depth, and set Output to about half. Play a chord and listen.
   Save, quit Logic, open the project: the same sound, the face at the same
   size, the same Output, the program's name where it was, and every one of
   those edits as it was. **Save As** under a new name and open that: the
   same again. And a project saved with 0.3.0 or earlier (keep one from
   before this build) opens here sounding as it did there.
3. **Automation of each of the eighteen parameters.** For each one in the
   table in step 6 above, in the track's automation lane: draw a ramp from
   bottom to top over four bars and play it with a chord held, the face
   open. At every step of the ramp the sound changes (a control must change
   the sound at every step of its travel) and the face's knob follows. Close
   the face and play it again: the same sound. Then write it: Latch, drag the
   knob on the face, stop; the lane holds the drag. Write down any of the
   eighteen that steps, clicks, zippers or lags behind the face. Output and
   Width are heard but are no setup's: a bank sound chosen after them leaves
   them where they are.
4. **A project from a newer plugin is refused** (A3). Make the two test
   presets with `python3 plugin/tools/newer_project_presets.py` (it writes
   them into Logic's preset folder for Scope), then in the plugin window's
   settings menu choose **A3 newer project (v99)**. Scope is silent with a
   chord held, and the face's header reads *Not played: a newer Scope's*;
   pointing at it names setup version 99 and says saving keeps it. Save the
   project, quit, open it: still refused and silent (the bytes were kept).
   Choose **A3 same project at today's version (v17)**: it plays. Choose a
   bank sound: it plays, and the header shows its name. If the two presets
   do not appear in the menu, write that down; the shell test holds the same
   steps on Linux.
5. **Two instances at once.** Two tracks with Scope, both faces open, one in
   Paint, different sounds, both playing. Each keeps its own sound, picture
   and knobs; automation on one moves nothing on the other; write down
   Logic's CPU meter for each. Save and reopen: both as they were.
6. **Sample-rate changes.** Logic → Settings → Audio → Sample Rate at 44.1,
   48 and 96 kHz, each with a chord held and the face open; then a project
   saved at 48 kHz reopened at 96. A3 reads 220 Hz in the face at every rate,
   the sound carries on after the change, the knobs stay where they were and
   the picture draws at the new rate. Then the I/O buffer from 32 to 1024
   samples: no change in the sound.
7. **A bounce matches playback.** A four-bar region with Cutoff automated,
   on a sound that uses the delay and an LFO. Bounce it offline (*File →
   Bounce → Project or Section*, Offline on), and again in real time (Offline
   off). Put the two on two audio tracks, one with its phase inverted (the
   Gain plugin's *Invert phase*), and play them together: silence, or under
   -90 dB on the meter. The same against a third bounce at a 1024-sample
   buffer. And a Paint project with Scan up bounced offline sounds as it
   played.
8. **Undo, focus and the standalone**: items 5 and 14 of step 6 above, once.
9. **The static of November** (above). Through the built-in output at its
   own rate and buffer: Scope's opening sound, then a plain sine - Play's
   shape at its sine, the picture amount at nought - held at A3, then four
   or five bank sounds. Listen on headphones in the socket and on the
   speakers. Then the same through the interface. Write down for each:
   static or not, which output, the rate and buffer, and Logic's CPU meter.
   If it is there, bounce four bars offline and listen to the bounce through
   the interface: static in the bounce is in the plugin's output; static
   only live, on the built-in output, is somewhere between the plugin and
   the speakers. Bring back which it was; that is the first thing known
   about its cause.
10. **The budget's headroom on this Mac** (20 Dec). In Terminal, from the
   repository, with Logic and everything else closed:

       python3 core/tests/tools/budget_headroom.py

   It builds the core's budget tool natively, times the heavy rack (a
   three-copy saw in two hands with every rack module on and a second
   delay) five times, and ends **PASS** or **FAIL**: whether the governor
   steps down no later than this Mac's own timings say the budget runs
   out, and at most two notes a hand early. The core's tests cannot say
   this, because the cloud machines they run on change speed by half from
   second to second (web/README.md, "The budget check inside a full core
   run"). It takes about a minute. On **FAIL**, run it once more with
   nothing else open; if it fails again, the governor lets through a chord
   this Mac cannot play in time, a dropout. Bring back the whole output
   (each run's measure, the note the governor steps down at, the line it
   ended on) and do not release the build until it is settled; the
   governor's rack costs (`rackPairCost` in `core/include/scope/generator.h`)
   are what to look at, and changing them is the owner's call, because
   it changes what the instrument gives up. A note saying the runs
   disagree means the Mac was busy: close what is running and run it
   again. Later, the same on the Raspberry Pi 5.

What to bring back: each step, passed or what was seen, with the output,
rate and buffer it was run at, and for a failure the whole of what *If
something fails* asks for.

## Signing and notarising

`.github/workflows/mac-release.yml` signs the AU and the VST3 with a
Developer ID, has Apple notarise them and staples the ticket to each, so a
download loads with no `xattr` step. It runs on a tag `plugin-vX.Y.Z`, on a
push to `main` and by hand, and is **skipped** - a notice, never a failure -
until the repository has all six secrets below. What the owner makes, once
(none of it goes in chat or in the repository; the secrets live in GitHub
only):

1. In the Apple Developer account (developer.apple.com → Certificates, IDs &
   Profiles → Certificates → +): a **Developer ID Application** certificate,
   from a signing request made in the Mac's Keychain Access (*Certificate
   Assistant → Request a Certificate From a Certificate Authority*, saved to
   disk). Download it and open it, which puts it in the login keychain.
2. In Keychain Access, *My Certificates*: that certificate with its private
   key, right-click → *Export* as a `.p12`, with a password.
3. `base64 -i Certificates.p12 | pbcopy`, which puts it on the clipboard as
   base64.
4. At account.apple.com → Sign-In and Security → *App-Specific Passwords*:
   one, named for this repository.
5. The team id: developer.apple.com → Account → Membership details, ten
   characters.
6. In GitHub, the repository's *Settings → Secrets and variables → Actions →
   New repository secret*, six:

   | Secret | What goes in it |
   |---|---|
   | `MACOS_CERTIFICATE_P12` | the base64 from step 3 |
   | `MACOS_CERTIFICATE_PASSWORD` | the `.p12`'s password from step 2 |
   | `MACOS_SIGNING_IDENTITY` | the certificate's name as Keychain Access shows it: `Developer ID Application: Your Name (TEAMID)` |
   | `APPLE_ID` | the Apple Account's email |
   | `APPLE_TEAM_ID` | the team id from step 5 |
   | `APPLE_APP_PASSWORD` | the app-specific password from step 4 |

Then *Actions → Sign and notarise the plugin for macOS → Run workflow*. Run
by hand or on `main`, it builds a candidate named for the version and the
commit; a release is a tag, `git tag plugin-v0.3.1 <commit>` pushed. It fails
before building if the tag and `project(VERSION)` disagree, if
`plugin/host-face.txt` was written at another version, or, for a candidate,
if that version was already released from another commit: the stale number
`PLAN.md`'s "Releasing" forbids. A refusal from Apple prints its log in full.
Not prepared: an installer package (`.pkg`) that puts the bundles in place,
which a release to anyone but the owner will want, and Windows signing.

## What only the Mac can answer

The preparation was written and checked on Linux; these were not, and could
not be, and each is a question for the day:

- **That it compiles and links** under Apple clang with the owner's Xcode,
  universal. If the Xcode is newer than JUCE 8.0.15 knows (Xcode 26), expect
  warnings; an error there is a JUCE question first.
- **That the deployment target holds.** It is 13.3 because the core's
  `std::to_chars` for doubles is unavailable before that in Apple's libc++
  (`core/include/scope/chars.h`). If the compiler still calls it unavailable,
  the target did not reach the compile (check the configure was fresh: the
  architectures and target are cache variables, read once).
- **The Developer ID signature, notarisation and stapling** (A3): the
  workflow was written and its version check run on Linux; it has never run,
  as it needs the owner's secrets.
- **auval** on the owner's Mac. On the GitHub runner (macOS 15) the first
  build passed everything but "parameters retain value across reset and
  initialization", which was a real bug - prepare threw away the host's
  values - fixed since (`PLAN.md`, "Found on the way"). **Settled on the
  runner on 22 Nov** (run 6, `claude/mac-build` at 722da4c, macOS 15, Apple
  Silicon): the universal build, both slices and the 13.3 target, auval with
  all eighteen knobs, and the shell test at 233 passed and none failed, its
  face checks in WKWebView included - Play's band and figures, Ink's figures,
  the right-click, the drag's gestures, Learn from a host's note and the
  Envelope card's dot. What the runner cannot say is the owner's Xcode, the
  owner's Mac and Logic.
- **The face in WKWebView**: that the page loads from the binary through
  JUCE's `juce://` scheme handler, that the native functions answer, and that
  the picture's fetches (one `/picture.bin` and one `/lfos.bin` a frame, and
  in Paint `/paint/COUNT.bin` for the strokes since the last, all served on
  the main thread) keep up - the frame rate is the number to take home,
  beside stage 0's Linux table.
- **Paint on WKWebView's graphics.** Partly settled on the runner on 22
  Nov: WKWebView gives WebGL 2 with a float render target, and the shell
  test's line read `"mode":"gpu"`, 0.145 ms a paint frame and 2 ms at worst,
  against WebKitGTK's software renderer here at 9.3 ms and 358 ms. Its `fps`
  (34 there, 32 here) is the shell test's own loop pacing the page, not the
  face's rate. Still open: the frame rate in Logic on the M4 Pro, with the
  face in a real window and a host playing, and whether a painting held for
  minutes stays smooth (step 6, Paint). Plain on the owner's Mac, where the
  runner had the graphics card, would be a finding about that Mac.
- **The controllers through Logic**: whether the mod wheel, channel
  pressure, the pitch wheel and the pedal arrive as the page and the core
  expect them, or Logic turns pressure into polyphonic aftertouch or eats
  the pedal for its own sustain handling.
- **Two undo histories**, Logic's and the page's, and which one Cmd-Z
  reaches with the face focused (step 6's fifth item).
- **The host's tempo and transport** reaching Perform's clock and the LFOs'
  Tempo, which on Linux was the shell test's fake transport only.
- **The browser storage** at the `juce://juce.backend` origin: whether
  WKWebView keeps it between openings (the Output, the tab, the Size). The
  plugin's own state goes through the host and does not depend on it.
- **Keyboard focus** between Logic and the web view, and Ctrl-click as a
  right-click, which on Linux was tested as a dispatched `contextmenu`
  only.
- **The fit** of every tab, figure area and subtab in the fallback fonts on
  a Retina screen, and the page's Auto size (a CSS zoom) under macOS's
  scaling. `fittest.py` and `patchtest.py` measured them in Chromium with
  the web fonts; nothing has measured them in WKWebView with Georgia.
- **The shell test's face checks** with WKWebView in place of WebKitGTK,
  both on the owner's Mac and on the GitHub runner.
- **Latency** told to Logic (0 or 31 samples by the bank's presets since 2 Dec, 62 at most) being compensated,
  and the program list, side chain, offline bounce and a project's state
  coming back, as in the list above.

## The GitHub workflow

`.github/workflows/mac.yml`, run by hand: Actions → *Build the plugin for
macOS* → *Run workflow* once it is on `main` (GitHub offers the button only
for a workflow the default branch carries), or a push to `claude/mac-build`
runs it from that branch. On a macOS 15 runner (Apple Silicon; the macos-14
jobs were never given a runner) it reads the JUCE tag from the CMake file,
restores JUCE from the cache or clones it, configures and builds Release AU,
VST3 and the shell test universal, checks both slices and the deployment
target off the binaries, signs ad hoc, installs the AU and runs `auval -v
aumu Scop Rtsv` (the job fails if auval does), packs each bundle with `ditto`
into a zip (the artifact's own zipping would drop the execute bits) and
uploads them with auval's log, then runs the shell test, whose face checks
use the runner's desktop session. The artifact is unsigned: unzip it, copy
the bundles into place as in step 4, and run the `xattr` line there.

## If something fails

Bring the whole of it back to the session rather than a summary: the line
before a failure is usually the one that names it.

- **The build**: the first `error:` and the twenty lines above it, and
  `cmake --version`, `xcodebuild -version`.
- **The shell test**: `shell-mac.log` (step 3), whole, and the two `grep`
  lines under it. A face check that fails with "no web view" means WKWebView
  was not reached at all; one that fails after the face opened is a
  difference between WKWebView and WebKitGTK, which is what the test is for.
- **auval**: the whole output of `auval -v aumu Scop Rtsv > auval.log 2>&1`.
  The failing test is named a few lines above "AU VALIDATION FAILED".
- **Logic's Plug-in Manager**: select Scope, and copy the message in the
  lower pane word for word (or a screenshot of it); say whether it was the
  first scan or a *Reset & Rescan*.
- **The face**: a screenshot (Shift-Cmd-4, then Space, then click the plugin
  window), and the window's size.
- **The Web Inspector**, for a blank face, a control that does nothing or a
  Paint mode to read. The Release build's web view is not inspectable, on
  purpose; the Debug build's is (`PluginEditor.cpp`, `MacInspect.mm`). Once:
  Safari → Settings → Advanced → *Show features for web developers*. Then
  build Debug (`cmake -S plugin -B plugin/build-debug -G Ninja
  -DCMAKE_BUILD_TYPE=Debug -DCMAKE_OSX_ARCHITECTURES=arm64`, then step 2's
  build line with `build-debug`), install that bundle in place of the
  Release one (step 4, with `build-debug` in `B`), open the face in Logic,
  and in Safari choose **Develop → this Mac's name → the plugin's page**
  (`juce://juce.backend`, titled as the page is; Logic may be the app it is
  listed under). If it is not listed, the fallback is the web view's own
  menu, which the page shows only over the setup code's text box: in the
  Debug build it offers *Inspect Element*.
  In the console, copy any red line, and these:

  ```js
  JSON.stringify({ mode: paintView.mode, why: paintView.why, fps: Math.round(state.fps),
    frames: paintView.timing.frames, msPerFrame: paintView.timing.ms / paintView.timing.frames })
  ```

  Put the Release build back afterwards: the Debug one is several times
  slower and its CPU figures mean nothing.
- **The standalone from Terminal**, when the face shows nothing and no
  inspector can be had: `SCOPE_REPORT=1 plugin/build-mac/ScopeInstrument_artefacts/Release/Standalone/Scope.app/Contents/MacOS/Scope`
  prints the page's reports to the terminal, which at least says whether the
  page ran.
- **Logic's own crash report**, if Logic quits: the dialog's *Report…*
  text, or `~/Library/Logs/DiagnosticReports/Logic Pro*` newest first.
