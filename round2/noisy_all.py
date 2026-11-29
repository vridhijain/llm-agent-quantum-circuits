"""Noisy second opinion for each scaling circuit, one subprocess per file with a time limit. Appends to noisy_scale.jsonl."""
import subprocess, sys, json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
files = sys.argv[1:] or sorted(glob.glob(os.path.join(HERE, "runs/*/ghz64_chip.py")) + glob.glob(os.path.join(HERE, "runs/*/qaoa*_chip.py")))
code = r'''
import sys, json, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[2]); import grade_scale as g, qcheck as Q, importlib.util, os
p = sys.argv[1]; task = os.path.basename(p).replace("_chip.py", "")
s = importlib.util.spec_from_file_location("s", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); r = m.build()
qc, oq = r["circuit"], list(r["output_qubits"])
if task.startswith("ghz"): out = {"hellinger": Q.noisy_ghz_hellinger(qc, oq, g.be)}
else:
    ret, ideal, noisy = g.qaoa_retained(qc, oq, int(task[4:])); out = {"retained": ret, "ideal_cut": ideal, "noisy_cut": noisy}
out.update({"file": p, "task": task}); print(json.dumps(out))
'''
for f in files:
    try:
        r = subprocess.run([sys.executable, "-c", code, f, HERE], capture_output=True, text=True, timeout=int(os.environ.get("NOISY_TIMEOUT","420")))
        line = [l for l in r.stdout.splitlines() if l.startswith("{")]
        rec = json.loads(line[-1]) if line else {"file": f, "error": r.stderr[-200:]}
    except subprocess.TimeoutExpired:
        rec = {"file": f, "error": "timeout 420s"}
    open(os.path.join(HERE, "noisy_scale.jsonl"), "a").write(json.dumps(rec) + "\n"); print(rec, flush=True)
