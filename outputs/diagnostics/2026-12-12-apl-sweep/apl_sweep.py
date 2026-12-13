"""Diagnostic only: APL->KC efficacy sweep, all cues, flyjack gate protocol. Not a model change."""
import json,time,numpy as np
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations
from doom_learning_v2.vision import frame_for
OUT='/home/vadim/flyjack/outputs/diagnostics/2026-12-12-apl-sweep/apl_sweep.jsonl'
b=calibrated_brain(); b.weights_frozen=True
t=annotations(b.ids).type.fillna('').to_numpy()
kc=b.circuit['kc']; iskc=np.zeros(b.n,bool); iskc[kc]=True
apl=np.flatnonzero(t=='APL'); isapl=np.zeros(b.n,bool); isapl[apl]=True
pre=np.repeat(np.arange(b.n),np.diff(b.ptr)); aplkc=isapl[pre]&iskc[b.post]
w0=b.weight.copy(); dark=frame_for('black')
cues=['black','left_blue','white','right_blue','blue','green','vertical','horizontal']
for f in [1.5,2,3,5]:
    b.weight[:]=w0; b.weight[aplkc]*=f
    for cue in cues:
        b.reset(); fr=frame_for(cue); act=np.zeros(len(kc),bool); st=time.perf_counter()
        win={'baseline':0,'cue_window':0,'recovery_last_second':0}; kc100=[0]*60; all100=[0]*60; apl_rec=0
        for s in range(600):
            c,_=b.rgb_step(fr if 200<=s<300 else dark,10,learning=False); k=c[kc]; ks=int(k.sum())
            kc100[s//10]+=ks; all100[s//10]+=int(c.sum())
            if 100<=s<200:win['baseline']+=ks
            if 200<=s<300:win['cue_window']+=ks;act|=k>0
            if 500<=s<600:win['recovery_last_second']+=ks;apl_rec+=int(c[apl].sum())
        r={'apl_factor':f,'cue':cue,'active_kc':int(act.sum()),'fraction':float(act.mean()),**win,
           'apl_spikes_last_second':apl_rec,'kc_per_100ms':kc100,'all_per_100ms':all100,'wall':time.perf_counter()-st}
        open(OUT,'a').write(json.dumps(r)+'\n')
        print(f,cue,r['active_kc'],f"{r['fraction']:.2%}",win,'all_last_s',sum(all100[50:]),flush=True)
