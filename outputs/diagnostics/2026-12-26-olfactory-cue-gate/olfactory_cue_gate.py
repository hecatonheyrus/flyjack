"""Do odour cues pass the vision gate's criteria where the visual cues failed? (2026-12-26)

Rule, cue definition, criteria and predictions: olfactory_cue_gate-prereg.md, written and hashed before any run.
Base: doomfly a568b66, v6 calibrated brain, no engine change. Odour is delivered through the existing
`stimulation` argument of MemoryBrain.step, as the PPL101 punishment is. The screen stays black throughout.

Usage: python -m olfactory_cue_gate --sweep OUTDIR     ORN rate against injected current (run first)
       python -m olfactory_cue_gate OUTDIR             the 9 gate runs (resumes; finished runs are skipped)
       python -m olfactory_cue_gate --verdict OUTDIR    criteria and predictions
"""
import json, sys, time
from pathlib import Path
import numpy as np

# Cue definition, fixed in the preregistration: top 12 glomeruli by attributable KC drive, alternating by rank.
CUE_A = ('ORN_DP1m', 'ORN_VA2', 'ORN_DM6', 'ORN_DM2', 'ORN_DL1', 'ORN_DL2v')
CUE_B = ('ORN_DM1', 'ORN_DC1', 'ORN_DA1', 'ORN_VM5d', 'ORN_DM4', 'ORN_DP1l')
# Target ORN rates (Hz), from the sources recorded in the preregistration.
SPONTANEOUS_HZ, CUE_HZ = 0., 44.2        # achievable rates: {0, 44, 57, 68} Hz (sweep.json)
SPONT_CURRENT, CUE_CURRENT = 0., 8.
NOISE_MV, SEEDS = .5, (1, 2, 3)
LEAD_MS, CUE_MS, RECOVER_MS = 2000, 1000, 3000
CHUNK_MS = 100
SWEEP = (0., 2., 4., 6., 8., 10., 12.)


def brain_and_groups():
    from doom_learning_v6.calibration import calibrated_brain
    from doom_learning.common import annotations
    b = calibrated_brain(); a = annotations(b.ids)
    t = a.type.fillna('').astype(str).to_numpy(); cl = a['class'].fillna('').astype(str).to_numpy()
    orn = np.flatnonzero(cl == 'olfactory')
    g = {'orn': orn, 'kc': np.asarray(b.circuit['kc']), 'alpn': np.flatnonzero(cl == 'ALPN'),
         'alln': np.flatnonzero(cl == 'ALLN'),
         'cue_a': np.flatnonzero(np.isin(t, CUE_A) & (cl == 'olfactory')),
         'cue_b': np.flatnonzero(np.isin(t, CUE_B) & (cl == 'olfactory'))}
    assert len(g['cue_a']) == 332 and len(g['cue_b']) == 459, (len(g['cue_a']), len(g['cue_b']))
    return b, g


