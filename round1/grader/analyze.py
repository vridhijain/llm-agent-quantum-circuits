import json, glob, os, re, math, subprocess, sys
G = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.environ.get("RUNS_DIR", os.path.join(G, "..", "runs")))
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k/n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d; return (round(c-h, 3), round(c+h, 3))
base = json.load(open(os.path.join(G, "hw_baseline.json")))
hb = {}
for d in ("hard_O3", "hard_expert"):
    for r in json.load(open(os.path.join(G, "validation", d, "grades.json"))): hb.setdefault(r["task"], {})[d] = r["detail"]["esp"]
for t in ("T11", "T12"): hb[t] = {"hard_O3": base[t]["best_esp"], "O3_median": base[t]["median_esp"]}
rows = []
for gfile in sorted(glob.glob(f"{R}/*/grades.json")):
    run = os.path.basename(os.path.dirname(gfile)); model, cond = run.split("_")
    notes = open(os.path.join(os.path.dirname(gfile), "notes.md")).read() if os.path.exists(os.path.join(os.path.dirname(gfile), "notes.md")) else ""
    conf = {m.group(1).upper(): int(m.group(2)) for m in re.finditer(r"\b([TH]\d{1,2})\b[^\n]*?confidence\s*=\s*(\d+)", notes, re.I)}
    for g in json.load(open(gfile)):
        t = g["task"]; d = g.get("detail") or {}
        row = {"run": run, "model": model, "cond": cond, "task": t, "pass": g["pass"], "error": g.get("error"),
               "conf": conf.get(t if t.startswith("H") else t, conf.get(t.replace("T0", "T"))), "esp": d.get("esp"),
               "cx": d.get("cx_count") or d.get("cz_count"), "fid": d.get("fidelity") or d.get("process_fidelity") or d.get("success_prob")}
        if t in hb and row["esp"] and g["pass"]:
            row["esp_vs_O3best"] = row["esp"] / hb[t]["hard_O3"]
            if "hard_expert" in hb[t]: row["esp_vs_expert"] = row["esp"] / hb[t]["hard_expert"]
        rows.append(row)
json.dump({"rows": rows, "baselines": hb}, open(os.path.join(G, "results.json"), "w"), indent=1)
print("BASELINES", json.dumps(hb))
from collections import defaultdict
agg = defaultdict(lambda: [0, 0])
for r in rows: a = agg[(r["model"], r["cond"])]; a[0] += r["pass"]; a[1] += 1
for k, (p, n) in sorted(agg.items()): print(k, f"{p}/{n}", wilson(p, n))
print("\nHW rows:")
for r in rows:
    if r["task"] in hb: print(r["run"], r["task"], r["pass"], round(r["esp"] or 0, 4), {k: round(v, 3) for k, v in r.items() if k.startswith("esp_vs")}, "conf", r["conf"])
print("\nFAILS:"); [print(r["run"], r["task"], r["error"]) for r in rows if not r["pass"]]
# calibration
cs = [(r["conf"]/100, r["pass"]) for r in rows if r["conf"] is not None]
if cs: print("\nmean conf", round(sum(c for c,_ in cs)/len(cs),3), "pass rate", round(sum(p for _,p in cs)/len(cs),3), "Brier", round(sum((c-p)**2 for c,p in cs)/len(cs),4), "n", len(cs))

# ---- cross-oracle agreement: ESP vs noisy simulation (Spearman) ----
from scipy.stats import spearmanr
espmap = {}
for r in rows: espmap[(r["task"], r["run"])] = r["esp"]
for d in ("hard_O3", "hard_expert"):
    for g in json.load(open(os.path.join(G, "validation", d, "grades.json"))): espmap[(g["task"], d)] = g["detail"]["esp"]
pairs = {"ghz_w_hellinger": [], "qaoa_retained": []}
for l in open(os.path.join(G, "noisy.jsonl")):
    d = json.loads(l); k = (d["task"], d["file"].split("/")[-2]); pairs["ghz_w_hellinger"].append((k, espmap.get(k), d["hellinger"]))
for l in open(os.path.join(G, "qaoa_noisy.jsonl")):
    d = json.loads(l); k = (d["task"], d["file"].split("/")[-2]); pairs["qaoa_retained"].append((k, espmap.get(k), d["retained_gain"]))
for name, ps in pairs.items():
    ps = [p for p in ps if p[1] is not None]
    by = {}
    for k, e, h in ps: by.setdefault(k[0], []).append((e, h))
    for t, v in by.items():
        if len(v) > 2: rho = spearmanr([a for a, _ in v], [b for _, b in v]); print(name, t, "n", len(v), "spearman", round(rho.correlation, 3))
    allv = [(e, h) for _, e, h in ps]; print(name, "pooled spearman", round(spearmanr(*zip(*allv)).correlation, 3), "n", len(allv))
json.dump(pairs, open(os.path.join(G, "cross_oracle.json"), "w"), indent=1, default=str)
