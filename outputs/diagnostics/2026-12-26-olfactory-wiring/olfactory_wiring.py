"""Read-only wiring check, no simulation: could odour cues replace the visual cues that fail the vision gate?

Base: doomfly v6 calibrated brain. Measures, for the olfactory receptor neurons (ORNs; class 'olfactory',
not 'ORN', in MaleCNS v1.0):
  - how much excitatory efficacy they put onto the projection neurons (ALPNs), the antennal-lobe local
    neurons (ALLNs, the cells whose cholinergic LN -> LN loop carries the runaway) and the KCs;
  - per glomerulus (= ORN type), the KC input attributable to it in two steps: for each ALPN, the share of
    its excitatory input coming from that glomerulus, times that ALPN's efficacy onto each KC;
  - whether different glomeruli address different KCs, as Jaccard overlap of their top-200 KCs by
    attributable drive. Gate 1 asks for < 0.5 between the two cues, measured on real activity; this is a
    wiring proxy for it, not the gate.
Thresholds from the engine constants, as in 2026-12-14: 0.158 mV per unit efficacy for one spike, 7 mV to
threshold, so 44.3 units reach threshold in one synchronous volley. Efficacies are the model's uniform rule.
Run from ~/doomfly with PYTHONPATH=$PWD.
"""
import collections, numpy as np, scipy.sparse as sp
from doom_learning_v6.calibration import calibrated_brain
from doom_learning.common import annotations

b = calibrated_brain(); a = annotations(b.ids)
t = a.type.fillna('').astype(str).to_numpy(); cl = a['class'].fillna('').astype(str).to_numpy()
n = b.n
E_ = sp.csr_matrix((np.maximum(b.weight, 0).astype(np.float32), b.post, b.ptr), shape=(n, n))
orn = np.flatnonzero(cl == 'olfactory'); alpn = np.flatnonzero(cl == 'ALPN')
kc = b.circuit['kc']; alln = np.flatnonzero(cl == 'ALLN')
print(f'ORN {len(orn)} cells in {len(set(t[orn]))} glomeruli; ALPN {len(alpn)}; ALLN {len(alln)}; KC {len(kc)}')
print('ORN excitatory efficacy onto: ALPN %.0f | ALLN %.0f | KC %.0f (direct)'
      % (E_[orn][:, alpn].sum(), E_[orn][:, alln].sum(), E_[orn][:, kc].sum()))
print('for comparison, all visual cells onto KC: 2937 (2026-12-14)')

PSP = 0.158; GAP = 7.0; VOLLEY = GAP / PSP
tot_in = np.asarray(E_[:, alpn].sum(0)).ravel(); tot_in[tot_in == 0] = 1
K = E_[alpn][:, kc].toarray()
glom = collections.defaultdict(list)
for i in orn: glom[t[i]].append(i)
rows = {g: (np.asarray(E_[ix][:, alpn].sum(0)).ravel() / tot_in) @ K for g, ix in glom.items()}
big = sorted(rows, key=lambda g: -rows[g].sum())
print(f'\none-volley threshold {VOLLEY:.0f} units. Top glomeruli by attributable KC drive:')
print(f'{"glomerulus":14s}{"ORNs":>5s}{"KC units":>10s}{"KCs>=thr":>9s}{"median KC":>10s}{"max KC":>8s}')
for g in big[:12]:
    r = rows[g]
    print(f'{g:14s}{len(glom[g]):5d}{r.sum():10.0f}{int((r >= VOLLEY).sum()):9d}{np.median(r):10.2f}{r.max():8.1f}')
print('\nJaccard overlap of the top-200 KCs by attributable drive (wiring proxy for gate 1):')
top = {g: set(np.argsort(-rows[g])[:200].tolist()) for g in big[:6]}
for i, g1 in enumerate(big[:6]):
    for g2 in big[i + 1:6]:
        print(f'  {g1:12s} vs {g2:12s} J={len(top[g1] & top[g2]) / len(top[g1] | top[g2]):.2f}')
tot = sum(rows.values())
print(f'\nall glomeruli together: median KC {np.median(tot):.1f} units, '
      f'KCs >= threshold {int((tot >= VOLLEY).sum())} of {len(kc)} ({100 * (tot >= VOLLEY).mean():.1f}%)')
print('median KC excitatory input from ALPNs overall: 36.9 units (KCg-m, 2026-12-14); '
      'median KC needs ALPNs at about 38 Hz to reach threshold')
