# Assert that every grades.json in a folder is all-PASS or all-FAIL. Usage: python3 expect.py <dir> PASS|FAIL
import json, sys, os
d, want = sys.argv[1], sys.argv[2]
rows = json.load(open(os.path.join(d, "grades.json")))
bad = [r["task"] for r in rows if r["pass"] != (want == "PASS")]
print(f"  {os.path.basename(d)}: {len(rows)} graded, expected all {want}: {'OK' if not bad else 'WRONG on ' + ','.join(bad)}")
sys.exit(1 if bad or not rows else 0)
