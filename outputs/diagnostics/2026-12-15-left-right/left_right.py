"""Diagnostic only: why left_blue drives almost nothing past the lamina while right_blue does. Not a model change.

Base and protocol as 2026-12-15 optic_lobe_trace.py: doomfly bc0084f v6 calibrated, APL x1, cholinergic
ALLN->ALLN cut in memory, 2 s dark + 1 s cue, weights frozen. Cues: left_blue, right_blue, blue.
Records per (type, somaSide) spikes in the dark second and the cue second for the optic-lobe superclasses and
photoreceptors, and the excitatory inputs onto Dm8a, Cm11b and Mi18 by presynaptic type and side.
Anatomy note: the left retina has 1,107 R1-R6 in the graph against 2,228 right; R8 is 402 left, 409 right.
No criterion: a measurement.
"""
import json, time, collections, numpy as np, pyarrow.feather as feather
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations, ROOT
from doom_learning_v2.vision import frame_for

D = Path(__file__).resolve().parent; OUT = D / 'left_right.jsonl'
b = calibrated_brain(); b.weights_frozen = True; a = annotations(b.ids)
nt = feather.read_table(ROOT / 'connectome_data/malecns_v1/neurotransmitters.feather').to_pandas().set_index('body').reindex(b.ids)
cons = nt.consensus_nt.fillna('').to_numpy()
t = a.type.fillna('').to_numpy(); sc = a.superclass.fillna('').to_numpy(); cl = a['class'].fillna('').to_numpy()
side = a.somaSide.fillna('?').to_numpy(); rs = a.rootSide.fillna('?').to_numpy(); side = np.where(side == '?', rs, side)
pre = np.repeat(np.arange(b.n, dtype=np.int32), np.diff(b.ptr))
alln = cl == 'ALLN'; b.weight[(alln & (cons == 'acetylcholine'))[pre] & alln[b.post]] = 0
opt = np.isin(sc, ['ol_sensory', 'ol_intrinsic', 'visual_projection', 'visual_centrifugal']) | np.isin(t, ['R1-R6', 'R8p', 'R8y'])
key = np.array([f'{x}|{s}' for x, s in zip(t, side)]); ok = opt & (t != '')
FOC = ['Dm8a', 'Cm11b', 'Mi18']
fin = np.isin(t[b.post], FOC) & (b.weight > 0)
inputs = {}
for p, q, w in zip(pre[fin], b.post[fin], b.weight[fin]):
    k = (t[q], f'{t[p]}|{side[p]}'); inputs[k] = inputs.get(k, 0.) + float(w)
top = {f: sorted([(k[1], v) for k, v in inputs.items() if k[0] == f], key=lambda kv: -kv[1])[:8] for f in FOC}
for f, v in top.items(): print('exc inputs onto', f, [(k, round(x, 1)) for k, x in v], flush=True)
del pre
dark = frame_for('black')
for cue in ['left_blue', 'right_blue', 'blue']:
    b.reset(); fr = frame_for(cue); st = time.perf_counter()
    base = np.zeros(b.n, np.int64); cc = np.zeros(b.n, np.int64)
    for s in range(300):
        c, _ = b.rgb_step(fr if 200 <= s < 300 else dark, 10, learning=False); c = np.asarray(c)
        if 100 <= s < 200: base += c
        elif s >= 200: cc += c
    agg = collections.defaultdict(lambda: [0, 0, 0])
    for i in np.flatnonzero(ok & ((cc > 0) | (base > 0))):
        x = agg[key[i]]; x[0] += int(base[i]); x[1] += int(cc[i])
    for k in set(key[ok]): agg[k][2] = 0
    r = {'cue_label': cue, 'by_type_side': {k: {'dark': v[0], 'cue': v[1]} for k, v in agg.items() if v[0] or v[1]},
         'focus_inputs_activity': {f: {k: {'efficacy': round(x, 1), 'dark': agg[k][0], 'cue': agg[k][1]} for k, x in v} for f, v in top.items()},
         'wall': time.perf_counter() - st}
    with open(OUT, 'a') as f: f.write(json.dumps(r) + '\n')
    print(f'\n{cue} wall {r["wall"]:.0f}s', flush=True)
    for ty in ['R1-R6', 'R8p', 'R8y', 'L1', 'L2', 'L3', 'Dm8a', 'Dm8b', 'Cm11b', 'Mi18', 'Tm1', 'aMe12']:
        print('  %-6s' % ty, {s: (agg[f'{ty}|{s}'][0], agg[f'{ty}|{s}'][1]) for s in ['L', 'R']}, flush=True)
    for f, v in r['focus_inputs_activity'].items(): print('  inputs', f, {k: (x['dark'], x['cue']) for k, x in v.items()}, flush=True)
