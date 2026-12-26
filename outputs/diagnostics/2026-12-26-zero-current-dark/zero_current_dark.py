"""Is doomfly's dark activity caused by the currents added on top of the published model? (2026-12-26)

Rule, conditions, criterion and predictions: zero_current_dark-prereg.md, written and hashed before any run.
Base: doomfly a568b66, v6 calibrated brain. 3 s dark, weights frozen, learning off.

Usage: python zero_current_dark.py OUTDIR        (resumes; finished runs are skipped)
       python zero_current_dark.py --verdict OUTDIR
"""
import json, sys, time
from pathlib import Path
import numpy as np

CONDITIONS = {'v6': (12., True), 'nobias': (0., True), 'notonic': (12., False), 'zero': (0., False)}
SEEDS, NOISE_MV, MS, CHUNK_MS, SILENT = (1, 2, 3), .5, 3000, 100, 100


def main(outdir):
    from doom_learning_v6.calibration import calibrated_brain
    from doom_learning_v2.vision import frame_for
    from doom_learning.common import annotations
    b = calibrated_brain(); a = annotations(b.ids)
    sc = a.superclass.fillna('').to_numpy().astype(str)
    groups = {'kc': np.asarray(b.circuit['kc']),
              'vnc': np.flatnonzero(np.char.startswith(sc, 'vnc')),
              'dn': np.flatnonzero(sc == 'descending_neuron'),
              'ol': np.flatnonzero(sc == 'ol_intrinsic')}
    dark = frame_for('black'); tonic0 = b.tonic.copy(); v0 = b.initial['v'].copy()
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True); res = out / 'runs.jsonl'
    done = {(r['condition'], r['seed']) for r in (json.loads(l) for l in open(res))} if res.exists() else set()
    for name, (bias, tonic_on) in CONDITIONS.items():
        for seed in SEEDS:
            if (name, seed) in done: continue
            b.tonic[:] = tonic0 if tonic_on else 0.
            b.initial['v'] = (v0 + np.random.default_rng(seed).uniform(-NOISE_MV, NOISE_MV, v0.shape)).astype(v0.dtype)
            b.reset()
            print(f'== {name} seed {seed} (lamina_bias {bias}, tonic {"on" if tonic_on else "off"})', flush=True)
            per100, t0 = [], time.perf_counter()
            active = np.zeros(b.n, np.int64); late = np.zeros(b.n, np.int64)
            for i in range(MS // CHUNK_MS):
                counts, _ = b.rgb_step(dark, CHUNK_MS, learning=False, lamina_bias=bias)
                per100.append(int(counts.sum())); active += counts
                if i >= MS // CHUNK_MS - 5: late += counts
            r = {'condition': name, 'seed': seed, 'lamina_bias': bias, 'tonic': tonic_on,
                 'per_100ms': per100, 'late_total': int(sum(per100[-5:])),
                 'late_cells': int((late > 0).sum()), 'cells_firing_in_3s': int((active > 0).sum()),
                 'late_by_group': {k: int(late[ix].sum()) for k, ix in groups.items()},
                 'seconds': round(time.perf_counter() - t0, 1)}
            with open(res, 'a') as f: f.write(json.dumps(r) + '\n')
            print(f'   late 0.5 s total {r["late_total"]} from {r["late_cells"]} cells; '
                  f'groups {r["late_by_group"]}; {r["seconds"]} s', flush=True)
    b.tonic[:] = tonic0


def verdict(outdir):
    rows = [json.loads(l) for l in open(Path(outdir) / 'runs.jsonl')]
    by = {(r['condition'], r['seed']): r for r in rows}
    if set(by) != {(c, s) for c in CONDITIONS for s in SEEDS}:
        print(json.dumps({'verdict': 'incomplete', 'runs': len(by)})); return
    v6late = [by['v6', s]['late_total'] for s in SEEDS]
    v = {'late_total': {c: [by[c, s]['late_total'] for s in SEEDS] for c in CONDITIONS},
         'late_cells': {c: [by[c, s]['late_cells'] for s in SEEDS] for c in CONDITIONS},
         'late_by_group': {c: [by[c, s]['late_by_group'] for s in SEEDS] for c in CONDITIONS},
         'silent': {c: all(by[c, s]['late_total'] < SILENT for s in SEEDS) for c in CONDITIONS}}
    v['predictions'] = {
        '1_zero_silent': v['silent']['zero'],
        '2_nobias_silent_or_under_5pct': v['silent']['nobias'] or all(
            by['nobias', s]['late_total'] < .05 * v6late[i] for i, s in enumerate(SEEDS)),
        '3_notonic_active_within_2x': (not v['silent']['notonic']) and all(
            by['notonic', s]['late_total'] <= 2 * v6late[i] for i, s in enumerate(SEEDS)),
        '4_v6_matches_no_cue_runs': all(20000 <= by['v6', s]['late_total'] / 5 <= 35000 for s in SEEDS)}
    print(json.dumps(v, indent=1))
    (Path(outdir) / 'verdict.json').write_text(json.dumps(v, indent=1) + '\n')


if __name__ == '__main__':
    if sys.argv[1] == '--verdict': verdict(sys.argv[2])
    else: main(sys.argv[1])
