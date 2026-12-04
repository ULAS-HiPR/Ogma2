import re
def top_children(s):
    i=s.index('(')+1; depth=1; out=[]; n=len(s); start=None; instr=False
    while i<n:
        c=s[i]
        if instr:
            if c=='\\': i+=2; continue
            if c=='"': instr=False
        elif c=='"': instr=True
        elif c=='(':
            if depth==1: start=i
            depth+=1
        elif c==')':
            depth-=1
            if depth==1: out.append((start,i+1))
            if depth==0: break
        i+=1
    return out
def head(t):
    m=re.match(r'\((\w+)',t); return m.group(1) if m else '?'
