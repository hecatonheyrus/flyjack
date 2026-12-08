"""Fixed neuron-to-action decoder. Chosen before training; never changed during a run.

Two readout populations, HIT and STAND, are named by body ID in the run
config. During the decision window the spikes of each population are
summed; HIT wins if it has strictly more spikes. A tie is recorded as
'no response' and played as STAND (the table's default when the player does
nothing). No game state, reward or card information enters this function.
"""
import numpy as np


class FixedDecoder:
    def __init__(self, hit_ids, stand_ids, index_of):
        if set(map(int, hit_ids)) & set(map(int, stand_ids)):
            raise ValueError('HIT and STAND populations must not overlap')
        self.hit_ids = [int(x) for x in hit_ids]
        self.stand_ids = [int(x) for x in stand_ids]
        self.hit = index_of(self.hit_ids)
        self.stand = index_of(self.stand_ids)

    def decide(self, counts):
        h = int(np.asarray(counts)[self.hit].sum())
        s = int(np.asarray(counts)[self.stand].sum())
        if h > s:
            action, tie = 'HIT', False
        else:
            action, tie = 'STAND', h == s
        return action, {'hit_spikes': h, 'stand_spikes': s, 'tie': tie}

    def describe(self):
        return {'hit_body_ids': self.hit_ids, 'stand_body_ids': self.stand_ids,
                'rule': 'HIT iff summed HIT spikes > summed STAND spikes in the decision window; tie = no response, played as STAND'}
