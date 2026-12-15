"""Each instrument's own store of the rack's banks (10 Dec, the review's A1).

A further module's lines come from banks warmed off the audio thread (R4).
Until 10 Dec the store was the process's, one a type for every instrument,
and warming stopped once it held as many banks as asked: two plugin instances
in one host, each with two further Delays, warmed four banks between them,
the first to set its order took all four, and the second's further Delays
waited for a bank and played nothing - silently. Now each instrument warms
its own (Instrument::warmRack, plane.h's Stores) and its racks take from it.

rackstore_cpp prepares two instruments as the plugin does (warmed on the
calling thread, never by the instrument itself) and plays each a note: each
one's Delays waiting for a bank, and its echoes' loudness once the note has
gone. The null is the plugin's old way, the process's store (`shared`), on
the same build: the second instrument's two wait and nothing echoes.
"""


def run(kit):
    check, null = kit.check, kit.null
    own = [float(v) for v in kit.run_args("rackstore_cpp", "own").split()]
    shared = [float(v) for v in kit.run_args("rackstore_cpp", "shared").split()]
    check("two instruments, each with two further Delays, each warmed into its own store: neither waits for a bank, "
          "and both echo alike",
          own[0] == 0 and own[2] == 0 and own[1] > 0.1 and own[3] == own[1], "waiting %d and %d, echoes %.3f and %.3f"
          % (own[0], own[2], own[1], own[3]))
    null("warmed into the process's store, as the plugin did: the second's two wait, and it does not echo",
         shared[2] == 2 and shared[3] == 0, "waiting %d, echoes %.3f" % (shared[2], shared[3]))
