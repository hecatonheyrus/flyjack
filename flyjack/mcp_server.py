"""MCP server: drive and inspect the flyjack experiment from an MCP client.

The server runs, observes and analyses the model. It never chooses HIT or STAND: no tool
takes an action as input. Every decision comes from the FixedDecoder applied to the
brain's own spikes, as in flyjack.experiment.

Two ways to compute:
  * Interactive session (in-process): load one brain, present cues, play single
    hands. Writes to outputs/mcp-sessions/<id>/ and is always labelled diagnostic.
  * Jobs (subprocesses): gates, wiring and full experiment runs, which take minutes
    to days on the full graph. Start one, then poll job_status. Logs and metadata go
    to outputs/mcp-jobs/<id>/.

Only one full-graph consumer may hold memory at a time (the interactive doomfly
brain, a gates job, a wiring job or a doomfly experiment job). The server refuses a
second rather than risk the host running out of memory.

Run with the doomfly neural interpreter; the MCP SDK lives in .mcp-deps/:
    ~/doomfly/.venv-neural/bin/python -m flyjack.mcp_server
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# The MCP protocol owns stdout. Anything else that writes to fd 1 (doomfly prints,
# compiler output from the C kernel build) is diverted to stderr so it cannot corrupt
# the stream. This must happen before anything heavy is imported.
_protocol_fd = os.dup(1)
os.dup2(2, 1)
sys.stdout = os.fdopen(_protocol_fd, 'w', buffering=1)

# Appended, not prepended: packages the doomfly venv already has keep their versions.
sys.path.append(str(ROOT / '.mcp-deps'))

import json  # noqa: E402
import signal  # noqa: E402
import subprocess  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
import uuid  # noqa: E402
from typing import Literal  # noqa: E402

import anyio  # noqa: E402
import numpy as np  # noqa: E402
from mcp.server.fastmcp import FastMCP  # noqa: E402

from . import cues  # noqa: E402
from .analysis import analyse  # noqa: E402
from .decoder import FixedDecoder  # noqa: E402
from .experiment import Runner, git_state  # noqa: E402
from .table import Table, provenance as bridge_provenance  # noqa: E402

OUTPUTS = ROOT / 'outputs'
SESSIONS = OUTPUTS / 'mcp-sessions'
JOBS = OUTPUTS / 'mcp-jobs'
CUE_LABELS = ('black', 'white', 'green', 'blue', 'left_blue', 'right_blue', 'vertical', 'horizontal')
MAX_PRESENT_MS = 5000
MAX_HANDS_PER_CALL = 10
DEFAULT_TIMING = {'iti': 200, 'decision': 500, 'between_decisions': 200, 'outcome': 1000, 'punishment_pulse': 200}
DIAGNOSTIC_NOTE = ('Interactive MCP session: diagnostic only, never interpretable as learning. '
                   'Learning claims come only from a gated experiment run and flyjack.analysis.')

mcp = FastMCP('flyjack', instructions=(
    'Runs the flyjack blackjack choice experiment on the doomfly full-connectome fly brain. '
    'Tools run and observe the model; none lets you choose HIT or STAND, which is always '
    'decided by the fixed spike decoder. The full graph runs at roughly 0.03-0.08x real time: '
    'one hand takes about 30-70 s of wall time, so use start_experiment for anything beyond a few '
    'hands and poll job_status. Interactive results are diagnostic only. As of 2026-12-07 the vision, '
    'conditioning and operant gates fail (docs/RESULTS.md), so no run is interpretable as learning.'))


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def stamp():
    return time.strftime('%Y%m%d-%H%M%S', time.gmtime()) + '-' + uuid.uuid4().hex[:4]


def inside_outputs(path):
    p = (ROOT / path).resolve() if not Path(path).is_absolute() else Path(path).resolve()
    if OUTPUTS.resolve() not in p.parents and p != OUTPUTS.resolve():
        raise ValueError(f'path must be inside {OUTPUTS}')
    return p


def inside_root(path):
    p = (ROOT / path).resolve() if not Path(path).is_absolute() else Path(path).resolve()
    if ROOT not in p.parents:
        raise ValueError(f'path must be inside {ROOT}')
    return p


def rel(p):
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


# ---------------------------------------------------------------- interactive session

class _Recorder(Runner):
    """Runner whose emitted rows are also returned to the caller."""

    def emit(self, **row):
        self.last_row = row
        super().emit(**row)


class Session:
    def __init__(self, kind, eta, hit_ids, stand_ids, timing, punishment_current, cue_map):
        self.id = stamp()
        self.dir = SESSIONS / self.id
        if kind == 'doomfly':
            from .brain import DoomflyBrain
            self.brain = DoomflyBrain(eta=eta)
        else:
            from .brain import MockBrain
            self.brain = MockBrain(seed=0)
        self.kind = kind
        self.brain.frozen = True
        self.decoder = None
        if hit_ids or stand_ids:
            if not (hit_ids and stand_ids):
                raise ValueError('give both hit_body_ids and stand_body_ids, or neither')
            self.decoder = FixedDecoder(hit_ids, stand_ids, self.brain.index_of)
        self.dir.mkdir(parents=True)
        self.config = {'cues': cue_map, 'timing_ms': timing, 'punishment_current': punishment_current,
                       'decoder': self.decoder.describe() if self.decoder else None, 'eta': eta}
        self.runner = _Recorder(self.brain, self.decoder, self.config, self.dir)
        self.tables = {}
        self.hands = {}
        self.learning_calls = 0
        self.initial_memory = self.brain.memory()
        (self.dir / 'manifest.json').write_text(json.dumps({
            'brain': self.brain.kind, 'diagnostic': True, 'interpretable_as_learning': False,
            'note': DIAGNOSTIC_NOTE, 'config': self.config, 'engine': bridge_provenance(),
            'flyjack': git_state(ROOT), 'doomfly': git_state(Path.home() / 'doomfly') if kind == 'doomfly' else None,
            'started': now()}, indent=2, default=str))

    def table(self, seed):
        if seed not in self.tables:
            self.tables[seed] = Table(seed)
            self.hands[seed] = 0
        return self.tables[seed]

    def close(self):
        for t in self.tables.values():
            t.close()
        self.tables.clear()
        self.runner.log.close()

    def describe(self, check_memory=False):
        return {'session_id': self.id, 'dir': rel(self.dir), 'brain': self.brain.kind, 'neurons': int(self.brain.n),
                'decoder': self.decoder.describe() if self.decoder else None, 'cues': self.config['cues'],
                'timing_ms': self.config['timing_ms'], 'open_shoes': {str(k): v for k, v in self.hands.items()},
                'calls_with_learning_on': self.learning_calls,
                'memory_changed_since_load': (None if BRAIN_LOCK.locked() and not check_memory
                                              else self.brain.memory() != self.initial_memory),
                'diagnostic': True}


STATE = {'session': None}
BRAIN_LOCK = threading.Lock()  # one computation on the in-process brain at a time


def need_session():
    s = STATE['session']
    if s is None:
        raise ValueError('no brain loaded; call load_brain first')
    return s


async def on_brain(fn):
    """Run fn on a worker thread so the protocol stays responsive, one call at a time."""
    def guarded():
        if not BRAIN_LOCK.acquire(blocking=False):
            raise RuntimeError('the brain is busy with another call; wait for it to finish')
        try:
            return fn()
        finally:
            BRAIN_LOCK.release()
    return await anyio.to_thread.run_sync(guarded)


def spike_summary(s, counts, top_n):
    counts = np.asarray(counts)
    out = {'total_spikes': int(counts.sum()), 'active_neurons': int((counts > 0).sum())}
    circuit = getattr(getattr(s.brain, 'b', None), 'circuit', None)
    if circuit is not None:
        kc = circuit['kc']
        k = counts[kc]
        out['kc'] = {'count': int(len(kc)), 'active': int((k > 0).sum()), 'active_fraction': float((k > 0).mean()),
                     'spikes': int(k.sum())}
    out['dan_spikes'] = int(counts[s.brain.dan].sum())
    if s.decoder:
        action, readout = s.decoder.decide(counts)
        out['decoder_would_choose'] = action
        out['decoder_readout'] = readout
    if top_n:
        idx = np.argsort(counts)[::-1][:top_n]
        lab = s.brain.labels()
        out['top_neurons'] = [{'body_id': int(s.brain.ids[i]), 'name': lab['name'][i], 'type': lab['type'][i],
                               'class': lab['class'][i], 'group': lab['group'][i],
                          'superclass': lab['superclass'][i], 'spikes': int(counts[i])}
                              for i in idx if counts[i] > 0]
    return out


# ---------------------------------------------------------------- jobs

class Jobs:
    def __init__(self):
        self.procs = {}

    def heavy_running(self):
        return [j for j in self.all() if j['memory_heavy'] and j['state'] == 'running']

    def start(self, kind, module, args, memory_heavy, note=None):
        if memory_heavy:
            if self.heavy_running():
                raise RuntimeError(f'a full-graph job is already running: {self.heavy_running()[0]["job_id"]}')
            s = STATE['session']
            if s is not None and s.kind == 'doomfly':
                raise RuntimeError('the interactive doomfly brain is loaded; call unload_brain first (one full graph fits in memory)')
        job_id = f'{kind}-{stamp()}'
        d = JOBS / job_id
        d.mkdir(parents=True)
        cmd = [sys.executable, '-m', module, *args]
        env = {**os.environ, 'OPENBLAS_NUM_THREADS': '1', 'PYTHONUNBUFFERED': '1'}
        log = open(d / 'log.txt', 'w')
        # Jobs outlive the server (a doomfly run takes days): own session, and the exit
        # code is written to disk so status survives a server restart.
        wrapper = ['/bin/sh', '-c', '"$@"; echo $? > "$EXIT_FILE"', 'sh', *cmd]
        env['EXIT_FILE'] = str(d / 'exit_code')
        proc = subprocess.Popen(wrapper, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                start_new_session=True)
        log.close()
        self.procs[job_id] = proc
        meta = {'job_id': job_id, 'kind': kind, 'command': cmd, 'pid': proc.pid, 'started': now(),
                'memory_heavy': memory_heavy, 'note': note}
        (d / 'job.json').write_text(json.dumps(meta, indent=2))
        return self.status(job_id)

    def status(self, job_id, tail=0):
        if not job_id or '/' in job_id or job_id.startswith('.'):
            raise ValueError(f'unknown job {job_id}')
        d = JOBS / job_id
        if not (d / 'job.json').exists():
            raise ValueError(f'unknown job {job_id}')
        meta = json.loads((d / 'job.json').read_text())
        proc = self.procs.get(job_id)
        if proc is not None:
            proc.poll()  # reap
        exit_file = d / 'exit_code'
        if exit_file.exists() and exit_file.read_text().strip():
            code = int(exit_file.read_text().strip())
            meta['exit_code'] = code
            meta['state'] = 'finished' if code == 0 else 'failed'
            meta['ended'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(exit_file.stat().st_mtime))
        elif (proc is not None and proc.returncode is None) or (proc is None and _pid_alive(meta['pid'])):
            meta['state'] = 'running'
        else:
            meta['state'] = 'ended without exit code (killed?)'
        if meta.get('cancelled'):
            meta['state'] = 'cancelled'
        meta['log'] = rel(d / 'log.txt')
        if tail:
            lines = (d / 'log.txt').read_text(errors='replace').splitlines()
            meta['log_tail'] = lines[-tail:]
        return meta

    def all(self):
        if not JOBS.exists():
            return []
        return [self.status(p.name) for p in sorted(JOBS.iterdir()) if (p / 'job.json').exists()]

    def cancel(self, job_id):
        meta = self.status(job_id)
        if meta['state'] != 'running':
            return meta
        try:
            os.killpg(meta['pid'], signal.SIGTERM)
        except ProcessLookupError:
            pass
        d = JOBS / job_id
        raw = json.loads((d / 'job.json').read_text())
        raw['cancelled'] = now()
        (d / 'job.json').write_text(json.dumps(raw, indent=2))
        return self.status(job_id)



def _pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


JOB_REGISTRY = Jobs()


# ---------------------------------------------------------------- tools: overview

@mcp.tool()
def status() -> dict:
    """Overview: loaded brain session, jobs, and the latest gate result on disk."""
    gates = sorted((OUTPUTS / 'gates').glob('*.json'), key=lambda p: p.stat().st_mtime)
    latest = None
    if gates:
        g = json.loads(gates[-1].read_text())
        latest = {'file': rel(gates[-1]), **{k: g.get(k) for k in ('vision_gate', 'conditioning_gate', 'operant_gate')},
                  'vision_checks': g.get('vision', {}).get('checks')}
    s = STATE['session']
    return {'session': s.describe() if s else None, 'brain_busy': BRAIN_LOCK.locked(),
            'jobs': [{k: j[k] for k in ('job_id', 'kind', 'state', 'started')} for j in JOB_REGISTRY.all()],
            'latest_gate_status': latest,
            'reminder': 'Training is interpretable only after vision, conditioning and operant gates all pass.'}


@mcp.tool()
def list_outputs() -> dict:
    """List gate results, wiring results, experiment runs, MCP sessions and jobs under outputs/."""
    def names(d, pattern='*'):
        return sorted(rel(p) for p in (OUTPUTS / d).glob(pattern)) if (OUTPUTS / d).exists() else []
    runs = names('runs')
    return {'gates': names('gates', '*.json'), 'wiring': names('wiring', '*.json'), 'runs': runs,
            'sessions': names('mcp-sessions'), 'jobs': names('mcp-jobs'),
            'configs': sorted(rel(p) for p in (ROOT / 'configs').glob('*.json'))}


@mcp.tool()
def read_output(path: str, max_chars: int = 20000) -> str:
    """Read a JSON or text file under outputs/, configs/ or docs/ (truncated to max_chars)."""
    p = inside_root(path)
    if not any(base in p.parents for base in (OUTPUTS.resolve(), ROOT / 'configs', ROOT / 'docs')):
        raise ValueError('only files under outputs/, configs/ or docs/ can be read')
    text = p.read_text(errors='replace')
    return text if len(text) <= max_chars else text[:max_chars] + f'\n... [truncated, {len(text)} chars total]'


# ---------------------------------------------------------------- tools: interactive brain

@mcp.tool()
async def load_brain(kind: Literal['doomfly', 'mock'] = 'doomfly', eta: float = .001,
                     hit_body_ids: list[int] | None = None, stand_body_ids: list[int] | None = None,
                     cues_by_class: dict[str, str] | None = None, timing_ms: dict[str, int] | None = None,
                     punishment_current: float = 4.0) -> dict:
    """Load a brain into a new diagnostic session (replaces any loaded one).

    kind: 'doomfly' is the v6 calibrated full MaleCNS graph (slow to load, ~one full graph of
    memory); 'mock' is the 4-cell software stand-in (not a brain).
    hit_body_ids / stand_body_ids: the fixed decoder populations. Fixed for the session's life;
    reload to change them. Required for play_hand. The candidate pair from docs/RESULTS.md is
    DNp52 L (11121) vs DNp52 R (15833), not yet shown to respond in the spiking model.
    For the mock brain the readout cells are 1 and 2.
    cues_by_class: {'LOW','MID','HIGH'} -> cue label; defaults to the v0 cues.
    timing_ms: overrides for iti, decision, between_decisions, outcome, punishment_pulse.
    """
    cue_map = dict(cues.DEFAULT_CUES if cues_by_class is None else cues_by_class)
    if set(cue_map) != set(cues.CLASSES) or any(v not in CUE_LABELS for v in cue_map.values()):
        raise ValueError(f'cues_by_class needs keys {cues.CLASSES} and labels from {CUE_LABELS}')
    timing = {**DEFAULT_TIMING, **(timing_ms or {})}
    if set(timing) != set(DEFAULT_TIMING) or any(int(v) < 0 for v in timing.values()):
        raise ValueError(f'timing_ms keys are {sorted(DEFAULT_TIMING)}, all >= 0')
    if kind == 'doomfly' and JOB_REGISTRY.heavy_running():
        raise RuntimeError('a full-graph job is running; one full graph fits in memory. Wait or cancel_job first.')

    def work():
        old = STATE['session']
        if old is not None:
            old.close()
            STATE['session'] = None
            del old
        start = time.perf_counter()
        STATE['session'] = Session(kind, eta, hit_body_ids, stand_body_ids, timing, punishment_current, cue_map)
        return {**STATE['session'].describe(check_memory=True), 'load_seconds': round(time.perf_counter() - start, 1)}
    return await on_brain(work)


@mcp.tool()
async def unload_brain() -> dict:
    """Close the session and free the brain's memory (needed before full-graph jobs)."""
    def work():
        s = STATE['session']
        if s is None:
            return {'unloaded': False, 'reason': 'nothing loaded'}
        s.close()
        STATE['session'] = None
        return {'unloaded': True, 'session_dir': rel(s.dir)}
    return await on_brain(work)


