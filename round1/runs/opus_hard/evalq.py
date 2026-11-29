import sys; sys.path.insert(0,'/home/claude/exp/runs/opus_hard')
from common import *
from h2_ref import target_state
import importlib
m=importlib.import_module(sys.argv[1] if len(sys.argv)>1 else 'h2_hw_qaoa_cube')
r=m.build(); qc=r['circuit']; o=r['output_qubits']
isa_check(qc)
print(fidelity(qc,o,target_state()), esp(qc,o), qc.count_ops())
