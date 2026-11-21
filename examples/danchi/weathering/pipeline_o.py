"""Round-O pipeline (the round-O generator in scripts/weathering; round N's pipeline plus the structural damage: the sea-air and half-way variants
of Decayed, and the structural rules S1-S6 of gate_o.py on every vacant build). Round N's text follows.

Round-N pipeline: Decayed (Derelict + 25 years vacant) and the years-vacant steps between
(Derelict + 5, + 10). The five presets and the rust control are round M's accepted builds (pipeline 103): the round-N
changes act only on years vacant > 0, so those builds are not rebuilt. Every build is gated as it finishes and its
texture checks run; a build is accepted only when both pass. Then the years-vacant series (Y1) over Derelict (103) and
the accepted vacant builds, and the page spec (round M's spec plus "decayed" and "vacant").

    python -I pipeline_n.py <tag> [N] [base tag]     N builds at once (default 3); base tag default 103

Writes real/<tag>_spec.json; a line per build on stdout."""
import json
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import batch_j as batch  # noqa: E402
import pipeline_j as pj  # noqa: E402

VAC = ["5", "10"]


def main():
    tag = sys.argv[1]
    n0 = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    base = sys.argv[3] if len(sys.argv) > 3 else "103"
    slots = os.path.join(HERE, "real", "%s_slots.txt" % tag)
    R = lambda k: "real/R%s_%s" % (tag, k)  # noqa: E731
    V = lambda v: "real/V%s_vacant_%s" % (tag, v)  # noqa: E731
    der0 = json.load(open(os.path.join(HERE, "real", "%s_spec.json" % base), encoding="utf-8"))["presets"]["derelict"]
    hold = ["--accent-from", der0]                    # the marks' gain Derelict solved, kept through the vacant years (Y2)
    pending = [{"out": R("decayed"), "args": ["decayed"] + hold}]
    pending += [{"out": V(v), "args": ["derelict", "--vacant", v] + hold} for v in VAC]
    VAR = [("half", "0.5"), ("sea", "1.0")]           # round O: Decayed where the air is harder on the bars
    pending += [{"out": R("decayed_" + k), "args": ["decayed", "--corrosion", c] + hold} for k, c in VAR]
    lock = threading.Lock()
    active = []
    t0 = time.time()
    while pending or active:
        active = [(t, j) for t, j in active if t.is_alive()]
        try:
            n = int(open(slots).read().strip()) if os.path.exists(slots) else n0
        except ValueError:
            n = n0
        while pending and len(active) < n:
            j = pending.pop(0)
            t = threading.Thread(target=batch.run, args=(j, lock))
            t.start()
            active.append((t, j))
        time.sleep(3)
    spec = json.load(open(os.path.join(HERE, "real", "%s_spec.json" % base), encoding="utf-8"))
    spec["tag"], spec["base"], spec["decayed"] = tag, base, R("decayed")
    ok, f = pj.accepted(R("decayed"))
    if not ok:
        spec.setdefault("rejected", {})["decayed"] = f
    der = spec["presets"]["derelict"]
    vd, vv, vbad = [], [], []
    for v, d in [("0", der)] + [(v, V(v)) for v in VAC] + [("25", R("decayed"))]:
        ok, f = pj.accepted(d)
        (vd.append(d), vv.append(float(v))) if ok else vbad.append((v, f))
    vj = "real/V%s_vacant_series.json" % tag
    print("vacant steps %s rejected %s series: %s" % (vv, vbad, pj.series("vacant", vd, vj) if len(vd) >= 2 else "under two"),
          flush=True)
    spec["vacant"] = {"values": vv, "dirs": vd, "series": vj, "rejected_steps": vbad}
    import subprocess                                # round O: the structural rules, per build and over the series
    wx = os.path.join(HERE, "..", "..", "..", "scripts", "weathering")
    so = {}
    for k, d in [("decayed", R("decayed"))] + [("vacant_" + v, V(v)) for v in VAC] + [("decayed_" + k, R("decayed_" + k)) for k, _ in VAR]:
        r = subprocess.run([sys.executable, "-I", os.path.join(wx, "gate_o.py"), os.path.join(HERE, d)], capture_output=True, text=True)
        open(os.path.join(HERE, d + ".gate_o.txt"), "w").write(r.stdout + r.stderr)
        so[k] = (r.stdout.strip().splitlines() or ["no output"])[-1]
        print("gate_o", k, so[k], flush=True)
    r = subprocess.run([sys.executable, "-I", os.path.join(wx, "gate_o.py"), "series"] + [os.path.join(HERE, d) for d in [V(v) for v in VAC] + [R("decayed")]],
                       capture_output=True, text=True)
    open(os.path.join(HERE, "real", "V%s_struct_series.json" % tag), "w").write(r.stdout)
    r = subprocess.run([sys.executable, "-I", os.path.join(wx, "gate_o.py"), "air"] + [os.path.join(HERE, d) for d in [R("decayed")] + [R("decayed_" + k) for k, _ in VAR]],
                       capture_output=True, text=True)       # S7: the fallen shares rise with the air
    open(os.path.join(HERE, "real", "R%s_struct_air.json" % tag), "w").write(r.stdout)
    spec["struct"] = {"gate_o": so, "series": "real/V%s_struct_series.json" % tag, "air": "real/R%s_struct_air.json" % tag,
                      "variants": {k: R("decayed_" + k) for k, _ in VAR}}
    for k, _ in VAR:
        okv, fv = pj.accepted(R("decayed_" + k))
        if not okv:
            spec.setdefault("rejected", {})["decayed_" + k] = fv
    json.dump(spec, open(os.path.join(HERE, "real/%s_spec.json" % tag), "w"), indent=1)
    print("wrote real/%s_spec.json (%.0f s)" % (tag, time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