@mcp.tool()
async def present_cue(cue: str, ms: int = 1000, learning: bool = False, top_n: int = 10) -> dict:
    """Show one image to the loaded brain for ms milliseconds and summarise the spikes.

    cue: one of black, white, green, blue, left_blue, right_blue, vertical, horizontal.
    learning: if true, weights are unfrozen for this call and plasticity may change memory;
    otherwise weights stay frozen. Returns total, KC and DAN spikes, the top neurons and,
    if a decoder is set, what it would choose (nothing is played).
    The full graph runs at ~0.03-0.08x real time: 1000 ms takes ~15-35 s.
    """
    if cue not in CUE_LABELS:
        raise ValueError(f'cue must be one of {CUE_LABELS}')
    if not 10 <= ms <= MAX_PRESENT_MS:
        raise ValueError(f'ms must be between 10 and {MAX_PRESENT_MS}')
    s = need_session()

    def work():
        before = s.brain.memory()
        s.brain.frozen = not learning
        start = time.perf_counter()
        try:
            counts = s.brain.present(cues.frame_for(cue), ms, learning=learning)
        finally:
            s.brain.frozen = True
        if learning:
            s.learning_calls += 1
        r = {'cue': cue, 'ms': ms, 'learning': learning, 'wall_seconds': round(time.perf_counter() - start, 2),
             **spike_summary(s, counts, max(0, min(top_n, 100))), 'memory_changed': s.brain.memory() != before}
        s.runner.emit(kind='present_cue', **{k: v for k, v in r.items() if k != 'top_neurons'}, wall=time.time())
        return r
    return await on_brain(work)


