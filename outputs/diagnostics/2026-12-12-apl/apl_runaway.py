import json,numpy as np
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations
from doom_learning_v2.vision import frame_for
b=calibrated_brain(); b.weights_frozen=True
a=annotations(b.ids); t=a.type.fillna('')
kc=b.circuit['kc']; iskc=np.zeros(b.n,bool); iskc[kc]=True
apl=np.flatnonzero(t.eq('APL'))
pre=np.repeat(np.arange(b.n),np.diff(b.ptr))
into=iskc[b.post]; w=b.weight
src=pd_type=t.to_numpy()[pre[into]]
pos=w[into]>0
import collections
agg=collections.Counter()
for ty,ww in zip(src[pos],w[into][pos]): agg['KC' if ty.startswith('KC') else ty]+=ww
tot=sum(agg.values()); print('top excitatory sources onto KCs (share of positive input):')
for k,v in agg.most_common(8): print(f'  {k}: {v/tot:.1%}')
b.reset(); dark=frame_for('black'); fr=frame_for('right_blue'); rows=[]
for s in range(600):
    c,_=b.rgb_step(fr if 200<=s<300 else dark,10,learning=False)
    rows.append((s,int(c[kc].sum()),int(np.count_nonzero(c[kc])),int(c[apl[0]]),int(c[apl[1]]),int(c.sum())))
for r in rows:
    if r[0]%10==0 or (195<=r[0]<=240): print(r)
json.dump(rows,open('/tmp/claude-1000/s/803123810695/scratchpad/apl_runaway_trace.json','w'))
