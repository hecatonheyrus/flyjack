"""Python side of the blackjack bridge. One subprocess per table, seeded shoe."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / 'bridge/build/server.mjs'


class Table:
    def __init__(self, seed, node='node'):
        if not SERVER.exists():
            raise FileNotFoundError('Run bridge/build.sh first')
        self.proc = subprocess.Popen([node, str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.seed = int(seed)
        self.rules = self._call(cmd='new', seed=self.seed)['rules']

    def _call(self, **msg):
        self.proc.stdin.write(json.dumps(msg) + '\n')
        self.proc.stdin.flush()
        reply = json.loads(self.proc.stdout.readline())
        if not reply.pop('ok'):
            raise RuntimeError(reply['error'])
        return reply

    def deal(self):
        return self._call(cmd='deal')

    def act(self, action):
        return self._call(cmd='act', action=action)

    def close(self):
        if self.proc.poll() is None:
            self.proc.stdin.close()
            self.proc.wait(timeout=10)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def provenance():
    return json.loads((ROOT / 'bridge/build/provenance.json').read_text())