@mcp.tool()
async def play_hand(seed: int, hands: int = 1, learning: bool = False, punish_losses: bool = False,
                    top_neurons: int = 10) -> dict:
    """Play hands at a seeded table; the fixed decoder decides every HIT/STAND from spikes.

    Consecutive calls with the same seed continue the same shoe. learning=true unfreezes
    weights; punish_losses=true (requires learning) stimulates the DANs after lost hands, as
    in the plastic training arm. At most 10 hands per call (~30-70 s each on the full graph);
    use start_experiment for real runs. Results are diagnostic, never evidence of learning.
    top_neurons (0-100): each decision lists the decoder's HIT/STAND cells and the top_neurons
    most active neurons (body ID, cell type, spikes in the decision window); the full spike
    vector is saved under the session's neurons/ folder. Inspection only; it never affects play.
    """
    if not 0 <= top_neurons <= 100:
        raise ValueError('top_neurons must be 0..100')
    if not 1 <= hands <= MAX_HANDS_PER_CALL:
        raise ValueError(f'hands must be 1..{MAX_HANDS_PER_CALL}')
    if punish_losses and not learning:
        raise ValueError('punish_losses requires learning=true (punishment without plasticity is the frozen arm; '
                         'run that through start_experiment)')
    s = need_session()
    if s.decoder is None:
        raise ValueError('no decoder: reload with hit_body_ids and stand_body_ids')

    def work():
        t = s.table(int(seed))
        rows = []
        start = time.perf_counter()
        before = s.brain.memory()
        s.brain.frozen = not learning
        s.runner.neuron_detail = top_neurons
        try:
            for _ in range(hands):
                rule = (lambda r, d: d and r is not None and r < 0) if punish_losses else (lambda r, d: False)
                s.runner.play_hand(t, arm='mcp-session', phase='interactive', hand=s.hands[int(seed)],
                                   learning=learning, punish_rule=rule)
                s.hands[int(seed)] += 1
                row = dict(s.runner.last_row)
                row.pop('wall', None)
                rows.append(row)
        finally:
            s.brain.frozen = True
            s.runner.neuron_detail = None
        if learning:
            s.learning_calls += 1
        results = [r['result'] for r in rows if r['result'] is not None]
        return {'seed': seed, 'hands': rows, 'mean_result': float(np.mean(results)) if results else None,
                'memory_changed': s.brain.memory() != before, 'wall_seconds': round(time.perf_counter() - start, 1),
                'events_file': rel(s.dir / 'events.jsonl'), 'diagnostic': True}
    return await on_brain(work)


