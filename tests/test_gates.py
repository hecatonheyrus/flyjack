import numpy as np
from flyjack.gates import vision_gate

CUES = {'LOW': 'left_blue', 'MID': 'white', 'HIGH': 'right_blue'}


def row(cue, frac, base=100, rec=100):
    return {'cue': cue, 'active_fraction': frac, 'kc_spikes': {'baseline': base, 'cue': 1, 'recovery_last_second': rec}}


def sets(a, b, n=1000):
    x = np.zeros(n, bool); y = np.zeros(n, bool); x[a] = True; y[b] = True
    return {'left_blue': x, 'right_blue': y}


def test_sparse_distinct_recovering_cues_pass():
    r = [row('left_blue', .05), row('right_blue', .05)]
    assert vision_gate(r, sets(slice(0, 50), slice(40, 90)), CUES)['passed']


def test_silent_kcs_fail():  # doomfly v1-v5 outcome
    r = [row('left_blue', 0.), row('right_blue', 0.)]
    g = vision_gate(r, sets(slice(0, 0), slice(0, 0)), CUES)
    assert not g['passed'] and not g['checks']['V1_LOW_responds']


def test_runaway_recovery_fails():  # doomfly v6 outcome
    r = [row('left_blue', .05, base=0, rec=8950), row('right_blue', .05, base=0, rec=8935)]
    g = vision_gate(r, sets(slice(0, 50), slice(60, 110)), CUES)
    assert not g['passed'] and not g['checks']['V4_LOW_recovers']


def test_overlapping_codes_fail():
    r = [row('left_blue', .05), row('right_blue', .05)]
    assert not vision_gate(r, sets(slice(0, 50), slice(5, 55)), CUES)['checks']['V3_LOW_HIGH_distinct']
