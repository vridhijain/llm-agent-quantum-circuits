"""Pre-flight check: run this the day before AND 10 minutes before the session. Prints READY if everything works."""
import subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
cases = [("qft5", "backups/vague/qft_vague.py", 0), ("qft5", "backups/precise/qft5_precise.py", 0),
         ("qaoa4", "backups/planted_bug/qaoa4_bug.py", 1), ("qaoa4", "backups/planted_bug/qaoa4_correct.py", 0),
         ("ghz16_chip", "backups/chip/ghz16_agent.py", 0), ("ghz32_chip", "backups/ghz32/ghz32_chip.py", 0)]
bad = 0
for task, f, want in cases:
    r = subprocess.run([sys.executable, "check.py", task, f], capture_output=True, text=True)
    ok = r.returncode == want; bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {task:<11} {f:<40} expected {'USABLE' if want == 0 else 'NOT USABLE'}")
r = subprocess.run([sys.executable, "scale_demo.py", "8", "16"], capture_output=True, text=True)
ok = r.returncode == 0 and "CHECK FAILED" not in r.stdout; bad += not ok
print(f"{'ok ' if ok else 'BAD'} scale_demo 8 16")
print("\nREADY" if not bad else f"\n{bad} PROBLEM(S): fix before the session")
sys.exit(1 if bad else 0)