def run_window(b, dark, ms, stim, groups):
    """Advance in CHUNK_MS chunks. Returns per-chunk total and per-group spike counts."""
    out = {'total': [], **{k: [] for k in groups}}
    for _ in range(ms // CHUNK_MS):
        counts, _ = b.rgb_step(dark, CHUNK_MS, learning=False, stimulation=stim)
        out['total'].append(int(counts.sum()))
        for k, ix in groups.items(): out[k].append(int(counts[ix].sum()))
    return out


def one_run(b, g, label, seed, v0, dark):
    rng = np.random.default_rng(seed)
    b.initial['v'] = (v0 + rng.uniform(-NOISE_MV, NOISE_MV, v0.shape)).astype(v0.dtype)
    b.reset()
    spont = (g['orn'], np.float32(SPONT_CURRENT))
    cue_ix = g['cue_a'] if label == 'A' else g['cue_b'] if label == 'B' else None
    gr = {k: g[k] for k in ('orn', 'kc', 'alpn', 'alln')}
    kc = g['kc']; kc_cue = np.zeros(len(kc), np.int64); kc_late = np.zeros(len(kc), np.int64)
    cue_orn = np.zeros(len(cue_ix), np.int64) if cue_ix is not None else 0
    rec = {}
    t0 = time.perf_counter()
    rec['lead'] = run_window(b, dark, LEAD_MS, [spont], gr)
    stim = [spont] + ([(cue_ix, np.float32(CUE_CURRENT))] if cue_ix is not None else [])
    cue = {'total': [], **{k: [] for k in gr}}
    for _ in range(CUE_MS // CHUNK_MS):
        counts, _ = b.rgb_step(dark, CHUNK_MS, learning=False, stimulation=stim)
        cue['total'].append(int(counts.sum()))
        for k, ix in gr.items(): cue[k].append(int(counts[ix].sum()))
        kc_cue += counts[kc]
        cue_orn += counts[cue_ix] if cue_ix is not None else 0
    rec['cue'] = cue
    reco = {'total': [], **{k: [] for k in gr}}
    for i in range(RECOVER_MS // CHUNK_MS):
        counts, _ = b.rgb_step(dark, CHUNK_MS, learning=False, stimulation=[spont])
        reco['total'].append(int(counts.sum()))
        for k, ix in gr.items(): reco[k].append(int(counts[ix].sum()))
        if i >= RECOVER_MS // CHUNK_MS - 10: kc_late += counts[kc]
    rec['recover'] = reco
    return {'cue': label, 'seed': seed, 'windows': rec, 'seconds': round(time.perf_counter() - t0, 1),
            'kc_active_cue': int((kc_cue > 0).sum()), 'kc_cells': len(kc),
            'kc_spikes_cue': int(kc_cue.sum()), 'kc_spikes_last_second': int(kc_late.sum()),
            'kc_active_ids': np.flatnonzero(kc_cue > 0).tolist(),
            'all_orn_hz_cue': round(sum(cue['orn']) / (len(g['orn']) * CUE_MS / 1000), 2),
            'cue_orn_hz': None if cue_ix is None else round(float(cue_orn.sum()) / (len(cue_ix) * CUE_MS / 1000), 2),
            'lead_orn_hz': round(sum(rec['lead']['orn']) / (len(g['orn']) * LEAD_MS / 1000), 2),
            'spont_current': SPONT_CURRENT, 'cue_current': CUE_CURRENT}


def sweep(outdir):
    from doom_learning_v2.vision import frame_for
    b, g = brain_and_groups(); dark = frame_for('black')
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    rows = []
    v0 = b.initial['v'].copy()
    for c in SWEEP:
        b.initial['v'] = v0.copy(); b.reset()          # independent start per current
        for _ in range(2): b.rgb_step(dark, CHUNK_MS, learning=False, stimulation=[(g['orn'], np.float32(c))])
        counts_sum = np.zeros(b.n, np.int64)
        for _ in range(5):
            counts, _ = b.rgb_step(dark, CHUNK_MS, learning=False, stimulation=[(g['orn'], np.float32(c))])
            counts_sum += counts
        hz = counts_sum[g['orn']].sum() / (len(g['orn']) * .5)
        rows.append({'current': c, 'orn_hz': round(float(hz), 2),
                     'alpn_hz': round(float(counts_sum[g['alpn']].sum() / (len(g['alpn']) * .5)), 2),
                     'alln_hz': round(float(counts_sum[g['alln']].sum() / (len(g['alln']) * .5)), 2),
                     'kc_hz': round(float(counts_sum[g['kc']].sum() / (len(g['kc']) * .5)), 2),
                     'total_spikes_per_100ms': int(counts_sum.sum() / 5)})
        print(rows[-1], flush=True)
    (out / 'sweep.json').write_text(json.dumps(rows, indent=1) + '\n')


def main(outdir):
    from doom_learning_v2.vision import frame_for
    assert None not in (SPONT_CURRENT, CUE_CURRENT), 'set currents from the sweep first'
    b, g = brain_and_groups(); dark = frame_for('black')
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True); res = out / 'runs.jsonl'
    done = {(r['cue'], r['seed']) for r in (json.loads(l) for l in open(res))} if res.exists() else set()
    v0 = b.initial['v'].copy()
    for seed in SEEDS:
        for label in ('none', 'A', 'B'):
            if (label, seed) in done: continue
            print(f'== cue {label} seed {seed}', flush=True)
            r = one_run(b, g, label, seed, v0, dark)
            with open(res, 'a') as f: f.write(json.dumps(r) + '\n')
            print(f'   KCs active {r["kc_active_cue"]} ({100*r["kc_active_cue"]/r["kc_cells"]:.1f}%), '
                  f'KC spikes cue {r["kc_spikes_cue"]}, last second {r["kc_spikes_last_second"]}, '
                  f'{r["seconds"]} s', flush=True)


def verdict(outdir):
    rows = [json.loads(l) for l in open(Path(outdir) / 'runs.jsonl')]
    by = {(r['cue'], r['seed']): r for r in rows}
    if set(by) != {(c, s) for c in ('none', 'A', 'B') for s in SEEDS}:
        print(json.dumps({'verdict': 'incomplete', 'runs': len(by)})); return
    v = {'criteria': {}, 'per_run': {}}
    for c in ('A', 'B'):
        frac = [by[c, s]['kc_active_cue'] / by[c, s]['kc_cells'] for s in SEEDS]
        v['per_run'][c] = {'kc_fraction': [round(x, 4) for x in frac],
                           'kc_spikes_last_second': [by[c, s]['kc_spikes_last_second'] for s in SEEDS],
                           'late_total': [sum(by[c, s]['windows']['recover']['total'][-10:]) for s in SEEDS]}
    v['per_run']['none'] = {'kc_spikes_last_second': [by['none', s]['kc_spikes_last_second'] for s in SEEDS],
                            'late_total': [sum(by['none', s]['windows']['recover']['total'][-10:]) for s in SEEDS]}
    v['criteria']['1_sparseness'] = all(.005 <= f <= .15 for c in ('A', 'B') for f in v['per_run'][c]['kc_fraction'])
    jac = []
    for s in SEEDS:
        a, b_ = set(by['A', s]['kc_active_ids']), set(by['B', s]['kc_active_ids'])
        jac.append(round(len(a & b_) / max(1, len(a | b_)), 3))
    v['jaccard'] = jac; v['criteria']['2_separation'] = all(j < .5 for j in jac)
    base = [by['none', s]['kc_spikes_last_second'] for s in SEEDS]
    v['criteria']['3_recovery'] = all(by[c, s]['kc_spikes_last_second'] <= 2 * base[i] + 50
                                      for c in ('A', 'B') for i, s in enumerate(SEEDS))
    bt = [sum(by['none', s]['windows']['recover']['total'][-10:]) for s in SEEDS]
    v['criteria']['4_quiet_network'] = all(sum(by[c, s]['windows']['recover']['total'][-10:]) <= 1.05 * bt[i]
                                           for c in ('A', 'B') for i, s in enumerate(SEEDS))
    v['gate_1_passes'] = all(v['criteria'].values())
    print(json.dumps(v, indent=1))
    (Path(outdir) / 'verdict.json').write_text(json.dumps(v, indent=1) + '\n')


if __name__ == '__main__':
    if sys.argv[1] == '--sweep': sweep(sys.argv[2])
    elif sys.argv[1] == '--verdict': verdict(sys.argv[2])
    else: main(sys.argv[1])