@mcp.tool()
async def brain_memory() -> dict:
    """The plastic memory state: changed edges, efficacy statistics and a hash."""
    s = need_session()
    return await on_brain(lambda: {'memory': s.brain.memory(), 'initial': s.initial_memory,
                                   'changed_since_load': s.brain.memory() != s.initial_memory})


@mcp.tool()
async def reset_brain(keep_memory: bool = False) -> dict:
    """Reset neural state; with keep_memory=false also erase learned efficacies."""
    s = need_session()

    def work():
        s.brain.reset(keep_memory=keep_memory)
        s.brain.frozen = True
        s.runner.emit(kind='reset', keep_memory=keep_memory, wall=time.time())
        return {'reset': True, 'keep_memory': keep_memory, 'memory': s.brain.memory(),
                'equals_initial': s.brain.memory() == s.initial_memory}
    return await on_brain(work)


@mcp.tool()
async def checkpoint_brain(name: str) -> dict:
    """Save the brain's state into the session directory as <name>.npz (never overwrites)."""
    s = need_session()
    if not name.replace('-', '').replace('_', '').isalnum():
        raise ValueError('name: letters, digits, - and _ only')
    path = s.dir / f'{name}.npz'
    if path.exists():
        raise ValueError(f'{rel(path)} exists; outputs are never overwritten')

    def work():
        s.brain.checkpoint(path)
        return {'checkpoint': rel(path), 'memory': s.brain.memory()}
    return await on_brain(work)


