"""Diagnostic only, reads wiring, runs no simulation: can T4/T5 (motion) output reach the Kenyon cells (KCs)?

Base: doomfly v6 calibrated brain. Read only. For each visual cell with excitatory synapses onto KCs, the share
of its total input that traces back to T4/T5, or to Mi1/Tm3/Tm1/Tm2, in exactly 1, 2 and 3 steps. Shares use
absolute efficacies normalised by each cell's total input: they ignore sign and measure reach, not activity.
KC-weighted: mean over those cells, weighted by their excitatory efficacy onto KCs. Reference: HS/VS cells.
Run from ~/doomfly with PYTHONPATH=$PWD; prints to stdout (saved as t4t5_kc_wiring.log).
"""
import re, collections, numpy as np, scipy.sparse as sp
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations
b=calibrated_brain(); a=annotations(b.ids); t=a.type.fillna('').to_numpy(); sc=a.superclass.fillna('').to_numpy()
n=b.n; W=sp.csr_matrix((np.abs(b.weight).astype(np.float32),b.post,b.ptr),shape=(n,n))
E=sp.csr_matrix((np.maximum(b.weight,0).astype(np.float32),b.post,b.ptr),shape=(n,n))
kc=np.zeros(n,bool); kc[b.circuit['kc']]=True
vis=np.isin(sc,['visual_projection','visual_centrifugal','ol_intrinsic','ol_sensory'])
m45=np.array([bool(re.fullmatch(r'T[45][a-d]?',x)) for x in t]); med=np.isin(t,['Mi1','Tm3','Tm1','Tm2'])
print('T4/T5 cells',m45.sum(),collections.Counter(t[m45])); print('Mi1/Tm3/Tm1/Tm2',med.sum())
tot=np.asarray(W.sum(0)).ravel(); tot[tot==0]=1
print('direct |w| onto KC: T4T5',W[m45][:,kc].sum(),'medulla4',W[med][:,kc].sum(),'all visual exc',E[vis][:,kc].sum())
toKC=np.asarray(E[:,kc].sum(1)).ravel()*vis
def share(src):  # mean input fraction traced to src in 1,2,3 steps (absolute weights, column normalised)
    x=src.astype(np.float64); out=[]
    for _ in range(3):
        x=np.asarray(W.T@x).ravel()/tot; out.append(x.copy())
    return out
s45=share(m45); sm=share(med)
types=collections.Counter()
for i in np.flatnonzero(toKC): types[t[i]]+=toKC[i]
print('type, exc onto KC, input share 1/2/3 steps from T4T5 | from medulla4 (%)')
for k,v in types.most_common(16):
    c=(t==k)
    print(f'{k:12s}{c.sum():4d}{v:8.1f} ',' '.join(f'{100*x[c].mean():6.2f}' for x in s45),' | ',' '.join(f'{100*x[c].mean():6.2f}' for x in sm))
w=toKC/toKC.sum(); print('KC-weighted: ',[round(100*float(w@x),2) for x in s45],[round(100*float(w@x),2) for x in sm])
ref=np.array([x.startswith(('HS','VS')) and len(x)<=4 for x in t]); print('reference HS/VS',sorted(set(t[ref])),[round(100*float(x[ref].mean()),2) for x in s45])
