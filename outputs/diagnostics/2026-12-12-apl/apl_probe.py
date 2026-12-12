import numpy as np
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations
b=calibrated_brain(); a=annotations(b.ids); t=a.type.fillna('')
kc=b.circuit['kc']; iskc=np.zeros(b.n,bool); iskc[kc]=True
apl=np.flatnonzero(t.eq('APL')); print('APL cells',apl, list(a.instance.iloc[apl]))
pre=np.repeat(np.arange(b.n),np.diff(b.ptr))
for i in apl:
    out=slice(b.ptr[i],b.ptr[i+1]); po=b.post[out]; w=b.weight[out]
    k=iskc[po]; print(f'APL {i}: out edges {len(po)}, to KC {k.sum()} (KCs reached {len(np.unique(po[k]))}), w to KC sum {w[k].sum():.2f} mean {w[k].mean():.4f}; non-KC w sum {w[~k].sum():.2f}')
    inn=np.flatnonzero(b.post==i); ip=pre[inn]; ki=iskc[ip]
    print(f'   in edges {len(inn)}, from KC {ki.sum()} w sum {b.weight[inn][ki].sum():.2f} mean {b.weight[inn][ki].mean():.4f}; other in w sum {b.weight[inn][~ki].sum():.2f}')
# typical KC input weight
inkc=np.isin(b.post,kc); print('all inputs to KCs: edges',inkc.sum(),'w pos sum',b.weight[inkc][b.weight[inkc]>0].sum(),'neg sum',b.weight[inkc][b.weight[inkc]<0].sum())
print('weight stats (all)',np.percentile(np.abs(b.weight),[50,90,99]))
