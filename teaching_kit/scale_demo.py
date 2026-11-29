"""Scaling demo: GHZ-n on IBM Torino (FakeTorino). Compiler vs a simple calibration-aware method.
   python scale_demo.py            (sizes 8 16 32 48 64; about 1-2 minutes)
Every circuit is PROVEN correct with the stabilizer check before its ESP is reported."""
import sys, time
import qcheck as Q
from qiskit import QuantumCircuit
be = Q.backend()
sizes = [int(x) for x in sys.argv[1:]] or [8, 16, 32, 48, 64]
print(f"{'n':>4} {'compiler ESP':>13} {'calib-aware ESP':>16} {'ratio':>7}  proof")
for n in sizes:
    L = QuantumCircuit(n); L.h(0); [L.cx(i, i + 1) for i in range(n - 1)]
    e0, t0, oq0 = Q.compiler_baseline(L, be, seeds=10)
    t1, oq1 = Q.calibration_aware_ghz(n, be)
    ok0, _ = Q.ghz_proof_stabilizer(t0, oq0); ok1, _ = Q.ghz_proof_stabilizer(t1, oq1)
    assert not Q.chip_rules(t1, be), Q.chip_rules(t1, be)
    e1 = Q.esp(t1, oq1, be)
    print(f"{n:>4} {e0:>13.4f} {e1:>16.4f} {e1/e0:>6.2f}x  {'both correct' if ok0 and ok1 else 'CHECK FAILED'}")
