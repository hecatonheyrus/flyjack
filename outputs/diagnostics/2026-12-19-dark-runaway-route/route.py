"""Exploratory, read-only: which cell groups are on before and at the v7 dark runaway (saved d=0 spikes, medulla-dark runs).
Usage: cd ~/doomfly && .venv-neural/bin/python <this file>   (needs PYTHONPATH=~/doomfly)"""
import json, numpy as np, pyarrow.feather as feather
from doom_learning.common import annotations, ROOT
F = ROOT / 'outputs/doom-learning/physiology-v7'
ids = np.load(F / 'darkstate/ids.npy'); a = annotations(ids)
nt = feather.read_table(ROOT / 'connectome_data/malecns_v1/neurotransmitters.feather').to_pandas().set_index('body').reindex(ids).consensus_nt.fillna('').to_numpy()
t, sc, cl = (a[c].fillna('').to_numpy().astype(str) for c in ('type', 'superclass', 'class')); al = cl == 'ALLN'; sw = np.char.startswith
G = {'ALLN_ach': al & (nt == 'acetylcholine'), 'ALLN_gaba': al & (nt == 'gaba'), 'ALPN': cl == 'ALPN', 'LH': sw(t, 'LH'), 'CX': cl == 'CX',
     'DNg33': t == 'DNg33', 'VNC': sw(sc, 'vnc_') | sw(sc, 'ascending'), 'KC': sw(t, 'KC')}
for l in open(F / 'medulla-dark/runs.jsonl'):
    r = json.loads(l); x = np.load(F / f"medulla-dark/cur{r['current']:g}-seed{r['seed']:02d}.npz")['spikes']
    if r['current'] == 0: print(json.dumps({'current': 0, 'seed': r['seed'], 'per_s_after_0.5s': {k: float(x[m][:, 50:].sum() / 2.5) for k, m in G.items()}})); continue
    j = int(np.flatnonzero(np.convolve(x.sum(0).astype(float), np.ones(3) / 3, 'same')[10:] > 7000)[0]) + 10
    pre = {k: float(x[m][:, 10:j - 15].sum() / (j - 25) * 100) if j > 40 else None for k, m in G.items()}
    print(json.dumps({'current': 12, 'seed': r['seed'], 'jump_ms': j * 10, 'per_s_before': pre, 'bins_-60_to_+30ms': {k: x[m][:, j - 6:j + 4].sum(0).tolist() for k, m in G.items()}}))
