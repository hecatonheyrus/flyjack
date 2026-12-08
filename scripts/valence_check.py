"""Gate 4 check: can a single cue-valence plastic site with a fixed decoder learn hand-class-specific actions?

Abstract simulation, not the brain model. Mirrors the doomfly rule's structure:
punishment after a lost hand changes the response to the LAST decision's cue
(KC eligibility is cue-only; the rule has no action or postsynaptic term), and
the change always pushes that cue toward the one action its readout is mapped
to. Result (seed 3, 200,000 hands): every cue converges to the same action,
so D = P(HIT|LOW) - P(HIT|HIGH) stays near zero for either mapping. Return can
still change (always-stand beats random), which is why D, not return, is the
primary measure.
"""
import random
R=random.Random(3)
def card(): return min(R.randint(1,13),10)
def val(h):
    t=sum(h); s=1 in h and t+10<=21
    return (t+10 if s else t), s
def klass(t,s):
    if not s and t<=11: return 'LOW'
    if not s and 17<=t<=20: return 'HIGH'
    return 'MID'
def hand(p):
    h=[card(),card()]; dh=[card(),card()]
    pt,_=val(h); dt,_=val(dh)
    if pt==21: return (0 if dt==21 else 1.5), None
    if dt==21: return -1, None
    last=None
    while True:
        t,s=val(h)
        if t>21: return -1,last
        if t==21: break
        last=klass(t,s)
        if R.random()<p[last]: h.append(card())
        else: break
    while val(dh)[0]<17: dh.append(card())
    d=val(dh)[0]
    return (1 if d>21 or t>d else 0 if t==d else -1), last
def run(A, mode, n=200000, lr=.002):
    p={'LOW':.5,'MID':.5,'HIGH':.5}; tot=0
    for i in range(n):
        r,last=hand(p)
        if i>=n-50000: tot+=r
        if last and r<0:
            if mode=='valence':   # cue-only: push toward fixed action A
                p[last]+= lr*((1 if A=='HIT' else 0)-p[last])
    return {k:round(v,2) for k,v in p.items()}, round(tot/50000*100,1)
for A in ['HIT','STAND']:
    p,ev=run(A,'valence'); print(f'punished cue -> {A:5s}: P(HIT) {p}  D={p["LOW"]-p["HIGH"]:+.2f}  return {ev}%')
p,ev=run('HIT','none'); print(f'no learning        : P(HIT) {p}  D={p["LOW"]-p["HIGH"]:+.2f}  return {ev}%')
