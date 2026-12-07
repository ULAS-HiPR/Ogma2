"""deadvia.py IN OUT : drop the via at (55.0, 12.65) beside R8007's via-in-pad and its two stubs (F.Cu and B.Cu);
it joined nothing else (D-7Dec.11)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf import Bd
B = Bd(sys.argv[1]); N = 'RECOVERY_ARMED_VBAT'
for l in ('F.Cu', 'B.Cu'): B.drop(N, l, (55.0, 13.6), (55.0, 12.65))
B.dropvia(N, (55.0, 12.65))
print(B.log); B.save(sys.argv[2])
