"""nofill.py IN OUT : drop every zone's fill, keeping the file's own format. The board is then refilled in KiCad 10."""
import sys, re
s = open(sys.argv[1]).read()
s, n = re.subn(r'\n(\t+)\(filled_polygon\n.*?\n\1\)', '', s, flags=re.S)
open(sys.argv[2], 'w').write(s); print('fills dropped', n)
