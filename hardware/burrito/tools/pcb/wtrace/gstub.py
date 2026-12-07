"""gstub.py IN OUT : U1401.7's GND stub at 0.25 mm, not 0.3 (KiCad 10 clears it from the neighbouring pad)."""
import sys, re
s = open(sys.argv[1]).read()
pat = r'(\(segment\n\t\t\(start 135\.025 155\.4\)\n\t\t\(end 135\.025 154\.7\)\n\t\t\(width )0\.3\)'
s, n = re.subn(pat, r'\g<1>0.25)', s); assert n == 1, n
open(sys.argv[2], 'w').write(s)
