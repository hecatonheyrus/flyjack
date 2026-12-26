"""Gate 4 candidates: can an action-dependent plastic rule learn hand-class-specific actions?

Abstract simulation, not the brain model. Extends scripts/valence_check.py with the two rule forms named
in docs/PROTOCOL.md gate 4. Hand generator, credit assignment (last decision of a lost hand only),
hand count and measure D = p[LOW] - p[HIGH] are unchanged. Rules and predictions: operant_rules-prereg.md.

Modes: none | valence (v6) | conjunctive | twocomp | twocomp_noaction.
Choice is stochastic (p = probability of HIT), as in valence_check.py; the real decoder is deterministic.
"""
import math, random, statistics, sys

def make(seed):
    R = random.Random(seed)
    def card(): return min(R.randint(1, 13), 10)
    def val(h):
        t = sum(h); s = 1 in h and t + 10 <= 21
        return (t + 10 if s else t), s
    def klass(t, s):
        if not s and t <= 11: return 'LOW'
        if not s and 17 <= t <= 20: return 'HIGH'
        return 'MID'
    def hand(pfun):
        h = [card(), card()]; dh = [card(), card()]
        pt, _ = val(h); dt, _ = val(dh)
        if pt == 21: return (0 if dt == 21 else 1.5), None, None
        if dt == 21: return -1, None, None
        last = lasta = None
        while True:
            t, s = val(h)
            if t > 21: return -1, last, lasta
            if t == 21: break
            last = klass(t, s)
            if R.random() < pfun(last): lasta = 'HIT'; h.append(card())
            else: lasta = 'STAND'; break
        while val(dh)[0] < 17: dh.append(card())
        d = val(dh)[0]
        return (1 if d > 21 or t > d else 0 if t == d else -1), last, lasta
    return R, hand

CUES = ('LOW', 'MID', 'HIGH')

def run(mode, seed, A='HIT', n=200000, lr=.002, beta=4.):
    R, hand = make(seed)
    p = {k: .5 for k in CUES}                       # valence / conjunctive: P(HIT) per cue
    w = {k: {'HIT': 1., 'STAND': 1.} for k in CUES}  # twocomp: compartment weights
    def pfun(c):
        if mode.startswith('twocomp'):
            return 1 / (1 + math.exp(-beta * (w[c]['HIT'] - w[c]['STAND'])))
        return p[c]
    tot = 0
    for i in range(n):
        r, last, lasta = hand(pfun)
        if i >= n - 50000: tot += r
        if last is None or r >= 0 or mode == 'none': continue
        if mode == 'valence':            # cue-only: push toward the fixed action A
            p[last] += lr * ((1 if A == 'HIT' else 0) - p[last])
        elif mode == 'conjunctive':      # cue x action: push away from the action taken
            p[last] += lr * ((0 if lasta == 'HIT' else 1) - p[last])
        elif mode == 'twocomp':          # depress the taken action's compartment
            w[last][lasta] *= (1 - lr)
        elif mode == 'twocomp_noaction': # control: depress both, not action-contingent
            for a in ('HIT', 'STAND'): w[last][a] *= (1 - lr)
    pol = {c: pfun(c) for c in CUES}
    return pol, pol['LOW'] - pol['HIGH'], tot / 50000 * 100

SEEDS = [3, 4, 5, 6, 7]
print(f'{"mode":17s} {"D mean":>7s} {"D per seed":>34s}  P(HIT) LOW/MID/HIGH (seed 3)   return%')
for mode in ['none', 'valence', 'conjunctive', 'twocomp', 'twocomp_noaction']:
    out = [run(mode, s) for s in SEEDS]
    Ds = [d for _, d, _ in out]; rets = [r for _, _, r in out]
    pol = out[0][0]
    print(f'{mode:17s} {statistics.fmean(Ds):+7.2f} {" ".join(f"{d:+6.2f}" for d in Ds)}  '
          f'{pol["LOW"]:.2f} {pol["MID"]:.2f} {pol["HIGH"]:.2f}   {statistics.fmean(rets):+6.1f}')
print('\nvalence with the opposite mapping (punished cue -> STAND):')
out = [run('valence', s, A='STAND') for s in SEEDS]
print(f'  D mean {statistics.fmean([d for _, d, _ in out]):+.2f}  return {statistics.fmean([r for _, _, r in out]):+.1f}%')
