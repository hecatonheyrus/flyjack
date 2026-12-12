"""Diagnostic only: right_blue under the gate protocol with scaled efficacies. Not a model change."""
import json,sys,numpy as np
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations
from doom_learning_v2.vision import frame_for
b=calibrated_brain(); b.weights_frozen=True
t=annotations(b.ids).type.fillna('').to_numpy()
kc=b.circuit['kc']; iskc=np.zeros(b.n,bool); iskc[kc]=True
apl=np.flatnonzero(t=='APL'); isapl=np.zeros(b.n,bool); isapl[apl]=True
pre=np.repeat(np.arange(b.n),np.diff(b.ptr))
kckc=iskc[pre]&iskc[b.post]; aplkc=isapl[pre]&iskc[b.post]
w0=b.weight.copy(); dark=frame_for('black'); out={}
conds=[('apl_x3',1,3),('kckc_x0.5',.5,1),('kckc_x0',0,1)]
for name,kk,ak in conds:
    b.weight[:]=w0; b.weight[kckc]*=kk; b.weight[aplkc]*=ak
    b.initial['v'][:]=b.rest
    for cue in ['right_blue','left_blue']:
        b.reset(); b.weight[:]=w0; b.weight[kckc]*=kk; b.weight[aplkc]*=ak
        act=np.zeros(len(kc),bool); win={'baseline':0,'cue':0,'recovery_last_second':0}; fr=frame_for(cue)
        for s in range(600):
            c,_=b.rgb_step(fr if 200<=s<300 else dark,10,learning=False); k=c[kc]
            if 100<=s<200:win['baseline']+=int(k.sum())
            if 200<=s<300:win['cue']+=int(k.sum());act|=k>0
            if 500<=s<600:win['recovery_last_second']+=int(k.sum())
        r={'active_kc':int(act.sum()),'fraction':float(act.mean()),**win}
        out[f'{name}/{cue}']=r; print(name,cue,r,flush=True)
json.dump(out,open('/tmp/claude-1000/s/803123810695/scratchpad/apl_sensitivity.json','w'),indent=1)
