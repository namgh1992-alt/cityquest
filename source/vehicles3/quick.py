import sys, time; sys.path.insert(0,'/home/claude/hero3')
from cars import Builder
for k in ['p911','xc90','charger']:
    t=time.time(); P=Builder(k,True).build(); nf=sum(len(p['F']) for p in P); print(k,len(P),'parts',nf,'faces',round(time.time()-t,1),'s')
