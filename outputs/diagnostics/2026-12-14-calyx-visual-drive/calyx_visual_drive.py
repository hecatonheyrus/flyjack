"""Diagnostic only: how fast the visual inputs to the KCs fire during each cue, with the AL loop cut. Not a model change.

Base: doomfly bc0084f, v6 calibrated brain, APL->KC x1. Cholinergic ALLN->ALLN edges (16,465) set to 0 in
memory so the antennal-lobe runaway does not mask visual drive (2026-12-14). Gate protocol truncated at cue end:
2 s dark, 1 s cue (no recovery); weights frozen, learning off. Cues: left_blue, right_blue, white (task cues), blue.
Records per-cell spike counts in the dark baseline second (1-2 s) and the cue second (2-3 s) for:
  photoreceptors (R1-R6, mapped R8), every visual presynaptic cell onto KCs (as in calyx_visual_wiring.py),
  and all KCs. From these, the efficacy-weighted visual input rate onto each KC during the cue
  (sum over visual inputs of efficacy x rate), to compare with the 44.4-unit volley / 1,400 unit*Hz mean
  threshold from the wiring analysis (7 mV / (5.0 mV*ms per unit) = 1,400 unit*Hz).
No criterion is tested: this is a measurement.
"""
import json, time, numpy as np, pyarrow.feather as feather
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations, ROOT
from doom_learning_v2.vision import frame_for

OUT = Path(__file__).resolve().parent / 'calyx_visual_drive.jsonl'
b = calibrated_brain(); b.weights_frozen = True
a = annotations(b.ids)
nt = feather.read_table(ROOT / 'connectome_data/malecns_v1/neurotransmitters.feather').to_pandas().set_index('body').reindex(b.ids)
cons = nt.consensus_nt.fillna('').to_numpy()
t = a.type.fillna('').to_numpy(); sc = a.superclass.fillna('').to_numpy(); cl = a['class'].fillna('').to_numpy()
pre = np.repeat(np.arange(b.n, dtype=np.int32), np.diff(b.ptr))
kc = b.circuit['kc']; iskc = np.zeros(b.n, bool); iskc[kc] = True
alln = cl == 'ALLN'
cut = (alln & (cons == 'acetylcholine'))[pre] & alln[b.post]
b.weight[cut] = 0
visual = np.isin(sc, ['visual_projection', 'visual_centrifugal', 'ol_intrinsic', 'ol_sensory'])
vedge = visual[pre] & iskc[b.post] & (b.weight > 0)
vcells = np.unique(pre[vedge])
# efficacy matrix visual cell -> KC as edge lists
ve_pre, ve_post, ve_w = pre[vedge], b.post[vedge], b.weight[vedge].astype(np.float64)
del pre
print('cut edges', int(cut.sum()), 'visual cells onto KCs', len(vcells), flush=True)
dark = frame_for('black')
for cue in ['left_blue', 'right_blue', 'white', 'blue']:
    b.reset(); fr = frame_for(cue); st = time.perf_counter()
    base = np.zeros(b.n, np.int64); cuec = np.zeros(b.n, np.int64)
    for s in range(300):
        c, _ = b.rgb_step(fr if 200 <= s < 300 else dark, 10, learning=False)
        c = np.asarray(c)
        if 100 <= s < 200: base += c
        elif s >= 200: cuec += c
    drive = np.bincount(ve_post, ve_w * cuec[ve_pre], b.n)[kc]  # unit*Hz over the 1 s cue
    drive0 = np.bincount(ve_post, ve_w * base[ve_pre], b.n)[kc]
    def by_type(cells, counts):
        out = {}
        for ty in sorted(set(t[cells])):
            ix = cells[t[cells] == ty]; out[ty] = {'cells': len(ix), 'spikes': int(counts[ix].sum()), 'active': int((counts[ix] > 0).sum()), 'max': int(counts[ix].max())}
        return out
    r = {'cue_label': cue, 'cut_edges': int(cut.sum()),
         'R1-R6': [int(base[b.retina].sum()), int(cuec[b.retina].sum())], 'R8': [int(base[b.r8].sum()), int(cuec[b.r8].sum())],
         'visual_inputs_cue': by_type(vcells, cuec), 'visual_inputs_dark': by_type(vcells, base),
         'kc_cue': by_type(kc, cuec), 'kc_dark': by_type(kc, base),
         'kc_visual_drive_unit_hz': {ty: {'cells': int((t[kc] == ty).sum()), 'q50': float(np.median(drive[t[kc] == ty])), 'max': float(drive[t[kc] == ty].max())}
                                     for ty in ['KCg-d', 'KCab-p', 'KCg-s1']},
         'kc_visual_drive_dark_max': float(drive0.max()), 'mean_threshold_unit_hz': 1400.0,
         'wall': time.perf_counter() - st}
    with open(OUT, 'a') as f: f.write(json.dumps(r) + '\n')
    va = {k: v['spikes'] for k, v in r['visual_inputs_cue'].items() if v['spikes']}
    print(cue, 'R1-6', r['R1-R6'], 'R8', r['R8'], 'KC cue', sum(v['spikes'] for v in r['kc_cue'].values()),
          'drive', r['kc_visual_drive_unit_hz'], 'wall', round(r['wall']), flush=True)
    print('  visual inputs firing in cue:', dict(sorted(va.items(), key=lambda kv: -kv[1])[:15]), flush=True)
