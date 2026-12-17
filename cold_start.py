#!/usr/bin/env python3
"""Measure Floo sandbox cold start as a distribution.

For each fresh sandbox: time `floo sandboxes create`, time the first
exec (cold: machine attaches and boots), then time three warm repeat
execs in the same sandbox. Terminates every sandbox it creates.
Requires the floo CLI with the target org active.
"""
import json, os, statistics, subprocess, sys, time

FLOO = os.path.expanduser("~/.local/bin/floo")
APP = os.environ.get("FLOO_APP", "burst-bench")
PLAN = [("small", 20), ("medium", 5), ("large", 5)]
CMD = ["python3", "-c", "print(6*7)"]


def run(args):
    t0 = time.perf_counter()
    p = subprocess.run([FLOO, "--json"] + args, capture_output=True, text=True, timeout=180)
    dt = time.perf_counter() - t0
    return dt, p


def pct(vals, q):
    s = sorted(vals)
    k = (len(s) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def stats(vals):
    return {
        "n": len(vals),
        "p50_s": round(pct(vals, 0.50), 3),
        "p95_s": round(pct(vals, 0.95), 3),
        "max_s": round(max(vals), 3),
        "min_s": round(min(vals), 3),
        "mean_s": round(statistics.mean(vals), 3),
    }


def main():
    org_dt, org_p = run(["orgs", "list"])
    org = json.loads(org_p.stdout)["data"]
    current = [o for o in org["orgs"] if o["current"]][0]
    assert current["slug"] == "floo-org", f"active org is {current['slug']}, refusing"
    print(f"active org: {current['slug']}", flush=True)

    rows = []
    for size, count in PLAN:
        for i in range(count):
            row = {"size": size, "index": i}
            dt, p = run(["sandboxes", "create", "--app", APP, "--size", size,
                         "--timeout", "600", "--tag", "task=cold-start"])
            row["create_s"] = round(dt, 3)
            data = json.loads(p.stdout)
            if not data.get("success"):
                row["error"] = data
                rows.append(row)
                print(json.dumps(row), flush=True)
                continue
            sb = data["data"]["id"] if "id" in data["data"] else data["data"].get("sandbox_id")
            row["sandbox_id"] = sb
            try:
                dt, p = run(["sandboxes", "exec", sb, "--"] + CMD)
                row["first_exec_s"] = round(dt, 3)
                row["first_exec_stdout"] = p.stdout.strip()[-200:]
                row["first_exec_rc"] = p.returncode
                row["create_to_first_result_s"] = round(row["create_s"] + row["first_exec_s"], 3)
                warm = []
                for _ in range(3):
                    dt, p = run(["sandboxes", "exec", sb, "--"] + CMD)
                    warm.append(round(dt, 3))
                row["warm_exec_s"] = warm
            finally:
                dt, p = run(["sandboxes", "terminate", "--yes-i-know-this-destroys-data", sb])
                row["terminate_s"] = round(dt, 3)
                row["terminate_rc"] = p.returncode
            rows.append(row)
            print(json.dumps(row), flush=True)

    ok = [r for r in rows if "first_exec_s" in r]
    summary = {}
    for size, _ in PLAN:
        sub = [r for r in ok if r["size"] == size]
        if not sub:
            continue
        summary[size] = {
            "create": stats([r["create_s"] for r in sub]),
            "first_exec_cold": stats([r["first_exec_s"] for r in sub]),
            "create_to_first_result": stats([r["create_to_first_result_s"] for r in sub]),
            "warm_exec": stats([w for r in sub for w in r["warm_exec_s"]]),
        }
    out = {"app": APP, "org": "floo-org", "command": " ".join(CMD),
           "rows": rows, "summary": summary}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
