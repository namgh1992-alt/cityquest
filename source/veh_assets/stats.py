import sys, time, pickle, numpy as np
sys.path.insert(0, '/home/claude/ktx'); sys.path.insert(0, '/home/claude/car4')
which, res = sys.argv[1], float(sys.argv[2])
t = time.time()
if which == 'pc': import build_power as B; parts = B.build(res)
elif which == 'coach': import build_coach as B; parts = B.build(res)
else: import build911 as B; parts = B.build(res)
out = []
for p in parts:
    m = p.mesh; T = m.tris(); inst = p.instances
    out.append(dict(id=p.id, col=p.collection, mat=p.material, cat=p.category, V=m.V.copy(), T=np.asarray(T), inst=None if inst is None else [np.asarray(M) for M in inst]))
pickle.dump(out, open(f'/home/claude/gameveh/{which}_{res}.pkl', 'wb'))
tot = 0
from collections import Counter
bycol = Counter(); bymat = Counter()
for o in out:
    n = len(o['T']) * (len(o['inst']) if o['inst'] else 1); tot += n; bycol[o['col']] += n; bymat[o['mat']] += n
print(which, res, 'parts', len(out), 'tris', tot, 'time', round(time.time() - t))
print(dict(bycol)); print(dict(bymat))
V = np.vstack([o['V'] for o in out]); print('bbox', V.min(0).round(3), V.max(0).round(3))
