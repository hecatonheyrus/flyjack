"""Diagnostic only: per-type spike trace of the network-wide runaway, APL->KC x3, gate protocol. Not a model change.

For right_blue, blue and horizontal: 2 s dark, 1 s cue, 3 s dark, weights frozen, learning off,
APL->KC efficacy x3 in memory (KCs mostly clamped, network still runs away; see the 2026-12-13 sweep).
Saves per 10 ms bin the spikes of every cell type, plus per-neuron spike counts in the dark
baseline second (1-2 s), the cue and the last recovery second, and each neuron's first spike after cue onset.
"""
import json, time, numpy as np
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations
from doom_learning_v2.vision import frame_for
OUT = Path(__file__).resolve().parent
b = calibrated_brain(); b.weights_frozen = True
a = annotations(b.ids)
t = a.type.fillna('').to_numpy()
types, tix = np.unique(np.where(t == '', 'untyped:' + a.superclass.fillna('none').to_numpy(), t), return_inverse=True)
kc = b.circuit['kc']; iskc = np.zeros(b.n, bool); iskc[kc] = True
isapl = t == 'APL'
pre = np.repeat(np.arange(b.n), np.diff(b.ptr)); aplkc = isapl[pre] & iskc[b.post]
b.weight[aplkc] *= 3
dark = frame_for('black')
meta = {'types': types.tolist(), 'apl_factor': 3, 'bin_ms': 10, 'cue_bins': [200, 300], 'cues': {}}
for cue in ['right_blue', 'blue', 'horizontal']:
    b.reset(); fr = frame_for(cue); st = time.perf_counter()
    bins = np.zeros((600, len(types)), np.int32)
    win = np.zeros((3, b.n), np.int32); first = np.full(b.n, -1, np.int32)
    for s in range(600):
        c, _ = b.rgb_step(fr if 200 <= s < 300 else dark, 10, learning=False)
        c = np.asarray(c)
        bins[s] = np.bincount(tix, weights=c, minlength=len(types))
        if 100 <= s < 200: win[0] += c
        if 200 <= s < 300: win[1] += c
        if 500 <= s < 600: win[2] += c
        if s >= 200: first[(first < 0) & (c > 0)] = s
    np.savez_compressed(OUT / f'trace_{cue}.npz', type_bins=bins, baseline=win[0], cue=win[1],
                        recovery_last_second=win[2], first_spike_bin_after_cue=first, ids=b.ids)
    meta['cues'][cue] = {'wall': time.perf_counter() - st, 'all_last_second': int(win[2].sum()),
                         'all_baseline_second': int(win[0].sum()), 'kc_last_second': int(win[2][kc].sum())}
    print(cue, meta['cues'][cue], flush=True)
    (OUT / 'trace_meta.json').write_text(json.dumps(meta))
