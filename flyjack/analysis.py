"""Pre-registered evaluation analysis (see docs/PROTOCOL.md, section Analysis).

Primary measure, per arm, on evaluation hands only:
  D = P(HIT | LOW cue) - P(HIT | HIGH cue)
LOW and HIGH are the hand classes with one dominant action (HIT and STAND).
Learning is supported only if ALL hold:
  1. the run is interpretable (gates passed, real brain, not diagnostic);
  2. D(plastic) - D(frozen) > 0 and D(plastic) - D(shuffled) > 0, each with
     the 95% bootstrap lower bound above zero (hands resampled as clusters);
  3. D(reset) - D(naive) has a 95% interval that includes zero (erasure).
Secondary: mean result per hand in bets, with 95% bootstrap intervals.
Changed weights, punishment counts and long runs are never evidence alone.
"""
import argparse
import json
from pathlib import Path

import numpy as np

B = 2000


def load(out):
    out = Path(out)
    manifest = json.loads((out / 'manifest.json').read_text())
    rows = [json.loads(x) for x in (out / 'events.jsonl').read_text().splitlines() if x.strip()]
    return manifest, [r for r in rows if r.get('phase') == 'eval'], rows


def per_hand(rows, arm):
    hands = []
    for r in rows:
        if r['arm'] != arm:
            continue
        low = [d['action'] == 'HIT' for d in r['decisions'] if d['class'] == 'LOW']
        high = [d['action'] == 'HIT' for d in r['decisions'] if d['class'] == 'HIGH']
        ties = sum(d['tie'] for d in r['decisions'])
        hands.append((low, high, r['result'], ties, len(r['decisions'])))
    return hands


def disc(hands):
    low = [x for h in hands for x in h[0]]
    high = [x for h in hands for x in h[1]]
    if not low or not high:
        return float('nan')
    return float(np.mean(low) - np.mean(high))


def boot(hands_a, hands_b, stat, rng):
    out = []
    for _ in range(B):
        a = [hands_a[i] for i in rng.integers(0, len(hands_a), len(hands_a))]
        b = [hands_b[i] for i in rng.integers(0, len(hands_b), len(hands_b))] if hands_b is not None else None
        out.append(stat(a) - (stat(b) if b is not None else 0))
    out = np.asarray(out)
    out = out[np.isfinite(out)]
    if not len(out):
        return [float('nan'), float('nan')]
    return [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))]


def mean_result(hands):
    return float(np.mean([h[2] for h in hands])) if hands else float('nan')


def analyse(out, seed=0):
    manifest, rows, _ = load(out)
    rng = np.random.default_rng(seed)
    arms = sorted({r['arm'] for r in rows})
    H = {a: per_hand(rows, a) for a in arms}
    report = {'interpretable_as_learning': manifest['interpretable_as_learning'], 'diagnostic': manifest['diagnostic'],
              'brain': manifest['brain'], 'arms': {}}
    for a in arms:
        h = H[a]
        decisions = sum(x[4] for x in h)
        report['arms'][a] = {
            'eval_hands': len(h), 'decisions': decisions,
            'low_decisions': sum(len(x[0]) for x in h), 'high_decisions': sum(len(x[1]) for x in h),
            'P_hit_low': float(np.mean([v for x in h for v in x[0]])) if any(x[0] for x in h) else None,
            'P_hit_high': float(np.mean([v for x in h for v in x[1]])) if any(x[1] for x in h) else None,
            'D': disc(h), 'D_ci95': boot(h, None, disc, rng),
            'tie_fraction': (sum(x[3] for x in h) / decisions) if decisions else None,
            'mean_result_per_hand': mean_result(h), 'mean_result_ci95': boot(h, None, mean_result, rng),
        }
    contrasts = {}
    for a, b in [('plastic', 'frozen'), ('plastic', 'shuffled'), ('reset', 'naive'), ('plastic', 'naive')]:
        if a in H and b in H:
            contrasts[f'{a}-{b}'] = {'D_difference': disc(H[a]) - disc(H[b]), 'ci95': boot(H[a], H[b], disc, rng)}
    report['contrasts'] = contrasts

    def above(k):
        return k in contrasts and contrasts[k]['ci95'][0] > 0

    def includes_zero(k):
        return k in contrasts and contrasts[k]['ci95'][0] <= 0 <= contrasts[k]['ci95'][1]

    criteria = {'interpretable_run': bool(manifest['interpretable_as_learning']),
                'plastic_beats_frozen': above('plastic-frozen'),
                'plastic_beats_shuffled': above('plastic-shuffled'),
                'reset_erases': includes_zero('reset-naive')}
    report['criteria'] = criteria
    report['learning_supported'] = all(criteria.values())
    report['verdict'] = ('Pre-registered criteria met for this run; replication on independent seeds is still required.'
                         if report['learning_supported'] else
                         'Learning not supported by this run.' + ('' if criteria['interpretable_run'] else
                         ' (Diagnostic or gate-failed run: not interpretable as learning whatever the numbers.)'))
    return report


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('out')
    a = p.parse_args(argv)
    report = analyse(a.out)
    (Path(a.out) / 'analysis.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
