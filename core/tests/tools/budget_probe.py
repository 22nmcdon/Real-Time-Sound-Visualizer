"""The budget check's timings, logged raw: what pieces/budget.py reads, and
what the machine was doing while it read it (18 Dec, the investigation of
budget.py failing inside full core runs and passing alone).

It changes nothing the check does. It wraps the pieces' Kit.run so every
`budget_cpp` script that ends in a `time` line is logged with its result and
the wall time it finished, and it samples /proc/stat (steal and busy time),
/proc/loadavg and the processes using a processor, once a second, into the
same log. So a log reads back as every round's raw times, in the order
budget.py takes them, beside the machine's state.

    python3 core/tests/tools/budget_probe.py LOG -- core/tests/pieces/run.py budget
    python3 core/tests/tools/budget_probe.py LOG -- core/tests/core_tests.py

runs the script named after `--` under the logger, as __main__, with its own
arguments. `budget_probe.py --read LOG` prints what the check read from the
log's last budget run, and the alternative readings weighed in web/README.md
("The budget check inside a full core run").
"""
import json, os, runpy, sys, threading, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # core/tests


def _stat():
    with open("/proc/stat") as f:
        cpu = [int(x) for x in f.readline().split()[1:]]
    return {"user": cpu[0] + cpu[1], "system": cpu[2], "idle": cpu[3] + cpu[4], "steal": cpu[7] if len(cpu) > 7 else 0}


def _busy():
    """The processes that used a processor in the last second, by name, in jiffies."""
    out = {}
    for pid in os.listdir("/proc"):
        if not pid.isdigit(): continue
        try:
            with open("/proc/%s/stat" % pid) as f: w = f.read().rsplit(")", 1)
            name = w[0].split("(", 1)[1]
            rest = w[1].split()
            out[pid] = (name, int(rest[11]) + int(rest[12]))
        except (OSError, IndexError, ValueError):
            pass
    return out


def install(log_path):
    log = open(log_path, "a", buffering=1)
    lock = threading.Lock()

    def write(rec):
        with lock: log.write(json.dumps(rec) + "\n")

    sys.path.insert(0, HERE)
    from pieces import kit as _kit
    plain = _kit.Kit.run

    def run(self, tool, text, *args):
        out = plain(self, tool, text, *args)
        if tool == "budget_cpp" and "\ntime" in "\n" + text:
            lines = text.strip().split("\n")
            times = [float(l.split()[1]) for l in out.split("\n") if l.startswith("time ")]
            write({"t": time.time(), "kind": "time", "head": lines[:3], "tail": lines[-3:], "ms": times})
        return out
    _kit.Kit.run = run

    def sample():
        last, procs = _stat(), _busy()
        while True:
            time.sleep(1)
            now, nprocs = _stat(), _busy()
            d = {k: now[k] - last[k] for k in now}
            hot = sorted(((v[1] - procs[p][1], v[0]) for p, v in nprocs.items() if p in procs and v[1] - procs[p][1] > 5), reverse=True)
            with open("/proc/loadavg") as f: load = float(f.read().split()[0])
            write({"t": time.time(), "kind": "machine", "load": load, **d, "hot": hot[:4]})
            last, procs = now, nprocs
    threading.Thread(target=sample, daemon=True).start()
    write({"t": time.time(), "kind": "start", "argv": sys.argv})


# --- reading a log back ---

def budget_runs(path):
    """Each budget piece's timings in the log, split where a run starts again
    (the worst-case pair is its first timing), as a list of runs of records."""
    runs = []
    for line in open(path):
        r = json.loads(line)
        if r["kind"] != "time": continue
        if r["tail"][-1] == "time 2" and any("releaseMs 5000" in h for h in r["head"] + r["tail"]) or not runs:
            if not runs or len(runs[-1]) > 30: runs.append([])
        runs[-1].append(r)
    return runs


def read(path):
    sys.path.insert(0, HERE)
    from pieces import budget as B
    runs = budget_runs(path)
    if not runs: print("no budget timings in", path); return
    recs = runs[-1]
    R, names = B.ROUNDS, list(B.CASES)
    rack = ["base", "plane2x", "base2"] + [k + s for k in ("space", "eq", "phaser", "chorus", "delay", "reverb") for s in ("", "2")] \
        + ["six", "six2", "heavybare", "heavy", "rvone", "rvfurther"]
    pairs, model, rackt = recs[:2 * R], recs[2 * R:2 * R + R * len(names)], recs[2 * R + R * len(names):]
    print("%d timings: %d pairs, %d model, %d rack (expected %d)" % (len(recs), len(pairs), len(model), len(rackt), R * len(rack)))
    rounds = []
    for r in range(R):
        turn = names[r % len(names):] + names[:r % len(names)]
        order = turn if r % 2 == 0 else turn[::-1]
        rounds.append({n: model[r * len(names) + i]["ms"][0] for i, n in enumerate(order)})
    rrounds = []
    for r in range(R):
        turn = rack[r % len(rack):] + rack[:r % len(rack)]
        order = turn if r % 2 == 0 else turn[::-1]
        rrounds.append({n: rackt[r * len(rack) + i]["ms"][0] for i, n in enumerate(order)})
    return {"rounds": rounds, "rack": rrounds, "recs": recs}


if __name__ == "__main__":
    if sys.argv[1] == "--read":
        d = read(sys.argv[2])
        print(json.dumps({"rounds": d["rounds"], "rack": d["rack"]}))
        sys.exit(0)
    log_path, sep, script, *rest = sys.argv[1:]
    assert sep == "--"
    install(os.path.abspath(log_path))
    sys.argv = [script] + rest
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    runpy.run_path(script, run_name="__main__")
