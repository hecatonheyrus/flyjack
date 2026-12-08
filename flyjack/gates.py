"""Step 1 gate check, on the exact cues the blackjack task would use.

Vision gate (all thresholds fixed here, before any run; they are chosen
engineering criteria informed by reported sparse KC coding of roughly 5-10%
of cells per stimulus, not measured values for this model):
  V1 response:   each task cue activates at least 0.5% of all KCs
  V2 sparseness: each task cue activates at most 15% of all KCs
  V3 distinct:   Jaccard overlap of KCs active for LOW vs HIGH cue < 0.5
  V4 recovery:   KC spikes in the last second of recovery <= 2 x baseline + 50
Conditioning gate: read from doomfly's own conditioning results
(development_gate: positive paired cue selectivity in both counterbalances
exceeding backward and no-US; frozen and reset responses equal pre-training).

Protocol per cue mirrors doomfly v6 stability: 2 s dark warm-up, 1 s cue,
3 s dark recovery; weights frozen, learning off.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

from . import cues

DOOMFLY = Path.home() / 'doomfly'
THRESHOLDS = {'min_active_fraction': .005, 'max_active_fraction': .15, 'max_jaccard': .5,
              'recovery_factor': 2., 'recovery_floor_spikes': 50}


def assay(brain, label):
    b = brain.b
    b.reset()
    b.weights_frozen = True
    kc = b.circuit['kc']
    dark, frame = cues.frame_for('black'), cues.frame_for(label)
    active = np.zeros(len(kc), dtype=bool)
    windows = {'baseline': 0, 'cue': 0, 'recovery_last_second': 0}
    start = time.perf_counter()
    for t in range(600):  # 10 ms steps: 0-2 s warm-up, 2-3 s cue, 3-6 s recovery
        c, _ = b.rgb_step(frame if 200 <= t < 300 else dark, 10, learning=False)
        k = c[kc]
        if 100 <= t < 200:
            windows['baseline'] += int(k.sum())
        if 200 <= t < 300:
            windows['cue'] += int(k.sum())
            active |= k > 0
        if 500 <= t < 600:
            windows['recovery_last_second'] += int(k.sum())
    return {'cue': label, 'kc_count': int(len(kc)), 'active_kc': int(active.sum()),
            'active_fraction': float(active.mean()), 'kc_spikes': windows,
            'wall_seconds': time.perf_counter() - start}, active


def vision_gate(results, sets, task_cues):
    T = THRESHOLDS
    rows = {r['cue']: r for r in results}
    checks = {}
    for klass in ('LOW', 'HIGH'):
        r = rows[task_cues[klass]]
        checks[f'V1_{klass}_responds'] = r['active_fraction'] >= T['min_active_fraction']
        checks[f'V2_{klass}_sparse'] = r['active_fraction'] <= T['max_active_fraction']
        s = r['kc_spikes']
        checks[f'V4_{klass}_recovers'] = s['recovery_last_second'] <= T['recovery_factor'] * s['baseline'] + T['recovery_floor_spikes']
    a, b = sets[task_cues['LOW']], sets[task_cues['HIGH']]
    union = int((a | b).sum())
    jaccard = float((a & b).sum() / union) if union else 1.
    checks['V3_LOW_HIGH_distinct'] = jaccard < T['max_jaccard']
    return {'checks': {k: bool(v) for k, v in checks.items()}, 'jaccard_LOW_HIGH': jaccard, 'passed': all(checks.values())}


def conditioning_gate(path):
    p = Path(path)
    if not p.exists():
        return {'source': str(p), 'passed': False, 'reason': 'no conditioning results'}
    r = json.loads(p.read_text())
    return {'source': str(p), 'passed': bool(r.get('development_gate')), 'complete': r.get('complete')}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--out', default='outputs/gates/gate-status.json')
    p.add_argument('--conditioning', default=str(DOOMFLY / 'outputs/doom-learning/physiology-v5/conditioning/results.json'))
    p.add_argument('--cues', default=json.dumps(cues.DEFAULT_CUES))
    a = p.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        raise SystemExit('Fresh output path required')
    task_cues = json.loads(a.cues)
    from .brain import DoomflyBrain
    brain = DoomflyBrain()
    results, sets = [], {}
    for label in ['black', *dict.fromkeys(task_cues.values())]:
        r, s = assay(brain, label)
        results.append(r)
        sets[label] = s
        print(json.dumps(r), flush=True)
    vision = vision_gate(results, sets, task_cues)
    cond = conditioning_gate(a.conditioning)
    operant = {'passed': False, 'model': brain.kind,
               'reason': 'v6 KC-to-MBON11 rule has cue-only eligibility and one punishment-only compartment; '
                         'scripts/valence_check.py shows such a site cannot learn class-specific actions (docs/PROTOCOL.md gate 4).'}
    status = {'vision_gate': vision['passed'], 'conditioning_gate': cond['passed'], 'operant_gate': operant['passed'], 'operant': operant,
              'vision': vision, 'conditioning': cond, 'assays': results, 'thresholds': THRESHOLDS,
              'task_cues': task_cues, 'brain': brain.kind, 'method': __doc__.strip()}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(status, indent=2))
    print(json.dumps({'vision_gate': vision['passed'], 'conditioning_gate': cond['passed'], 'operant_gate': False, 'checks': vision['checks']}, indent=2))


if __name__ == '__main__':
    main()
