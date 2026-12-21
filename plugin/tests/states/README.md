# Projects saved before A3

States as the plugin saved them before A3 (16 Dec), when a saved state was a
setup code with every hand on it since it was loaded, in order, as
`pluginHands`. The shell test opens each as a host opens a project, plays
four notes for a second and lets them go, and holds the hash of every sample
to `expected.txt`; then saves it again with today's plugin, opens that in a
fresh one, and holds it to the same samples. Its null is each state with its
hands taken out, which must sound different.

- `bank-edited` - a bank sound edited on the face and by the host: sliders,
  menus, a switch, LFO 1 synced and its rate moved and unsynced (the hands
  that read each other), routings, the fade, a press, and the host's Cutoff,
  Attack, LFO 1 rate, Delay mix and Output.
- `two-hands` - split, then Editing B, the filter's, the Plane's and the
  delay's links, the upper hand's own sliders, a Plane type and its mirror,
  Editing A again and the host's Level and Plane amount.
- `paint-and-setup-fields` - Paint, the painting's Persistence from the
  host's knob, Crush's grid from the Plane amount, the photocell pressed three
  times, a drawn cycle and a morph end stored (both kept in the setup rather
  than as hands), and the host's Morph.

Written by the shell test with `SCOPE_WRITE_OLD_STATES=1` at the commit after
c10c897, whose saved format is the one before A3 (A3's first commits changed
how the hands are kept in memory, not what is saved: instrument_cpp printed
the same state codes to the byte before and after), less the `pluginVersion`
that c10c897 began writing. The generator went with the format's change;
these files stay as they are, since they are what a project saved then holds.

The hashes are of Linux on x86-64 with GCC 13, the recordings' own machine;
elsewhere a library's last bit of a sine may differ, and only the second
half - saved again, the same samples - is held.

The three hashes, and the Paint project's peak, were written again by hand on
21 Dec, the projects left as they are: the heard limiter opens settled since
the review's A1 (the owner's, approved by ear on 21 Dec), and these projects'
notes strike 21 ms in, inside the old opening's dip. Built once with only
that change taken out, the shell test read the old hashes to the bit, so
nothing else moved them. The Paint project's peak rose from 0.6111 to 0.6251,
its first strike no longer pulled down; the other two peaks are unchanged.
