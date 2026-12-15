"""Diagnostic only, reads wiring, runs no simulation: visual drive into the Kenyon cells (KCs).

Base: doomfly bc0084f, v6 calibrated brain, APL->KC unchanged (x1). Read only.
Engine (doom/engine.py): LIF, rest -52 mV, threshold -45 mV (7 mV gap), tau_v 20 ms, tau_g 5 ms,
efficacy w adds w to g; the single-spike PSP peak per unit efficacy is computed here from those constants.

Groups of presynaptic cells onto KCs:
  ALPN     class ALPN (olfactory projection neurons)
  visual   superclass visual_projection, visual_centrifugal, ol_intrinsic or ol_sensory
  KC       other KCs
  DAN      class DAN; DPM, APL and others by type
Records, per KC type: cells; per-cell excitatory input by group (median, q90); share of cells with any
visual input; the number of visual input spikes that must coincide to reach threshold if every
visual presynaptic cell fired once together (sum of PSPs, an upper bound on single-volley drive);
hop distance from photoreceptors (R1-R6 and mapped R8) over excitatory edges.
Per visual presynaptic type onto KCs: cells, efficacy by KC type, hops from photoreceptors.
Writes calyx_visual_wiring.json next to this script.
"""
import json, math, collections, numpy as np, scipy.sparse as sp
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations

OUT = Path(__file__).resolve().parent / 'calyx_visual_wiring.json'
dt = .1; av = math.exp(-dt / 20); ag = math.exp(-dt / 5); coup = (av - ag) / 3
u = 0.; g = 1.; peak = 0.
for _ in range(2000): u = u * av + g * coup; g *= ag; peak = max(peak, u)
PSP = peak  # mV per unit efficacy, one spike
GAP = 7.0

b = calibrated_brain(); a = annotations(b.ids)
t = a.type.fillna('').to_numpy(); sc = a.superclass.fillna('').to_numpy(); cl = a['class'].fillna('').to_numpy()
pre_all = np.repeat(np.arange(b.n, dtype=np.int32), np.diff(b.ptr))
kc = b.circuit['kc']; iskc = np.zeros(b.n, bool); iskc[kc] = True

src = np.unique(np.concatenate([b.retina, b.r8])); pos = b.weight > 0
A = sp.csr_matrix((np.ones(int(pos.sum()), np.int8), (pre_all[pos], b.post[pos])), shape=(b.n, b.n))
hop = np.full(b.n, -1); hop[src] = 0; front = np.zeros(b.n, bool); front[src] = True; h = 0
while front.any() and h < 10:
    h += 1; nxt = (A.T @ front.astype(np.int8)) > 0; nxt &= hop < 0; hop[nxt] = h; front = nxt
del A

m = iskc[b.post]; pre = pre_all[m]; post = b.post[m]; w = b.weight[m].astype(np.float64); del pre_all
visual = np.isin(sc, ['visual_projection', 'visual_centrifugal', 'ol_intrinsic', 'ol_sensory'])
grp = np.full(b.n, 'other', dtype='U8')
grp[visual] = 'visual'; grp[cl == 'ALPN'] = 'ALPN'; grp[iskc] = 'KC'; grp[cl == 'DAN'] = 'DAN'
grp[t == 'APL'] = 'APL'; grp[t == 'DPM'] = 'DPM'
G = ['ALPN', 'visual', 'KC', 'DAN', 'DPM', 'APL', 'other']

def q(x): return {k: float(v) for k, v in zip(['q10', 'q50', 'q90', 'max'], np.quantile(x, [.1, .5, .9, 1]))} if len(x) else None

res = {'base': 'doomfly bc0084f v6 calibrated brain, APL x1; read only', 'psp_mV_per_unit_efficacy': PSP,
       'threshold_gap_mV': GAP, 'efficacy_for_threshold_one_volley': GAP / PSP,
       'photoreceptor_sources': {'R1-R6': int(len(b.retina)), 'R8_mapped': int(len(b.r8))},
       'kc_hops_from_photoreceptors': {str(k): v for k, v in sorted(collections.Counter(hop[kc].tolist()).items())}}
tot = {}
for gname in G:
    s = grp[pre] == gname
    tot[gname] = {'exc': float(w[s & (w > 0)].sum()), 'inh': float(-w[s & (w < 0)].sum())}
res['kc_input_totals_by_group'] = tot

