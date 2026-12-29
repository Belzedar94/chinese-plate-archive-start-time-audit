"""One file from all strips: the scan on which the program was tried and the scans of test 8. A scan stays out if fewer than three strips could be cut."""
import sys,numpy as np
out={}
for f in sys.argv[2:]:
    with np.load(f) as z:
        for k in z.files: out[k]=z[k]
n={}
for k in out: n.setdefault(k.split('|')[0],set()).add(k.split('|')[1])
print({k:len(v) for k,v in n.items()}); np.savez_compressed(sys.argv[1],**{k:v for k,v in sorted(out.items()) if len(n[k.split('|')[0]])>=3})
