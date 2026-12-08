import json
import numpy as np
import pytest
from flyjack import cues
from flyjack.table import Table
from flyjack.decoder import FixedDecoder
from flyjack.experiment import main as run_main, check_gates
from flyjack.analysis import analyse


def test_bridge_is_deterministic_and_restricted():
    def play(seed):
        with Table(seed) as t:
            seq = []
            for _ in range(30):
                o = t.deal()
                while o['decision_pending']:
                    o = t.act('HIT' if o['player']['total'] < 15 else 'STAND')
                seq.append((tuple(o['player']['cards']), o['result']))
            return seq
    assert play(5) == play(5)
    assert play(5) != play(6)
    with Table(5) as t:
        t.deal()
        with pytest.raises(RuntimeError):
            t.act('DOUBLE')


def test_hand_classes():
    assert cues.hand_class({'total': 11, 'soft': False}) == 'LOW'
    assert cues.hand_class({'total': 17, 'soft': False}) == 'HIGH'
    assert cues.hand_class({'total': 16, 'soft': False}) == 'MID'
    assert cues.hand_class({'total': 18, 'soft': True}) == 'MID'


def test_cues_match_doomfly_frames():
    try:
        import sys; sys.path.insert(0, str(__import__('pathlib').Path.home() / 'doomfly'))
        from doom_learning_v2.vision import frame_for as doomfly_frame
    except Exception:
        pytest.skip('doomfly environment not importable')
    for label in ['black', 'white', 'left_blue', 'right_blue', 'green']:
        assert np.array_equal(cues.frame_for(label), doomfly_frame(label))


def test_decoder_rule_and_no_overlap():
    d = FixedDecoder([1], [2], lambda ids: np.asarray([i - 1 for i in ids]))
    assert d.decide([3, 1, 0])[0] == 'HIT'
    assert d.decide([1, 1, 0]) == ('STAND', {'hit_spikes': 1, 'stand_spikes': 1, 'tie': True})
    with pytest.raises(ValueError):
        FixedDecoder([1], [1], lambda ids: np.asarray(ids))


def test_gates_refuse_training_without_flag(tmp_path):
    with pytest.raises(SystemExit):
        check_gates({'gate_file': str(tmp_path / 'missing.json')}, diagnostic=False)
    g = tmp_path / 'g.json'
    g.write_text(json.dumps({'vision_gate': True, 'conditioning_gate': False}))
    with pytest.raises(SystemExit):
        check_gates({'gate_file': str(g)}, diagnostic=False)
    g.write_text(json.dumps({'vision_gate': True, 'conditioning_gate': True, 'operant_gate': False}))
    with pytest.raises(SystemExit):
        check_gates({'gate_file': str(g)}, diagnostic=False)
    g.write_text(json.dumps({'vision_gate': True, 'conditioning_gate': True, 'operant_gate': True}))
    assert check_gates({'gate_file': str(g)}, diagnostic=False)['gates_passed']


def test_mock_pipeline_runs_controls_and_is_never_interpretable(tmp_path):
    out = tmp_path / 'run'
    run_main(['--config', 'configs/mock.json', '--out', str(out), '--brain', 'mock'])
    rows = [json.loads(x) for x in (out / 'events.jsonl').read_text().splitlines()]
    arms = {r['arm'] for r in rows}
    assert arms == {'naive', 'plastic', 'frozen', 'shuffled', 'reset'}
    assert not any(r['punished'] for r in rows if r.get('phase') == 'eval')
    train = lambda a: [r['punished'] for r in rows if r['arm'] == a and r.get('phase') == 'train']
    assert sum(train('shuffled')) == sum(train('plastic')) or any(r.get('phase') == 'dose_check' for r in rows)
    with pytest.raises(SystemExit):
        run_main(['--config', 'configs/mock.json', '--out', str(out), '--brain', 'mock'])
    report = analyse(out)
    assert report['interpretable_as_learning'] is False
    assert report['learning_supported'] is False
    # The mock's toy plasticity should move D in the plastic arm only.
    assert report['arms']['plastic']['D'] > report['arms']['frozen']['D']