per = {}
for kt in sorted(set(t[kc])):
    cells = np.flatnonzero(iskc & (t == kt)); ci = {c: k for k, c in enumerate(cells)}
    sel = np.isin(post, cells); r = {'cells': len(cells), 'hops': {str(k): v for k, v in sorted(collections.Counter(hop[cells].tolist()).items())}}
    idx = np.array([ci[p] for p in post[sel]]); gg = grp[pre[sel]]; ww = w[sel]
    for gname in G:
        x = np.bincount(idx[(gg == gname) & (ww > 0)], ww[(gg == gname) & (ww > 0)], len(cells))
        r[f'exc_{gname}_per_cell'] = q(x)
    vis = np.bincount(idx[(gg == 'visual') & (ww > 0)], ww[(gg == 'visual') & (ww > 0)], len(cells))
    r['cells_with_visual_input'] = int((vis > 0).sum())
    r['cells_visual_volley_reaches_threshold'] = int((vis * PSP >= GAP).sum())
    alpn = np.bincount(idx[(gg == 'ALPN') & (ww > 0)], ww[(gg == 'ALPN') & (ww > 0)], len(cells))
    r['cells_ALPN_volley_reaches_threshold'] = int((alpn * PSP >= GAP).sum())
    per[kt] = r
res['per_kc_type'] = per

vt = {}
for p, x, pc in zip(pre, w, post):
    if grp[p] != 'visual': continue
    d = vt.setdefault(t[p] or f'untyped:{sc[p]}', {'superclass': sc[p], 'cells': set(), 'efficacy': 0., 'by_kc_type': collections.Counter(), 'hops': set(), 'max_edge': 0.})
    d['cells'].add(int(p)); d['efficacy'] += x; d['by_kc_type'][t[pc]] += x; d['hops'].add(int(hop[p])); d['max_edge'] = max(d['max_edge'], x)
res['visual_types_onto_kc'] = {k: {'superclass': d['superclass'], 'cells': len(d['cells']), 'efficacy': round(d['efficacy'], 2),
                                   'max_edge': round(d['max_edge'], 3), 'hops_from_photoreceptors': sorted(d['hops']),
                                   'by_kc_type': {kk: round(vv, 2) for kk, vv in d['by_kc_type'].most_common()}}
                               for k, d in sorted(vt.items(), key=lambda kv: -kv[1]['efficacy'])}
OUT.write_text(json.dumps(res, indent=1) + '\n')

print(f'PSP per unit efficacy {PSP:.4f} mV; one-volley efficacy to threshold {GAP / PSP:.1f}')
print('KC hops', res['kc_hops_from_photoreceptors'])
print('KC input totals', {k: (round(v['exc']), round(v['inh'])) for k, v in tot.items()})
print('\ntype cells | median exc per cell: ALPN visual KC DAN DPM | median inh APL | cells w/ visual | visual volley>=thr | ALPN volley>=thr')
for kt, r in sorted(per.items(), key=lambda kv: -kv[1]['cells']):
    f = lambda k: round(r[k]['q50'], 1) if r[k] else None
    print(kt, r['cells'], f('exc_ALPN_per_cell'), f('exc_visual_per_cell'), f('exc_KC_per_cell'), f('exc_DAN_per_cell'), f('exc_DPM_per_cell'),
          '| vis q90', r['exc_visual_per_cell'] and round(r['exc_visual_per_cell']['q90'], 1), 'max', r['exc_visual_per_cell'] and round(r['exc_visual_per_cell']['max'], 1),
          '|', r['cells_with_visual_input'], r['cells_visual_volley_reaches_threshold'], r['cells_ALPN_volley_reaches_threshold'])
print('\nvisual types onto KCs (top 20)')
for k, d in list(res['visual_types_onto_kc'].items())[:20]: print(' ', k, d['superclass'], d['cells'], d['efficacy'], 'max edge', d['max_edge'], 'hops', d['hops_from_photoreceptors'], dict(list(d['by_kc_type'].items())[:3]))

# Steady state: every presynaptic cell of the group fires Poisson-like at rate f (Hz); mean depolarization =
# efficacy x f x kernel area. Rate needed for the mean to reach threshold, per KC type (median and max cell).
u = 0.; g = 1.; area = 0.
for _ in range(20000): u = u * av + g * coup; g *= ag; area += u * dt  # mV*ms per unit efficacy per spike
res['psp_area_mV_ms_per_unit_efficacy'] = area
need = {}
for kt in ['KCg-d', 'KCab-p', 'KCg-m', 'KCab-s']:
    r = per[kt]; need[kt] = {}
    for gname in ['visual', 'ALPN']:
        x = r[f'exc_{gname}_per_cell']
        need[kt][gname] = {k: (GAP / (x[k] * area / 1000.) if x[k] > 0 else None) for k in ['q50', 'max']}
res['presynaptic_rate_hz_for_mean_threshold'] = need
OUT.write_text(json.dumps(res, indent=1) + '\n')
print(f'\nkernel area {area:.3f} mV*ms per unit efficacy per spike')
print('presynaptic rate (Hz, all inputs of the group) for mean depolarization to reach threshold, median / max cell')
for kt, d in need.items(): print(' ', kt, {g_: {k: v and round(v) for k, v in x.items()} for g_, x in d.items()})