# ---------------------------------------------------------------- tools: jobs

@mcp.tool()
def start_gates(out: str | None = None, cues_by_class: dict[str, str] | None = None,
                conditioning_results: str | None = None) -> dict:
    """Start the step-1 gate check (vision on the task cues + doomfly conditioning) as a job.

    Takes ~10 min on this host. Writes a fresh gate-status JSON (default
    outputs/gates/<timestamp>.json). Needs the interactive doomfly brain unloaded.
    """
    path = inside_outputs(out or f'outputs/gates/{stamp()}.json')
    args = ['--out', str(path)]
    if cues_by_class:
        args += ['--cues', json.dumps(cues_by_class)]
    if conditioning_results:
        args += ['--conditioning', conditioning_results]
    return JOB_REGISTRY.start('gates', 'flyjack.gates', args, memory_heavy=True, note=f'out={rel(path)}')


@mcp.tool()
def start_wiring(out: str | None = None, steps: int = 4) -> dict:
    """Start the step-2 MBON11 -> descending-neuron influence analysis as a job."""
    path = inside_outputs(out or f'outputs/wiring/mbon11-to-descending-{stamp()}.json')
    if path.exists():
        raise ValueError(f'{rel(path)} exists; outputs are never overwritten')
    return JOB_REGISTRY.start('wiring', 'flyjack.wiring', ['--out', str(path), '--steps', str(int(steps))],
                              memory_heavy=True, note=f'out={rel(path)}')


