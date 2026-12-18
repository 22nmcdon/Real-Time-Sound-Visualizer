"""budget.py's two timing measures, repeated, for their spread (18 Dec).

The check's own timings are taken once a run, so one run says one number. This
takes the two that failed inside full core runs - the model against the machine
(each case's units against its time, read against its round's median) and the
heavy rack's measured cost (the rack's rounds, read off the bests) - exactly as
budget.py takes them, REPS times in a row, and writes every round's raw times
to a JSON file, so estimators can be weighed on the same readings.

    python3 core/tests/tools/budget_standin.py OUT.json [REPS] [--rack-only]

The scripts are budget.py's, copied (they are made inside its run()); if the
check's cases change, change them here too.
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pieces.kit import Kit
from pieces import budget as B

kit = Kit(lambda *a: None)
go = lambda lines: B.Read(kit.run("budget_cpp", "\n".join(lines)))


def model_scripts():
    scripts, units = {}, {}
    for name, cfg in B.CASES.items():
        per = 1
        for k in range(1, 9):
            b = go(["gen 44100"] + B.setall(cfg) + ["voices 0 " + B.chord(48, n=k), "voices 1 " + B.chord(48, n=k), "run 128", "budget"]).budgets[0]
            if B.thinned(b): break
            per = k
        scripts[name] = ["gen 44100"] + B.setall(cfg) + ["voices 0 " + B.chord(48, n=per), "voices 1 " + B.chord(48, n=per), "run 4410"]
        units[name] = go(scripts[name] + ["budget"]).budgets[0]["units"]
    return scripts, units


EQ = {"eqOn": True, "eqLow": 30, "eqMid": 30, "eqHigh": 30}
parts = {"space": {"spaceWidth": 130}, "eq": EQ, "phaser": {"phaserMix": 50}, "chorus": {"chorusMix": 50},
         "delay": {"delayMix": 50}, "reverb": {"reverbMix": 50}}
six = {}
for v in parts.values(): six.update(v)
heavy = {"v": 17, "shape": "ramp", "midiMode": "poly", "oscUnison": 3, "rack": "pl1 sp1 eq1 ph1 ch1 dl1 dl2 rv1",
         "sp1.width": 130, "eq1.on": True, "eq1.low": 30, "eq1.mid": 30, "eq1.high": 30, "ph1.mix": 50, "ch1.mix": 50,
         "dl1.mix": 40, "dl2.mix": 30, "dl2.ms": 500, "rv1.mix": 30}
bare = {k: v for k, v in heavy.items() if not k.startswith(("sp1", "eq1", "ph1", "ch1", "dl", "rv"))}
bare["rack"] = "pl1 sp1 eq1 ph1 ch1 dl1 rv1"
bare.update({"dl1.mix": 0, "rv1.mix": 0, "ph1.mix": 0, "ch1.mix": 0})
wide = lambda base, n: "+".join("%d/%r/1/%s" % (base + 3 * k, 440 * 2 ** ((base + 3 * k - 69) / 12), "x" if k == 0 else "y" if k == n - 1 else "u")
                                for k in range(n))
hands = lambda n, two: ["voices 0 " + wide(36, n)] + (["voices 1 " + wide(60, n)] if two else [])
rack_cases = {"base": ("setup", {}, 1), "plane2x": ("setup", {"planeMirror": 1, "planeOS": 2}, 1), "base2": ("setup", {}, 2)}
for k, f in parts.items(): rack_cases[k] = ("setup", f, 1); rack_cases[k + "2"] = ("setup", f, 2)
rack_cases["six"] = ("setup", six, 1); rack_cases["six2"] = ("setup", six, 2)
rack_cases["heavybare"] = ("code", bare, 2); rack_cases["heavy"] = ("code", heavy, 2)
rv = lambda r: {"v": 17, "shape": "sine", "midiMode": "poly", "rack": r, "rv1.mix": 50, "rv2.mix": 50}
rack_cases["rvone"] = ("code", rv("pl1 rv1"), 2); rack_cases["rvfurther"] = ("code", rv("pl1 rv1 rv2"), 2)


def rack_script(case, tail):
    how, f, n = case
    body = dict({"shape": "sine"}, **f) if how == "setup" else f
    return [how + " " + json.dumps(body)] + (["voices 0 " + B.chord(48, n=3)] + (["voices 1 " + B.chord(60, n=3)] if n == 2 else [])
                                             if how == "setup" or f.get("shape") == "sine" else hands(1, True)) + ["run 512", "budget"] + tail


def rounds(names, script_of, tail):
    out = []
    for r in range(B.ROUNDS):
        turn = names[r % len(names):] + names[:r % len(names)]
        out.append({n: go(script_of(n) + [tail]).times[0] for n in (turn if r % 2 == 0 else turn[::-1])})
    return out


if __name__ == "__main__":
    path, reps = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 5
    rack_only = "--rack-only" in sys.argv
    scripts, units = ({}, {}) if rack_only else model_scripts()
    rack_names = list(rack_cases)
    reps_out = []
    for i in range(reps):
        rec = {"t": time.time()}
        if not rack_only:
            rec["model"] = rounds(list(B.CASES), lambda n: scripts[n], "time 2")
        rec["rack"] = rounds(rack_names, lambda n: rack_script(rack_cases[n], []), "time 3")
        reps_out.append(rec)
        with open(path, "w") as f: json.dump({"units": units, "reps": reps_out}, f)
        print("rep %d done" % i, flush=True)
