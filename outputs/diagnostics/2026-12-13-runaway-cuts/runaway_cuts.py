"""Diagnostic only: in-memory cuts to test what causes the network-wide runaway. Not a model change.

Base: doomfly v6 calibrated brain, APL->KC x3 in memory (as in the 2026-12-13 trace).
Gate protocol: 2 s dark, 1 s cue, 3 s dark; weights frozen, learning off.
Cues: right_blue, blue, horizontal. Each cut sets the listed edge efficacies to 0, in memory only:
  neck:     every edge between the brain side (superclass cb_*, ol_*, visual_*, descending_*,
            sensory_descending, efferent_descending) and the VNC side (vnc_*, ascending_neuron*,
            sensory_ascending*, efferent_ascending); other cells (ENS, unannotated) untouched
  alln_out: every outgoing edge of antennal-lobe local neurons (class ALLN, 420 cells)
  rn_in:    every incoming edge onto olfactory, hygrosensory and thermosensory receptor
            neurons (class olfactory / hygrosensory / thermosensory, 2,730 cells)

Criterion, fixed before the data (same network check as the 2026-12-13 sweep):
  plateau forms if spikes over all neurons in the last recovery second > 1.5 x the dark
  baseline second (1-2 s) of the same run.
A cut is necessary for the runaway if no plateau forms for any of the three cues.
"""
import json, time, numpy as np
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations
from doom_learning_v2.vision import frame_for

OUT = Path(__file__).resolve().parent / 'runaway_cuts.jsonl'
b = calibrated_brain(); b.weights_frozen = True
a = annotations(b.ids)
t = a.type.fillna('').to_numpy(); sc = a.superclass.fillna('').to_numpy(); cl = a['class'].fillna('').to_numpy()
pre = np.repeat(np.arange(b.n), np.diff(b.ptr)); post = b.post
kc = b.circuit['kc']; iskc = np.zeros(b.n, bool); iskc[kc] = True
aplkc = (t == 'APL')[pre] & iskc[post]
brain = np.array([s.startswith(('cb_', 'ol_', 'visual_', 'descending_')) or s in ('sensory_descending', 'efferent_descending') for s in sc])
vnc = np.array([s.startswith(('vnc_', 'ascending_neuron', 'sensory_ascending')) or s == 'efferent_ascending' for s in sc])
alln = cl == 'ALLN'
rn = np.isin(cl, ['olfactory', 'hygrosensory', 'thermosensory'])
cuts = {
    'neck': (brain[pre] & vnc[post]) | (vnc[pre] & brain[post]),
    'alln_out': alln[pre],
    'rn_in': rn[post],
}
groups = {'kc': iskc, 'DNg33': t == 'DNg33', 'ALLN': alln, 'ALPN': cl == 'ALPN', 'receptor': rn,
          'CX': cl == 'CX', 'vnc': vnc, 'PLP231': t == 'PLP231'}
gix = {k: np.flatnonzero(v) for k, v in groups.items()}
w0 = b.weight.copy(); w0[aplkc] *= 3
dark = frame_for('black')
for name, mask in cuts.items():
    b.weight[:] = w0; b.weight[mask] = 0
    print(name, 'edges cut', int(mask.sum()), flush=True)
    for cue in ['right_blue', 'blue', 'horizontal']:
        b.reset(); fr = frame_for(cue); st = time.perf_counter()
        net = [0] * 60; g100 = {k: [0] * 60 for k in groups}
        for s in range(600):
            c, _ = b.rgb_step(fr if 200 <= s < 300 else dark, 10, learning=False)
            c = np.asarray(c); net[s // 10] += int(c.sum())
            for k, ix in gix.items(): g100[k][s // 10] += int(c[ix].sum())
        base, last = sum(net[10:20]), sum(net[50:60])
        r = {'cut': name, 'edges_cut': int(mask.sum()), 'cue_label': cue, 'baseline_second': base,
             'last_second': last, 'ratio': last / base, 'plateau': last > 1.5 * base,
             'groups_last_second': {k: sum(v[50:]) for k, v in g100.items()},
             'groups_baseline_second': {k: sum(v[10:20]) for k, v in g100.items()},
             'net_per_100ms': net, 'groups_per_100ms': g100, 'wall': time.perf_counter() - st}
        with open(OUT, 'a') as f: f.write(json.dumps(r) + '\n')
        print(name, cue, f"base {base} last {last} ratio {r['ratio']:.2f} plateau {r['plateau']}",
              r['groups_last_second'], flush=True)
