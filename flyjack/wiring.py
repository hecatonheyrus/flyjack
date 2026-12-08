"""Step 2: does the plastic site's output reach any candidate action readout?

Uses doomfly's prepared graph (outputs/doom/malecns_v1/graph.npz): every
retained MaleCNS v1.0 neuron and edge, with the same signed weights the
simulation uses (contact count x transmitter sign x 0.275).

Measure: signed, input-normalised propagation, as in the linear propagation
framework of Hoeller et al. (Cell 2026) but keeping transmitter sign. Each
edge's weight is divided by the target's total absolute input, so a value is
the fraction of a cell's input attributable to the source within k steps.
It is a static anatomical index, not a simulation and not a measured effect.
Hoeller et al. report that adding signs did not systematically improve their
ON/OFF predictions; the signed values here are hypotheses to test in the
full spiking model, not conclusions.

Reported for the MBON11 pair (10704, 11402): influence on every descending
neuron for k = 1..K, the current doomfly decoder cells (DNp20, DNpe017), and
candidate HIT/STAND pairs with influence of opposite sign or a strong
left/right asymmetry.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

DOOMFLY = Path.home() / 'doomfly'
MBON11 = (10704, 11402)
PPL101 = (11327, 11900)
CURRENT_DECODER = {'DNp20': (10059, 10162), 'DNpe017': (10527, 555871)}
# Descending types inspected in the spiking model (2026-12-08 cue sweep): DNp52 is the
# candidate decoder pair and stayed silent; DNg33 fired for right_blue/blue/gratings.
NAMED_DESCENDING = ('DNp52', 'DNg33')


def load(graph_path):
    g = np.load(graph_path)
    ptr, post, w, ids = g['ptr'], g['post'], g['weight'].astype(np.float64), g['ids']
    sys.path.insert(0, str(DOOMFLY))
    from doom_learning.common import annotations
    a = annotations(ids)
    return ptr, post, w, ids, a


def propagate(ptr, post, w, n, sources, k_max):
    total_in = np.zeros(n)
    np.add.at(total_in, post, np.abs(w))
    total_in[total_in == 0] = 1
    pre = np.repeat(np.arange(n), np.diff(ptr))
    norm = w / total_in[post]
    x = np.zeros(n)
    x[sources] = 1.
    layers, cumulative = [], np.zeros(n)
    for _ in range(k_max):
        nxt = np.zeros(n)
        np.add.at(nxt, post, norm * x[pre])
        nxt[sources] = 0  # do not count echoes back into the source itself
        cumulative += nxt
        layers.append(nxt.copy())
        x = nxt
    return layers, cumulative


def run(graph_path, out, k_max=4):
    ptr, post, w, ids, a = load(graph_path)
    n = len(ids)
    index = {int(x): i for i, x in enumerate(ids)}
    src = np.asarray([index[x] for x in MBON11])
    layers, cum = propagate(ptr, post, w, n, src, k_max)
    superclass = a.superclass.fillna('').astype(str).to_numpy()
    types = a.type.fillna('').astype(str).to_numpy()
    sides = a.somaSide.fillna('').astype(str).to_numpy() if 'somaSide' in a else np.asarray([''] * n)
    dn = np.flatnonzero(superclass == 'descending_neuron')
    if not len(dn):
        raise ValueError('No descending neurons found; check the annotation columns')
    order = np.argsort(-np.abs(cum[dn]))
    rank = {int(dn[j]): r + 1 for r, j in enumerate(order)}

    def cell(i):
        return {'body_id': int(ids[i]), 'type': types[i], 'side': sides[i],
                'by_step': [float(l[i]) for l in layers], 'cumulative': float(cum[i]),
                'rank_among_descending': rank.get(int(i))}

    direct_targets = post[ptr[src[0]]:ptr[src[0] + 1]].tolist() + post[ptr[src[1]]:ptr[src[1] + 1]].tolist()
    ranked = dn[np.argsort(-np.abs(cum[dn]))]
    decoder_cells = {name: [cell(index[b]) for b in pair if b in index] for name, pair in CURRENT_DECODER.items()}

    # Candidate pairs: within each DN type with a left and a right cell, the
    # left/right difference; and the most positive vs most negative DN overall.
    by_type = {}
    for i in dn:
        by_type.setdefault(types[i], []).append(i)
    asym = []
    for t, cells_ in by_type.items():
        L = [i for i in cells_ if sides[i] == 'L']
        R = [i for i in cells_ if sides[i] == 'R']
        if L and R:
            d = float(cum[R].sum() - cum[L].sum())
            asym.append({'type': t, 'R_minus_L': d, 'L': [cell(i) for i in L], 'R': [cell(i) for i in R]})
    asym.sort(key=lambda r: -abs(r['R_minus_L']))
    named = {t: [cell(i) for i in by_type.get(t, [])] for t in NAMED_DESCENDING}
    pos = [i for i in ranked if cum[i] > 0][:5]
    neg = [i for i in ranked if cum[i] < 0][:5]

    nonzero = int(np.count_nonzero(cum[dn]))
    report = {
        'graph': str(graph_path), 'neurons': n, 'edges': int(len(post)), 'steps': k_max,
        'source': {'type': 'MBON11', 'body_ids': list(MBON11), 'transmitter_sign_of_outputs': sorted(set(np.sign(w[ptr[src[0]]:ptr[src[0] + 1]]).tolist()))},
        'descending_neurons': int(len(dn)), 'descending_reached_within_k': nonzero,
        'descending_abs_influence_quantiles': {q: float(np.quantile(np.abs(cum[dn]), q)) for q in (.5, .9, .99, 1.)},
        'direct_descending_targets': [cell(i) for i in sorted(set(direct_targets)) if i in set(dn.tolist())],
        'current_decoder_cells': decoder_cells,
        'named_descending_cells': named,
        'top_descending_by_abs_influence': [cell(i) for i in ranked[:20]],
        'strongest_positive_descending': [cell(i) for i in pos],
        'strongest_negative_descending': [cell(i) for i in neg],
        'largest_left_right_asymmetry': asym[:10],
        'method': __doc__.strip(),
    }
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(report, indent=2))
    return report


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--graph', default=str(DOOMFLY / 'outputs/doom/malecns_v1/graph.npz'))
    p.add_argument('--out', default='outputs/wiring/mbon11-to-descending.json')
    p.add_argument('--steps', type=int, default=4)
    a = p.parse_args(argv)
    r = run(a.graph, a.out, a.steps)
    summary = {k: r[k] for k in ['descending_neurons', 'descending_reached_within_k']}
    summary['quantiles'] = r['descending_abs_influence_quantiles']
    summary['current_decoder'] = {k: [(c['side'], c['cumulative'], c['rank_among_descending']) for c in v] for k, v in r['current_decoder_cells'].items()}
    summary['named'] = {k: [(c['side'], c['cumulative'], c['rank_among_descending']) for c in v] for k, v in r['named_descending_cells'].items()}
    summary['asymmetry_top5'] = [(x['type'], x['R_minus_L']) for x in r['largest_left_right_asymmetry'][:5]]
    summary['direct_descending_targets'] = len(r['direct_descending_targets'])
    summary['top5'] = [(c['type'], c['side'], round(c['cumulative'], 6)) for c in r['top_descending_by_abs_influence'][:5]]
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
