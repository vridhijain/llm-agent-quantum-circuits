import sys, os, json, subprocess, glob
D = os.path.abspath(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__))
rows = []
NAMES = {"t01_ghz5","t02_ghz12_line","t03_w5","t04_w8_line","t05_qft5","t06_qft6_noswap","t07_iqft4","t08_grover4",
         "t09_grover3_two","t10_qaoa4","t11_hw_ghz8","t12_hw_qaoa6","h1_hw_ghz16","h2_hw_qaoa_cube","h3_hw_w8"}
for f in sorted(g for g in glob.glob(os.path.join(D, "*.py")) if os.path.basename(g)[:-3] in NAMES):
    b = os.path.basename(f); tid = ("T" + b[1:3]) if b[0] == "t" else ("H" + b[1])
    try:
        r = subprocess.run([sys.executable, "-I", os.path.join(here, "grade_one.py"), tid, f],
                           capture_output=True, text=True, timeout=600, cwd="/tmp")
        line = [l for l in r.stdout.splitlines() if l.startswith("{")]
        rows.append(json.loads(line[-1]) if line else {"task": tid, "file": f, "pass": False, "error": "grader crash: " + r.stderr[-300:]})
    except subprocess.TimeoutExpired:
        rows.append({"task": tid, "file": f, "pass": False, "error": "timeout"})
json.dump(rows, open(os.path.join(D, "grades.json"), "w"), indent=1, default=str)
for r in rows: print(r["task"], "PASS" if r["pass"] else "FAIL", r.get("error") or "", {k: r["detail"].get(k) for k in ("fidelity","process_fidelity","success_prob","qcec","esp","twoq_depth","nonadjacent_2q","isa_ok","forbidden_hits","has_swap") if r.get("detail") and k in r["detail"]})
