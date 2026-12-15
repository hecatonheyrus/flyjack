"""Diagnostic only: is the bilateral medulla burst driven by MeVPMe13? Not a model change.

Base and protocol as 2026-12-15 left_right.py: doomfly bc0084f v6 calibrated, APL x1, cholinergic ALLN->ALLN cut in
memory, 2 s dark + 1 s cue, weights frozen. Cues: right_blue, blue. Conditions, in memory only:
  control:  no further change
  cut:      efficacy 0 on all output edges of the 2 MeVPMe13 cells
Criterion, fixed before the data: the burst counts as MeVPMe13-driven if, for both cues, cue-second spikes of
Dm8a + Dm8b + Cm11 (a-d) + Mi18, summed over both sides, fall by at least 90% from control. Reported per side
too: for right_blue, the left (unlit) side is the test of the bilateral spread.
"""
import json, time, collections, numpy as np, pyarrow.feather as feather
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations, ROOT
from doom_learning_v2.vision import frame_for

OUT = Path(__file__).resolve().parent / 'mevpme13_cut.jsonl'
b = calibrated_brain(); b.weights_frozen = True; a = annotations(b.ids)
nt = feather.read_table(ROOT / 'connectome_data/malecns_v1/neurotransmitters.feather').to_pandas().set_index('body').reindex(b.ids)
cons = nt.consensus_nt.fillna('').to_numpy()
t = a.type.fillna('').to_numpy(); cl = a['class'].fillna('').to_numpy()
side = a.somaSide.fillna('?').to_numpy(); rs = a.rootSide.fillna('?').to_numpy(); side = np.where(side == '?', rs, side)
pre = np.repeat(np.arange(b.n, dtype=np.int32), np.diff(b.ptr))
alln = cl == 'ALLN'; b.weight[(alln & (cons == 'acetylcholine'))[pre] & alln[b.post]] = 0
cutmask = (t == 'MeVPMe13')[pre]; del pre
w0 = b.weight.copy()
BURST = ['Dm8a', 'Dm8b', 'Cm11a', 'Cm11b', 'Cm11c', 'Cm11d', 'Mi18']
SHOW = BURST + ['MeVPMe13', 'L1', 'Tm1', 'aMe12', 'Dm9']
ix = {(ty, s): np.flatnonzero((t == ty) & (side == s)) for ty in SHOW for s in 'LR'}
burst_ix = np.flatnonzero(np.isin(t, BURST))
print('cut edges', int(cutmask.sum()), flush=True)
dark = frame_for('black'); res = {}
for cond in ['control', 'cut']:
    b.weight[:] = w0
    if cond == 'cut': b.weight[cutmask] = 0
    for cue in ['right_blue', 'blue']:
        b.reset(); fr = frame_for(cue); st = time.perf_counter()
        base = np.zeros(b.n, np.int64); cc = np.zeros(b.n, np.int64)
        for s in range(300):
            c, _ = b.rgb_step(fr if 200 <= s < 300 else dark, 10, learning=False); c = np.asarray(c)
            if 100 <= s < 200: base += c
            elif s >= 200: cc += c
        r = {'condition': cond, 'cue_label': cue, 'cut_edges': int(cutmask.sum()) if cond == 'cut' else 0,
             'burst_cue_spikes': int(cc[burst_ix].sum()), 'burst_dark_spikes': int(base[burst_ix].sum()),
             'by_type_side': {f'{ty}|{s}': [int(base[v].sum()), int(cc[v].sum())] for (ty, s), v in ix.items()},
             'optic_total_cue': int(cc.sum()), 'wall': time.perf_counter() - st}
        res[(cond, cue)] = r
        with open(OUT, 'a') as f: f.write(json.dumps(r) + '\n')
        print(cond, cue, 'burst', r['burst_cue_spikes'], 'wall', round(r['wall']), {k: v[1] for k, v in r['by_type_side'].items() if v[1]}, flush=True)
drops = {cue: 1 - res[('cut', cue)]['burst_cue_spikes'] / max(res[('control', cue)]['burst_cue_spikes'], 1) for cue in ['right_blue', 'blue']}
verdict = {'drop_fraction': drops, 'mevpme13_driven': all(d >= .9 for d in drops.values())}
with open(OUT, 'a') as f: f.write(json.dumps({'verdict': verdict}) + '\n')
print('VERDICT', verdict, flush=True)
