"""Brain adapters. The experiment talks only to this interface.

DoomflyBrain wraps the doomfly v6 calibrated full-graph model (all 166,700
neurons and 25,582,938 edges of MaleCNS v1.0, unmodified). MockBrain is a
small deterministic stand-in used ONLY by software tests: its results say
nothing about flies and the runner refuses to label them otherwise.
"""
import os
import sys
from pathlib import Path

import numpy as np

DOOMFLY = Path(os.environ.get('DOOMFLY_REPO', Path.home() / 'doomfly'))


class DoomflyBrain:
    kind = 'doomfly-v6-calibrated'

    def __init__(self, eta=.001):
        sys.path.insert(0, str(DOOMFLY))
        from doom_learning_v6.calibration import calibrated_brain
        self.b = calibrated_brain(eta=eta)
        self.n = self.b.n
        self.ids = self.b.ids
        self.dan = self.b.circuit['dan']

    def present(self, frame, ms, *, learning, stimulation=None):
        counts, _ = self.b.rgb_step(frame, ms, learning=learning, stimulation=stimulation)
        return counts

    @property
    def frozen(self):
        return self.b.weights_frozen

    @frozen.setter
    def frozen(self, value):
        self.b.weights_frozen = bool(value)

    def reset(self, keep_memory):
        self.b.reset(keep_memory=keep_memory)

    def memory(self):
        return self.b.memory()

    def index_of(self, body_ids):
        lookup = {int(x): i for i, x in enumerate(self.ids)}
        return np.asarray([lookup[int(x)] for x in body_ids], dtype=np.int32)

    def checkpoint(self, path):
        self.b.checkpoint(path)

    def labels(self):
        """Per-neuron name, cell type, MaleCNS class and Hoeller et al. 2026 group, aligned with
        self.ids (loaded once; labels only, never used by the model)."""
        if getattr(self, '_labels', None) is None:
            import pyarrow.feather as feather
            from .naming import paper_group
            a = feather.read_table(DOOMFLY / 'connectome_data/malecns_v1/annotations.feather',
                                   columns=['bodyId', 'type', 'instance', 'superclass', 'class']).to_pandas()
            a = a.drop_duplicates('bodyId').set_index('bodyId').reindex(np.asarray(self.ids, dtype=np.int64))
            col = lambda c: a[c].where(a[c].notna(), '').astype(str).tolist()
            sc = col('superclass')
            self._labels = {'name': col('instance'), 'type': col('type'), 'class': col('class'),
                            'group': [paper_group(x) for x in sc], 'superclass': sc}
        return self._labels


class MockBrain:
    """Software-test stand-in. Two readout cells; a plastic bias moved by punishment."""
    kind = 'mock-not-a-brain'

    def __init__(self, seed=0):
        self.rng = np.random.default_rng(seed)
        self.n = 4
        self.ids = np.asarray([1, 2, 3, 4])
        self.dan = np.asarray([3], dtype=np.int32)
        self.frozen = False
        self.bias = {}
        self.last_cue = None
        self.last_action_cell = None

    def present(self, frame, ms, *, learning, stimulation=None):
        cue = (int(frame[..., 2].sum()), int(frame[:, :frame.shape[1] // 2, 2].sum()))
        if frame.any():
            self.last_cue = cue
        c = np.zeros(self.n, dtype=np.int32)
        b = self.bias.get(cue, 0.)
        c[0] = self.rng.poisson(ms / 100 * np.exp(b))
        c[1] = self.rng.poisson(ms / 100 * np.exp(-b))
        punished = stimulation is not None
        if frame.any() and not punished:
            self.last_action_cell = 0 if c[0] > c[1] else 1
        if punished and learning and not self.frozen and self.last_cue is not None and self.last_action_cell is not None:
            sign = -1 if self.last_action_cell == 0 else 1
            self.bias[self.last_cue] = self.bias.get(self.last_cue, 0.) + .05 * sign * ms / 200
        return c

    def reset(self, keep_memory):
        if not keep_memory:
            self.bias = {}

    def memory(self):
        return {'mock_bias': {str(k): v for k, v in self.bias.items()}}

    def index_of(self, body_ids):
        return np.asarray([int(x) - 1 for x in body_ids], dtype=np.int32)

    def checkpoint(self, path):
        pass

    def labels(self):
        return {'name': ['mock-HIT', 'mock-STAND', 'mock-DAN', 'mock-other'], 'type': ['mock'] * 4,
                'class': ['', '', 'DAN', ''], 'group': ['mock (not a neuron)'] * 4, 'superclass': [''] * 4}
