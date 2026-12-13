"""Which cell types ignite first in the network-wide runaway? Criteria fixed 2026-12-13, before the trace finished.

Per cell type, from spikes per 10 ms bin:
  dark baseline: mean mu and SD sd over bins 100-199 (1-2 s, dark)
  threshold:     max(mu + 5 sd, 2 mu, 1 spike per bin)
  sustained:     mean over the last recovery second (bins 500-599) is above the threshold,
                 i.e. still elevated 2 s after the cue ended
  ignition bin:  for a sustained type, the first bin >= 200 (cue onset) at which the mean of
                 that bin and the next 4 is above the threshold
Report sustained types ordered by ignition bin, and the share of the network's excess spikes
(last recovery second minus dark baseline second) by type, superclass and class.
Run with doomfly's environment from ~/doomfly (needs annotations).
"""
import json, collections, numpy as np
from pathlib import Path
from doom_learning.common import annotations

D = Path(__file__).resolve().parent
meta = json.loads((D / 'trace_meta.json').read_text())
types = np.array(meta['types'])
report = {}
for cue in meta['cues']:
    z = np.load(D / f'trace_{cue}.npz')
    B = z['type_bins'].astype(float)
    a = annotations(z['ids']); t = a.type.fillna('').to_numpy()
    key = np.where(t == '', 'untyped:' + a.superclass.fillna('none').to_numpy(), t)
    sup = collections.defaultdict(collections.Counter); cls = collections.defaultdict(collections.Counter)
    for k, s, c in zip(key, a.superclass.fillna('none'), a['class'].fillna('none')):
        sup[k][s] += 1; cls[k][c] += 1
    ncell = collections.Counter(key)
    mu = B[100:200].mean(0); sd = B[100:200].std(0)
    thr = np.maximum.reduce([mu + 5 * sd, 2 * mu, np.ones_like(mu)])
    last = B[500:600].mean(0)
    sustained = np.flatnonzero(last > thr)
    roll = np.lib.stride_tricks.sliding_window_view(B[200:], 5, axis=0).mean(-1)  # (bins-4, types)
    ign = {}
    for j in sustained:
        above = np.flatnonzero(roll[:, j] > thr[j])
        ign[j] = int(200 + above[0]) if len(above) else None
    excess = B[500:600].sum(0) - B[100:200].sum(0)
    tot = excess[excess > 0].sum()
    def info(j):
        k = types[j]
        return {'type': k, 'cells': ncell[k], 'superclass': sup[k].most_common(1)[0][0],
                'class': cls[k].most_common(1)[0][0], 'ignition_ms_after_cue_onset': None if ign.get(j) is None else (ign[j] - 200) * 10,
                'baseline_per_s': float(B[100:200, j].sum()), 'last_s': float(B[500:600, j].sum()),
                'excess_share': float(max(excess[j], 0) / tot)}
    order = sorted(sustained, key=lambda j: (ign[j] if ign[j] is not None else 10**6, -excess[j]))
    by_sup = collections.Counter(); by_cls = collections.Counter()
    for j in np.flatnonzero(excess > 0):
        by_sup[sup[types[j]].most_common(1)[0][0]] += excess[j] / tot
        by_cls[cls[types[j]].most_common(1)[0][0]] += excess[j] / tot
    report[cue] = {'n_sustained_types': len(sustained),
                   'sustained_cells': int(sum(ncell[types[j]] for j in sustained)),
                   'earliest_sustained': [info(j) for j in order[:25]],
                   'top_excess': [info(j) for j in np.argsort(-excess)[:15]],
                   'excess_by_superclass': {k: round(v, 3) for k, v in by_sup.most_common(10)},
                   'excess_by_class': {k: round(v, 3) for k, v in by_cls.most_common(12)},
                   'network_per_100ms': B.sum(1).reshape(60, 10).sum(1).astype(int).tolist()}
(D / 'trace_analysis.json').write_text(json.dumps(report, indent=1))
for cue, r in report.items():
    print(f"\n== {cue}: {r['n_sustained_types']} sustained types ({r['sustained_cells']} cells)")
    print('network per 100 ms:', r['network_per_100ms'][18:40])
    print('earliest sustained (ms after cue onset, type, cells, superclass/class, baseline/s -> last s, excess share):')
    for x in r['earliest_sustained']:
        print(f"  {x['ignition_ms_after_cue_onset']!s:>5}  {x['type']:<28} {x['cells']:>5}  {x['superclass']}/{x['class']}"
              f"  {x['baseline_per_s']:.0f} -> {x['last_s']:.0f}  {x['excess_share']:.1%}")
    print('top excess:', [(x['type'], x['ignition_ms_after_cue_onset'], f"{x['excess_share']:.1%}") for x in r['top_excess']])
    print('by superclass:', r['excess_by_superclass'])
    print('by class:', r['excess_by_class'])
