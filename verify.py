import json
rows = json.load(open("results.json"))["rows"]
def pct(vals, q):
    s = sorted(vals); k = (len(s) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return round(s[lo] + (s[hi] - s[lo]) * (k - lo), 3)
small = [r for r in rows if r["size"] == "small"]
vals = [r["create_to_first_result_s"] for r in small]
print(f"small n={len(small)} p50={pct(vals,0.5)} p95={pct(vals,0.95)} max={max(vals)}")
assert pct(vals, 0.5) == 1.304 and pct(vals, 0.95) == 3.009
print("verify ok")
