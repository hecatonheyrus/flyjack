"""Diagnostic only, reads wiring, runs no simulation: signs and strengths of antennal-lobe local neurons.

Base: doomfly bc0084f, v6 calibrated brain (efficacies = synapse count x sign x 0.275; v6 edge
corrections touch photoreceptors only). Sign rule (doom/transmitters.py): ACh +; GABA, glutamate,
histamine -; missing, conflicting or modulator-only transmitter -> +1 (flagged 'ambiguous').

For class ALLN (antennal-lobe local neurons) this records:
  1. per type: cells, MaleCNS consensus transmitter per cell, cell-type prediction and confidence,
     ground truth if present, and the sign the model gives its outgoing edges;
  2. output efficacy, excitatory vs inhibitory, split by target: ALLN, ALPN, receptor neurons
     (olfactory/hygrosensory/thermosensory), other;
  3. input efficacy, excitatory vs inhibitory, onto ALLN and ALPN, split by source group;
  4. the same for the types that ignite first or contribute most (focus list).
Writes alln_wiring.json next to this script.
"""
import json, numpy as np, pyarrow.feather as feather
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations, ROOT

OUT = Path(__file__).resolve().parent / 'alln_wiring.json'
FOCUS = ['lLN1_bc', 'lLN2P_a', 'lLN2P_b', 'lLN2P_c', 'lLN2X12', 'v2LN30']

b = calibrated_brain()
a = annotations(b.ids)
nt = feather.read_table(ROOT / 'connectome_data/malecns_v1/neurotransmitters.feather').to_pandas().set_index('body').reindex(b.ids)
t = a.type.fillna('').to_numpy(); cl = a['class'].fillna('').to_numpy()
pre_all = np.repeat(np.arange(b.n, dtype=np.int32), np.diff(b.ptr))
# Keep only edges with an ALLN or ALPN endpoint: every quantity below is about those edges.
keep = np.isin(cl, ['ALLN', 'ALPN'])
sel = keep[pre_all] | keep[b.post]
pre = pre_all[sel]; post = b.post[sel]; w = b.weight[sel].astype(np.float64); del pre_all

grp = np.full(b.n, 'other', dtype='U8')
grp[np.isin(cl, ['olfactory', 'hygrosensory', 'thermosensory'])] = 'receptor'
grp[cl == 'ALPN'] = 'ALPN'; grp[cl == 'ALLN'] = 'ALLN'
G = ['ALLN', 'ALPN', 'receptor', 'other']
alln = cl == 'ALLN'; alpn = cl == 'ALPN'

def split(mask, by):
    """Sum of excitatory and inhibitory efficacy over edges in mask, split by group of `by` cell."""
    r = {}
    for g in G:
        m = mask & (grp[by] == g)
        r[g] = {'exc': float(w[m & (w > 0)].sum()), 'inh': float(-w[m & (w < 0)].sum()), 'edges': int(m.sum())}
    r['all'] = {k: sum(r[g][k] for g in G) for k in ['exc', 'inh', 'edges']}
    for v in r.values(): v['exc_fraction'] = v['exc'] / (v['exc'] + v['inh']) if v['exc'] + v['inh'] else None
    return r

def cell_sign(i):
    s = np.sign(b.weight[b.ptr[i]:b.ptr[i + 1]]); s = s[s != 0]
    return int(s[0]) if len(s) and (s == s[0]).all() else (0 if not len(s) else 'mixed')

def type_record(cells):
    out_mask = np.isin(pre, cells); in_mask = np.isin(post, cells)
    cons = nt.consensus_nt.iloc[cells].fillna('missing').value_counts().to_dict()
    pred = nt.predicted_nt.iloc[cells].fillna('missing').value_counts().to_dict()
    gt = nt.ground_truth.iloc[cells].dropna().astype(str).value_counts().to_dict()
    signs = {}
    for i in cells: s = str(cell_sign(i)); signs[s] = signs.get(s, 0) + 1
    ctp = nt.celltype_predicted_nt.iloc[cells].dropna()
    ctc = nt.celltype_predicted_nt_confidence.iloc[cells].dropna()
    return {'cells': len(cells), 'consensus_nt': cons, 'cell_predicted_nt': pred,
            'celltype_predicted_nt': ctp.value_counts().to_dict(),
            'celltype_confidence_mean': float(ctc.mean()) if len(ctc) else None,
            'ground_truth': gt, 'model_out_sign_cells': signs,
            'output_by_target': split(out_mask, post), 'input_by_source': split(in_mask, pre)}

