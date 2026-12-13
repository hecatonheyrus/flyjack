"""Read apl_sweep.jsonl against criteria fixed before the data (written 2026-12-12, before the sweep finished).

Per run (thresholds from flyjack/gates.py):
  sparse   (V2): active KC fraction during the cue <= 15%
  recovers (V4): KC spikes in the last recovery second <= 2 x baseline + 50
  responds (V1): active KC fraction during the cue >= 0.5%
  network:      all-neuron spikes in the last recovery second <= 1.5 x the dark
                baseline second (1-2 s); catches a runaway outside the KCs.
Per APL strength:
  contained:  every cue is sparse, recovers and passes the network check
  not silenced: right_blue, the one cue that responded during the cue under v6, still responds
Robust containment: contained and not silenced at >= 2 adjacent strengths of 1.5, 2, 3, 5.
"""
import json, sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name('apl_sweep.jsonl'))
rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
factors = sorted({r['apl_factor'] for r in rows})
summary = {}
print('factor cue          activeKC   frac   cue_spk  base  rec_last  net_base  net_last  S R V N')
for f in factors:
    rs = [r for r in rows if r['apl_factor'] == f]
    ok = True
    for r in rs:
        net_base = sum(r['all_per_100ms'][10:20]); net_last = sum(r['all_per_100ms'][50:60])
        r['S'] = r['fraction'] <= 0.15
        r['R'] = r['recovery_last_second'] <= 2 * r['baseline'] + 50
        r['V'] = r['fraction'] >= 0.005
        r['N'] = net_last <= 1.5 * net_base
        ok &= r['S'] and r['R'] and r['N']
        print(f"{f:<6} {r['cue']:<12} {r['active_kc']:>8} {r['fraction']:>6.2%} {r['cue_window']:>8} {r['baseline']:>5}"
              f" {r['recovery_last_second']:>9} {net_base:>9} {net_last:>9}  {'S' if r['S'] else '.'} "
              f"{'R' if r['R'] else '.'} {'V' if r['V'] else '.'} {'N' if r['N'] else '.'}")
    rb = [r for r in rs if r['cue'] == 'right_blue']
    summary[f] = {'cues': len(rs), 'contained': bool(ok) and len(rs) == 8,
                  'right_blue_responds': bool(rb and rb[0]['V']),
                  'responding_cues': [r['cue'] for r in rs if r['V']]}
print(json.dumps(summary, indent=1))
good = [summary[f]['contained'] and summary[f]['right_blue_responds'] for f in factors]
robust = any(a and b for a, b in zip(good, good[1:])) and factors == [1.5, 2, 3, 5]
print('robust containment:', robust)