@mcp.tool()
def start_experiment(config: str, name: str | None = None, arms: str = 'naive,plastic,frozen,shuffled,reset',
                     brain: Literal['doomfly', 'mock'] = 'doomfly', diagnostic: bool = False) -> dict:
    """Start a full experiment run (flyjack.experiment) as a background job.

    config: a JSON config, e.g. configs/mock.json. Output goes to a fresh outputs/runs/<name>.
    Without passed gates the runner refuses unless diagnostic=true (labelled non-interpretable).
    A doomfly five-arm run takes days on this host; a mock run takes about a minute.
    Analyse it afterwards with analyze_run.
    """
    cfg = inside_root(config)
    if not cfg.exists():
        raise ValueError(f'no config at {rel(cfg)}')
    out = inside_outputs(f'outputs/runs/{name or stamp()}')
    if out.exists():
        raise ValueError(f'{rel(out)} exists; earlier runs are never overwritten')
    args = ['--config', str(cfg), '--out', str(out), '--arms', arms, '--brain', brain]
    if diagnostic:
        args.append('--diagnostic')
    return JOB_REGISTRY.start('experiment', 'flyjack.experiment', args, memory_heavy=brain == 'doomfly',
                              note=f'out={rel(out)}')


@mcp.tool()
def job_status(job_id: str, tail: int = 40) -> dict:
    """State of a job (running/finished/failed/cancelled) with the last `tail` log lines."""
    return JOB_REGISTRY.status(job_id, tail=max(0, min(tail, 500)))


@mcp.tool()
def cancel_job(job_id: str) -> dict:
    """Stop a running job (SIGTERM to its process group). Partial outputs are kept."""
    return JOB_REGISTRY.cancel(job_id)


@mcp.tool()
def analyze_run(run_dir: str) -> dict:
    """Run the pre-registered analysis on an experiment run and save analysis.json (if not present)."""
    d = inside_outputs(run_dir)
    if not (d / 'manifest.json').exists():
        raise ValueError(f'{rel(d)} is not a run directory (no manifest.json)')
    report = analyse(d)
    target = d / 'analysis.json'
    if not target.exists():
        target.write_text(json.dumps(report, indent=2))
    report['saved_to'] = rel(target)
    return report


def main():
    try:
        mcp.run()
    finally:
        # Jobs keep running on purpose; job_status finds them again after a restart.
        if STATE['session'] is not None:
            STATE['session'].close()


if __name__ == '__main__':
    main()
