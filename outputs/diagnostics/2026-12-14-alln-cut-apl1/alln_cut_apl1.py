"""Diagnostic only: cholinergic antennal-lobe LN -> LN cut at the default APL strength (x1). Not a model change.

Base: doomfly bc0084f, v6 calibrated brain with APL->KC efficacy unchanged (x1), unlike the 2026-12-13/14
cuts, which used x3. Gate protocol: 2 s dark, 1 s cue, 3 s dark; weights frozen, learning off.
Cues: right_blue, blue, horizontal. Conditions, in memory only:
  none_apl1:       no change (matched control at x1)
  ach_ln_ln_apl1:  efficacy 0 on ALLN->ALLN edges with a cholinergic presynaptic cell (16,465 edges)

Criterion, fixed before the data (same as 2026-12-13 runaway_cuts.py):
  plateau forms if spikes over all neurons in the last recovery second > 1.5 x the dark
  baseline second (1-2 s) of the same run.
The cut counts as necessary at x1 if the control forms a plateau and the cut forms none, for every cue.
KC spikes are reported separately, because at x1 the KCs themselves can run away (2026-12-07 gate).
"""
import json, time, numpy as np, pyarrow.feather as feather
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations, ROOT
from doom_learning_v2.vision import frame_for
from doom.transmitters import transmitter_signs

OUT = Path(__file__).resolve().parent / 'alln_cut_apl1.jsonl'
b = calibrated_brain(); b.weights_frozen = True
a = annotations(b.ids)
nt = feather.read_table(ROOT / 'connectome_data/malecns_v1/neurotransmitters.feather').to_pandas().set_index('body').reindex(b.ids)
cons = nt.consensus_nt.fillna('').to_numpy()
_, ambiguous = transmitter_signs(nt.consensus_nt.fillna(''))
t = a.type.fillna('').to_numpy(); sc = a.superclass.fillna('').to_numpy(); cl = a['class'].fillna('').to_numpy()
pre = np.repeat(np.arange(b.n, dtype=np.int32), np.diff(b.ptr)); post = b.post
kc = b.circuit['kc']; iskc = np.zeros(b.n, bool); iskc[kc] = True
aplkc = (t == 'APL')[pre] & iskc[post]
alln = cl == 'ALLN'
ach_ln = alln & (cons == 'acetylcholine')
amb_ln = alln & ambiguous
vnc = np.array([s.startswith(('vnc_', 'ascending_neuron', 'sensory_ascending')) or s == 'efferent_ascending' for s in sc])
rn = np.isin(cl, ['olfactory', 'hygrosensory', 'thermosensory'])
mask = ach_ln[pre] & alln[post]
cuts = {'none_apl1': (mask, 1.0), 'ach_ln_ln_apl1': (mask, 0.0)}
del pre
groups = {'kc': iskc, 'DNg33': t == 'DNg33', 'ALLN': alln, 'ALLN_ach': ach_ln, 'ALLN_gaba': alln & (cons == 'gaba'),
          'ALPN': cl == 'ALPN', 'receptor': rn, 'CX': cl == 'CX', 'vnc': vnc, 'PLP231': t == 'PLP231'}
gix = {k: np.flatnonzero(v) for k, v in groups.items()}
w0 = b.weight.copy()  # APL->KC unchanged (x1)
print('cells: ach ALLN', int(ach_ln.sum()), 'ambiguous ALLN', int(amb_ln.sum()), flush=True)
dark = frame_for('black')
for name, (mask, action) in cuts.items():
    b.weight[:] = w0
    b.weight[mask] = w0[mask] * action
    print(name, action, 'edges', int(mask.sum()), flush=True)
    for cue in ['right_blue', 'blue', 'horizontal']:
        b.reset(); fr = frame_for(cue); st = time.perf_counter()
        net = [0] * 60; g100 = {k: [0] * 60 for k in groups}
        for s in range(600):
            c, _ = b.rgb_step(fr if 200 <= s < 300 else dark, 10, learning=False)
            c = np.asarray(c); net[s // 10] += int(c.sum())
            for k, ix in gix.items(): g100[k][s // 10] += int(c[ix].sum())
        base, last = sum(net[10:20]), sum(net[50:60])
        r = {'cut': name, 'scale': action, 'edges': int(mask.sum()), 'cue_label': cue, 'baseline_second': base,
             'last_second': last, 'ratio': last / base, 'plateau': last > 1.5 * base,
             'groups_last_second': {k: sum(v[50:]) for k, v in g100.items()},
             'groups_baseline_second': {k: sum(v[10:20]) for k, v in g100.items()},
             'net_per_100ms': net, 'groups_per_100ms': g100, 'wall': time.perf_counter() - st}
        with open(OUT, 'a') as f: f.write(json.dumps(r) + '\n')
        print(name, cue, f"base {base} last {last} ratio {r['ratio']:.2f} plateau {r['plateau']} wall {r['wall']:.0f}s",
              r['groups_last_second'], flush=True)
