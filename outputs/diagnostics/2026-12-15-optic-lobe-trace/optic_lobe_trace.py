"""Diagnostic only: where optic-lobe activity stops on the way to the visual inputs of the KCs. Not a model change.

Base: doomfly bc0084f, v6 calibrated brain, APL->KC x1. Cholinergic ALLN->ALLN edges (16,465) set to 0 in memory,
as in 2026-12-14 calyx_visual_drive.py. Protocol: 2 s dark, 1 s cue (no recovery); weights frozen, learning off.
Cues: white, left_blue, right_blue.

Records, for the dark baseline second (1-2 s) and the cue second (2-3 s):
  1. spikes and active cells per cell type, for every type in superclasses ol_sensory, ol_intrinsic,
     visual_projection, visual_centrifugal, with hop distance from photoreceptors over excitatory edges;
  2. signs of photoreceptor output edges by target type (R1-R6 and R8);
  3. for each target VPN type onto KCs that stayed silent on 2026-12-14 (MeVP41, LoVP42, MeVP36, aMe26, aMe20,
     LoVP71), the input it received in the cue: per presynaptic type, efficacy x spikes (exc and inh), and that
     type's own spikes, so the silent link can be followed back.
No criterion is tested: this is a measurement.
"""
import json, time, collections, numpy as np, scipy.sparse as sp, pyarrow.feather as feather
from pathlib import Path
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations, ROOT
from doom_learning_v2.vision import frame_for

D = Path(__file__).resolve().parent; OUT = D / 'optic_lobe_trace.jsonl'
TARGETS = ['MeVP41', 'LoVP42', 'MeVP36', 'aMe26', 'aMe20', 'LoVP71']
b = calibrated_brain(); b.weights_frozen = True
a = annotations(b.ids)
nt = feather.read_table(ROOT / 'connectome_data/malecns_v1/neurotransmitters.feather').to_pandas().set_index('body').reindex(b.ids)
cons = nt.consensus_nt.fillna('').to_numpy()
t = a.type.fillna('').to_numpy(); sc = a.superclass.fillna('').to_numpy(); cl = a['class'].fillna('').to_numpy()
pre = np.repeat(np.arange(b.n, dtype=np.int32), np.diff(b.ptr))
alln = cl == 'ALLN'
cut = (alln & (cons == 'acetylcholine'))[pre] & alln[b.post]
b.weight[cut] = 0

src = np.unique(np.concatenate([b.retina, b.r8])); pos = b.weight > 0
A = sp.csr_matrix((np.ones(int(pos.sum()), np.int8), (pre[pos], b.post[pos])), shape=(b.n, b.n))
hop = np.full(b.n, -1); hop[src] = 0; front = np.zeros(b.n, bool); front[src] = True; h = 0
while front.any() and h < 10:
    h += 1; nxt = (A.T @ front.astype(np.int8)) > 0; nxt &= hop < 0; hop[nxt] = h; front = nxt
del A

# 2. photoreceptor output signs by target type
pr_signs = {}
for name, cells in [('R1-R6', b.retina), ('R8', b.r8)]:
    m = np.isin(pre, cells); c = collections.defaultdict(lambda: [0., 0.])
    for tt, w in zip(t[b.post[m]], b.weight[m]): c[tt][0 if w > 0 else 1] += abs(float(w))
    pr_signs[name] = {k: {'exc': round(v[0], 1), 'inh': round(v[1], 1)} for k, v in sorted(c.items(), key=lambda kv: -sum(kv[1]))[:15]}
    pr_signs[name + '_transmitter'] = collections.Counter(cons[cells]).most_common()
(D / 'photoreceptor_signs.json').write_text(json.dumps(pr_signs, indent=1) + '\n')
for k, v in pr_signs.items(): print(k, v if 'transmitter' in k else list(v.items())[:8], flush=True)

opt = np.isin(sc, ['ol_sensory', 'ol_intrinsic', 'visual_projection', 'visual_centrifugal'])
otypes = sorted(set(t[opt]) - {''})
tcells = {ty: np.flatnonzero(opt & (t == ty)) for ty in otypes}
tgt = np.flatnonzero(np.isin(t, TARGETS))
tin = np.isin(b.post, tgt); tin_pre, tin_post, tin_w = pre[tin], b.post[tin], b.weight[tin].astype(np.float64)
del pre
dark = frame_for('black')
for cue in ['white', 'left_blue', 'right_blue']:
    b.reset(); fr = frame_for(cue); st = time.perf_counter()
    base = np.zeros(b.n, np.int64); cc = np.zeros(b.n, np.int64)
    for s in range(300):
        c, _ = b.rgb_step(fr if 200 <= s < 300 else dark, 10, learning=False); c = np.asarray(c)
        if 100 <= s < 200: base += c
        elif s >= 200: cc += c
    types = {ty: {'cells': len(ix), 'hop_min': int(hop[ix].min()), 'dark': int(base[ix].sum()), 'cue': int(cc[ix].sum()),
                  'active_cue': int((cc[ix] > 0).sum())} for ty, ix in tcells.items()}
    tin_rec = {}
    for ty in TARGETS:
        m = np.isin(tin_post, np.flatnonzero(t == ty)); agg = collections.defaultdict(lambda: [0., 0., 0., set()])
        for p, w in zip(tin_pre[m], tin_w[m]):
            r = agg[t[p] or f'untyped:{sc[p]}']; d = w * cc[p]
            r[0 if w > 0 else 1] += d; r[2] += w; r[3].add(int(p))
        tin_rec[ty] = {'cells': int((t == ty).sum()), 'cue_spikes': int(cc[t == ty].sum()), 'inputs': {
            k: {'exc_drive': round(v[0], 1), 'inh_drive': round(v[1], 1), 'efficacy': round(v[2], 2), 'pre_cells': len(v[3]),
                'pre_spikes_cue': int(cc[list(v[3])].sum()), 'pre_hop_min': int(hop[list(v[3])].min())}
            for k, v in sorted(agg.items(), key=lambda kv: -abs(kv[1][2]))[:20]}}
    r = {'cue_label': cue, 'types': types, 'target_inputs': tin_rec, 'wall': time.perf_counter() - st}
    with open(OUT, 'a') as f: f.write(json.dumps(r) + '\n')
    byhop = collections.defaultdict(lambda: [0, 0, 0])
    for ty, v in types.items(): x = byhop[v['hop_min']]; x[0] += 1; x[1] += v['cue'] > 0; x[2] += v['cue']
    print(f'\n{cue} wall {r["wall"]:.0f}s; by hop: [types, types active, cue spikes]', dict(sorted(byhop.items())), flush=True)
    for ty in TARGETS:
        x = tin_rec[ty]; top = list(x['inputs'].items())[:6]
        print(' ', ty, 'spikes', x['cue_spikes'], '| top inputs (efficacy, pre spikes, drive):',
              [(k, v['efficacy'], v['pre_spikes_cue'], v['exc_drive'] - v['inh_drive']) for k, v in top], flush=True)
