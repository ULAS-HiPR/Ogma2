"""Top-level items of a KiCad schematic with their spans (balanced parentheses, strings respected)."""
import re
def items(s):
    out = []; depth = 0; i = 0; n = len(s); start = None; instr = False
    while i < n:
        c = s[i]
        if instr:
            if c == '\\': i += 2; continue
            if c == '"': instr = False
        elif c == '"': instr = True
        elif c == '(':
            depth += 1
            if depth == 2: start = i
        elif c == ')':
            if depth == 2: out.append((start, i + 1))
            depth -= 1
        i += 1
    return out
def kind(s, span): return re.match(r'\((\w+)', s[span[0]:span[1]]).group(1)
def pts(t): return [(float(a), float(b)) for a, b in re.findall(r'\((?:xy|at) ([\d.\-]+) ([\d.\-]+)', t)]
