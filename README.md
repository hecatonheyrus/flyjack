# Flyjack

A blackjack choice experiment for the doomfly brain model. Live images drive the
full MaleCNS v1.0 connectome model; a fixed pair of neuron populations decides HIT or
STAND in the unmodified blackjack engine; punishment after lost hands drives the
model's dopamine-gated plasticity.

**Status: harness built and tested; no learning experiment has run.** The doomfly
vision and conditioning gates have not passed, so training results would not be
interpretable. See [the protocol](docs/PROTOCOL.md) and [results log](docs/RESULTS.md).

This is two-cue choice conditioning presented as blackjack. The table computes the
hand class and shows a colour field; the model does not read or add cards.

## Layout

| Path | Contents |
|---|---|
| `bridge/` | JSON-lines bridge to the blackjack engine; built from `~/claude/blackjack`, not copied |
| `flyjack/table.py` | Python client for the bridge |
| `flyjack/cues.py` | Hand classes and cue images (identical to doomfly's controlled cues) |
| `flyjack/decoder.py` | Fixed neuron-to-action decoder |
| `flyjack/brain.py` | Doomfly v6 brain adapter; mock brain for software tests only |
| `flyjack/wiring.py` | Step 2: MBON11 → descending-neuron influence |
| `flyjack/gates.py` | Step 1: vision gate on the task cues + doomfly conditioning gate |
| `flyjack/experiment.py` | Arms, controls, provenance, refusal without gates |
| `flyjack/analysis.py` | Pre-registered analysis |
| `flyjack/mcp_server.py` | MCP server: run, observe and analyse the model from an MCP client |

## Setup

Requires the doomfly repository at `~/doomfly` with its neural environment, the
MaleCNS data and the prepared graph (see the doomfly README), plus Node 22 and the
blackjack repository with its dependencies installed.

```sh
./bridge/build.sh
PY=~/doomfly/.venv-neural/bin/python
$PY -m pytest -q tests
OPENBLAS_NUM_THREADS=1 $PY -m flyjack.wiring
OPENBLAS_NUM_THREADS=1 $PY -m flyjack.gates --out outputs/gates/<date>.json
# only after both gates pass and a decoder is chosen:
OPENBLAS_NUM_THREADS=1 $PY -m flyjack.experiment --config configs/<run>.json --out outputs/runs/<name>
$PY -m flyjack.analysis outputs/runs/<name>
```

Outputs are never overwritten. A run directory holds its manifest (configuration,
decoder, gate status, engine/flyjack/doomfly commits), per-hand events, trained
checkpoints and the analysis.

## MCP server

`flyjack/mcp_server.py` exposes the experiment to an MCP client such as Claude Code.
The project's `.mcp.json` registers it; it runs on the doomfly interpreter, with the MCP
SDK installed separately so the doomfly venv is not modified:

```sh
uv pip install --python ~/doomfly/.venv-neural/bin/python --target .mcp-deps 'mcp>=1.10,<2'
```

No tool lets the client choose HIT or STAND: the fixed decoder decides from spikes.

- **Interactive session (diagnostic only):** `load_brain`, `present_cue`, `play_hand`
  (up to 10 hands per call), `brain_memory`, `reset_brain`, `checkpoint_brain`,
  `unload_brain`. Writes to `outputs/mcp-sessions/<id>/`, labelled non-interpretable.
- **Jobs (subprocesses, survive server restarts):** `start_gates`, `start_wiring`,
  `start_experiment`, then `job_status` / `cancel_job`. Logs in `outputs/mcp-jobs/<id>/`.
- **Inspection:** `status`, `list_outputs`, `read_output`, `analyze_run`.

Only one full graph fits in memory on the reference host: the server refuses a
full-graph job while the doomfly brain is loaded, and the other way round.

## License

MIT, see [LICENSE](LICENSE). It covers this repository only. The doomfly model, the MaleCNS connectome and the
blackjack engine are not included here and keep their own terms; see [provenance](docs/PROVENANCE.md).