res = {'base': 'doomfly bc0084f v6 calibrated brain; read only',
       'tonic_on_ALLN': float(np.abs(b.tonic[alln]).max()), 'tonic_on_ALPN': float(np.abs(b.tonic[alpn]).max()),
       'n_ALLN': int(alln.sum()), 'n_ALPN': int(alpn.sum())}
res['ALLN_all'] = type_record(np.flatnonzero(alln))
res['ALPN_all'] = {'cells': int(alpn.sum()), 'input_by_source': split(alpn[post], pre),
                   'output_by_target': split(alpn[pre], post)}
res['types'] = {ty: type_record(np.flatnonzero(alln & (t == ty))) for ty in sorted(set(t[alln]))}
res['focus'] = FOCUS

# Per-cell input balance onto ALLN and ALPN: distribution of exc / (exc + inh).
def per_cell_balance(mask):
    m = mask[post]; e = np.bincount(post[m & (w > 0)], w[m & (w > 0)], b.n)[mask]
    i = np.bincount(post[m & (w < 0)], -w[m & (w < 0)], b.n)[mask]
    f = e / np.maximum(e + i, 1e-12)
    return {'exc_fraction_quantiles': dict(zip(['min', 'q10', 'q50', 'q90', 'max'],
                                               map(float, np.quantile(f, [0, .1, .5, .9, 1])))),
            'exc_total_median': float(np.median(e)), 'inh_total_median': float(np.median(i))}
res['ALLN_input_balance_per_cell'] = per_cell_balance(alln)
res['ALPN_input_balance_per_cell'] = per_cell_balance(alpn)
# ALLN output split by the presynaptic cell's consensus transmitter (cell level), and by target group.
cons_cell = nt.consensus_nt.fillna('missing').to_numpy()
res['ALLN_output_by_consensus_nt'] = {
    c: split(alln[pre] & (cons_cell[pre] == c), post) for c in sorted(set(cons_cell[alln]))}
res['ALLN_cells_with_ground_truth'] = int(nt.ground_truth.iloc[np.flatnonzero(alln)].notna().sum())
OUT.write_text(json.dumps(res, indent=1) + '\n')
for c, r in res['ALLN_output_by_consensus_nt'].items():
    print('by nt', c, {g: round(r[g]['exc'] + r[g]['inh']) for g in G + ['all']})
print('ALLN cells with ground truth', res['ALLN_cells_with_ground_truth'])

def fmt(r): return f"exc {r['exc']:.0f} inh {r['inh']:.0f} excfrac {r['exc_fraction'] if r['exc_fraction'] is None else round(r['exc_fraction'], 3)}"
print('ALLN', res['n_ALLN'], 'tonic', res['tonic_on_ALLN'])
x = res['ALLN_all']; print('consensus', x['consensus_nt']); print('model signs', x['model_out_sign_cells'])
for g in G + ['all']: print(' out->', g, fmt(x['output_by_target'][g]))
for g in G + ['all']: print(' in<-', g, fmt(x['input_by_source'][g]))
for g in G + ['all']: print('ALPN in<-', g, fmt(res['ALPN_all']['input_by_source'][g]))
print('ALLN balance', res['ALLN_input_balance_per_cell']); print('ALPN balance', res['ALPN_input_balance_per_cell'])
print('\nper type: cells | consensus | celltype pred (conf) | gt | model signs | out excfrac | out total')
for ty, r in sorted(res['types'].items(), key=lambda kv: -(kv[1]['output_by_target']['all']['exc'] + kv[1]['output_by_target']['all']['inh'])):
    o = r['output_by_target']['all']
    print(('*' if ty in FOCUS else ' '), ty, r['cells'], r['consensus_nt'], r['celltype_predicted_nt'],
          r['celltype_confidence_mean'] and round(r['celltype_confidence_mean'], 2), r['ground_truth'],
          r['model_out_sign_cells'], o['exc_fraction'] and round(o['exc_fraction'], 2), round(o['exc'] + o['inh']))
