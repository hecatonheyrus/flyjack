"""Reduced blackjack choice experiment: training phase, frozen evaluation, control arms.

Arms (all play the same seeded shoes):
  naive     no training; evaluation only (the untrained brain's own policy)
  plastic   training with punishment after losing hands; plasticity on
  frozen    identical training procedure and punishment; plasticity off
  shuffled  plasticity on; punishment schedule = the plastic arm's own
            hand-by-hand punishment flags, permuted with a fixed seed, so the
            dose matches exactly but is decoupled from what the fly did
  reset     plastic training, then learned efficacies erased before evaluation

Evaluation always runs with learning off, weights frozen and no punishment,
on held-out seeds that no arm trained on.

Learning is claimed only by the pre-registered analysis (flyjack.analysis),
never by this runner. Without passed doomfly gates the runner refuses to
start unless --diagnostic is given, and diagnostic outputs say so.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np

from . import cues
from .decoder import FixedDecoder
from .table import Table, provenance as bridge_provenance

ROOT = Path(__file__).resolve().parents[1]
ARMS = ('naive', 'plastic', 'frozen', 'shuffled', 'reset')


def git_state(path):
    try:
        commit = subprocess.run(['git', '-C', str(path), 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(['git', '-C', str(path), 'status', '--porcelain'], capture_output=True, text=True, check=True).stdout.strip()
        return {'commit': commit, 'uncommitted_changes': bool(dirty)}
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {'commit': None, 'uncommitted_changes': None}


def check_gates(config, diagnostic):
    path = config.get('gate_file')
    status = json.loads(Path(path).read_text()) if path and Path(path).exists() else {}
    passed = all(bool(status.get(k)) for k in ('vision_gate', 'conditioning_gate', 'operant_gate'))
    if not passed and not diagnostic:
        raise SystemExit('Doomfly vision, conditioning and operant-capacity gates have not all passed. '
                         'Training results would be uninterpretable. Use --diagnostic to run a labelled pipeline check.')
    return {'gate_file': path, 'gate_status': status, 'gates_passed': passed}


class Runner:
    def __init__(self, brain, decoder, config, out):
        self.brain, self.decoder, self.c, self.out = brain, decoder, config, Path(out)
        self.frames = {k: cues.frame_for(v) for k, v in config['cues'].items()}
        self.blank = cues.frame_for(cues.BLANK)
        self.log = open(self.out / 'events.jsonl', 'a')
        # Inspection only, off by default: when set to an int N, each decision also records the
        # decoder neurons and the N most active neurons, and saves the full spike vector.
        # Read after the decoder has decided; it never feeds back into the brain or the game.
        self.neuron_detail = None

    def neuron_snapshot(self, counts, name):
        counts = np.asarray(counts)
        lab = self.brain.labels()
        cell = lambda i: {'body_id': int(self.brain.ids[i]), 'name': lab['name'][i], 'type': lab['type'][i],
                          'class': lab['class'][i], 'group': lab['group'][i],
                          'superclass': lab['superclass'][i], 'spikes': int(counts[i])}
        top = [i for i in np.argsort(counts, kind='stable')[::-1][:self.neuron_detail] if counts[i] > 0]
        path = self.out / 'neurons' / f'{name}.npy'
        path.parent.mkdir(exist_ok=True)
        np.save(path, counts.astype(np.uint16))
        return {'total_spikes': int(counts.sum()), 'active_neurons': int((counts > 0).sum()),
                'hit_cells': [cell(i) for i in self.decoder.hit], 'stand_cells': [cell(i) for i in self.decoder.stand],
                'dan_spikes': int(counts[self.brain.dan].sum()), 'top': [cell(i) for i in top],
                'counts_file': str(path.relative_to(self.out))}

    def emit(self, **row):
        self.log.write(json.dumps(row) + '\n')
        self.log.flush()

    def play_hand(self, table, *, arm, phase, hand, learning, punish_rule):
        """punish_rule(result, had_decision) -> bool, decided after the hand settles."""
        c = self.c['timing_ms']
        self.brain.present(self.blank, c['iti'], learning=learning)
        obs = table.deal()
        decisions, frame = [], None
        while obs['decision_pending']:
            klass = cues.hand_class(obs['player'])
            frame = self.frames[klass]
            counts = self.brain.present(frame, c['decision'], learning=learning)
            action, readout = self.decoder.decide(counts)
            decisions.append({'class': klass, 'total': obs['player']['total'], 'soft': obs['player']['soft'],
                              'dealer_up': obs['dealer_up']['value'], 'player_cards': obs['player']['cards'],
                              'action': action, **readout})
            if self.neuron_detail is not None:
                decisions[-1]['neurons'] = self.neuron_snapshot(counts, f'{arm}-{phase}-s{table.seed}-h{hand}-d{len(decisions) - 1}')
            obs = table.act(action)
            if obs['decision_pending']:
                self.brain.present(self.blank, c['between_decisions'], learning=learning)
        result = obs['result']
        punished = bool(punish_rule(result, bool(decisions)))
        if decisions:
            # The last decision's cue stays on through the outcome window, so the
            # reinforcement overlaps that cue's memory-cell activity.
            pulse = c['punishment_pulse'] if punished else 0
            if pulse:
                stim = (self.brain.dan, float(self.c['punishment_current']))
                self.brain.present(frame, pulse, learning=learning, stimulation=stim)
            if c['outcome'] - pulse > 0:
                self.brain.present(frame, c['outcome'] - pulse, learning=learning)
        self.emit(arm=arm, phase=phase, hand=hand, seed=table.seed, decisions=decisions, result=result,
                  outcome=obs['outcome'], punished=punished,
                  # Logged for inspection only; the brain sees the class cue, never the cards.
                  player_cards=obs['player']['cards'], player_total=obs['player']['total'],
                  dealer_cards=obs['dealer_final'], wall=time.time())
        return result, bool(decisions), punished

    def train(self, arm, schedule=None):
        n, seed = self.c['train_hands'], self.c['train_seed']
        self.brain.frozen = arm == 'frozen'
        flags = []
        with Table(seed) as t:
            for h in range(n):
                if arm == 'shuffled':
                    rule = lambda r, d, h=h: d and schedule[h]
                else:
                    rule = lambda r, d: d and r is not None and r < 0
                _, _, p = self.play_hand(t, arm=arm, phase='train', hand=h, learning=True, punish_rule=rule)
                flags.append(p)
        return flags

    def evaluate(self, arm):
        self.brain.frozen = True
        for k, seed in enumerate(self.c['eval_seeds']):
            with Table(seed) as t:
                for h in range(self.c['eval_hands_per_seed']):
                    self.play_hand(t, arm=arm, phase='eval', hand=k * 10_000 + h, learning=False,
                                   punish_rule=lambda r, d: False)

    def run(self, arms):
        initial = json.dumps(self.brain.memory(), sort_keys=True)
        plastic_flags = None
        summary = {}
        for arm in arms:
            self.brain.reset(keep_memory=False)
            if json.dumps(self.brain.memory(), sort_keys=True) != initial:
                raise RuntimeError('Memory reset did not restore the initial efficacies')
            start = time.time()
            if arm != 'naive':
                if arm == 'shuffled':
                    if plastic_flags is None:
                        raise ValueError('Run the plastic arm before the shuffled arm')
                    rng = np.random.default_rng(self.c['shuffle_seed'])
                    schedule = [plastic_flags[i] for i in rng.permutation(len(plastic_flags))]
                    flags = self.train(arm, schedule)
                    if sum(flags) != sum(plastic_flags):
                        # Hands without a decision cannot carry a pulse; report the mismatch.
                        self.emit(arm=arm, phase='dose_check', delivered=sum(flags), plastic=sum(plastic_flags), matched=False)
                else:
                    flags = self.train('plastic' if arm == 'reset' else arm)
                    if arm == 'plastic':
                        plastic_flags = flags
                learned = self.brain.memory()
                self.brain.checkpoint(self.out / f'{arm}-trained.npz')
                self.brain.reset(keep_memory=arm != 'reset')
                if arm == 'reset' and json.dumps(self.brain.memory(), sort_keys=True) != initial:
                    raise RuntimeError('Reset arm did not erase learned efficacies')
            else:
                learned = self.brain.memory()
            self.evaluate(arm)
            summary[arm] = {'memory_after_training': learned, 'wall_seconds': time.time() - start,
                            'punishments': None if arm == 'naive' else int(sum(flags))}
            (self.out / 'arms.json').write_text(json.dumps(summary, indent=2))
        return summary


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--config', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--arms', default=','.join(ARMS))
    p.add_argument('--brain', choices=['doomfly', 'mock'], default='doomfly')
    p.add_argument('--diagnostic', action='store_true', help='run without passed gates; results are a pipeline check only')
    a = p.parse_args(argv)
    config = json.loads(Path(a.config).read_text())
    out = Path(a.out)
    if out.exists():
        raise SystemExit('Fresh output directory required; earlier runs are never overwritten')
    gates = check_gates(config, a.diagnostic or a.brain == 'mock')
    if a.brain == 'mock':
        from .brain import MockBrain
        brain = MockBrain(seed=config['train_seed'])
    else:
        from .brain import DoomflyBrain, DOOMFLY
        brain = DoomflyBrain(eta=config.get('eta', .001))
    decoder = FixedDecoder(config['decoder']['hit_body_ids'], config['decoder']['stand_body_ids'], brain.index_of)
    out.mkdir(parents=True)
    arms = [x for x in a.arms.split(',') if x]
    if any(x not in ARMS for x in arms):
        raise SystemExit(f'Unknown arm; choose from {ARMS}')
    manifest = {
        'brain': brain.kind,
        'interpretable_as_learning': gates['gates_passed'] and a.brain == 'doomfly' and not a.diagnostic,
        'diagnostic': a.diagnostic or a.brain == 'mock' or not gates['gates_passed'],
        **gates, 'config': config, 'arms': arms, 'decoder': decoder.describe(),
        'engine': bridge_provenance(), 'flyjack': git_state(ROOT),
        'doomfly': git_state(Path.home() / 'doomfly') if a.brain == 'doomfly' else None,
        'started': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    }
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2, default=str))
    Runner(brain, decoder, config, out).run(arms)
    print(json.dumps({'out': str(out), 'diagnostic': manifest['diagnostic']}))


if __name__ == '__main__':
    main()
