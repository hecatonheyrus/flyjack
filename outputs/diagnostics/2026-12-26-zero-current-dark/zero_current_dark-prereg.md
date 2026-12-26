# Preregistration: is doomfly's dark activity caused by the currents added on top of the published model?

Written 2026-12-26 before any run. The 2026-12-21 stopping rule was reopened by the user for this run.

## Why

doomfly uses the Shiu et al. 2024 parameterisation exactly (checked 2026-12-26, full text via NCBI E-utilities,
[PMC11446845](https://pmc.ncbi.nlm.nih.gov/articles/PMC11446845/)): V_rest = V_reset = -52 mV, V_threshold = -45 mV,
T_refractory = 2.2 ms, membrane tau 20 ms, synapse tau 5 ms, delay 1.8 ms, **W_syn = 0.275 mV** (`doom/prepare.py:23`).
That model states: "The baseline firing of each neuron in our model is 0 Hz." doomfly's dark network fires about
267,000 spikes/s with no input (2026-12-26 no-cue runs). The difference is not the parameters. It is either the currents
doomfly adds on top, or the extra graph (optic lobe and VNC, neither of which Shiu et al. include).

This run separates those two.

## Conditions

v6 calibrated brain, 3 s dark, black screen, weights frozen, learning off, seeds 1-3 (reset-voltage noise +/-0.5 mV as in
`robustness.py`). 4 conditions x 3 seeds = 12 runs.

| Condition | Lamina bias | Tonic currents (MBON 9.87, DAN 11.3125) |
|---|---|---|
| `v6` | 12 | on |
| `nobias` | 0 | on |
| `notonic` | 12 | off |
| `zero` | 0 | off |

`zero` is the closest this model gets to the published one. KC rest (-60 mV) and KC adaptation are left in place: both make
KCs *less* excitable, so they cannot cause runaway, and removing them would be a separate change.

## Criterion

A condition is **silent** if total network spikes in the last 0.5 s are below 100 (i.e. < 200 spikes/s over 166,700 neurons,
against about 267,000 spikes/s in v6), in 3 of 3 seeds.

## Predictions

1. **`zero` is silent in 3 of 3 seeds.** The added currents, not the connectome, cause the dark activity.
2. **`nobias` is silent or nearly so** (< 5% of v6's late total). The MBON and DAN tonic currents are on few cells.
3. **`notonic` is not silent**, and stays within 2x of v6's late total. The lamina bias is the main source.
4. `v6` reproduces about 26,700 spikes per 100 ms late, matching the 2026-12-26 no-cue runs.

## What each outcome would mean

- **Predictions 1 and 3 both hold:** the dark activity, and plausibly the latching built on it, is a consequence of drives added
  to make cells respond, not of the connectome or the published parameters. That would make every v6/v7 result measured on a
  network driven this way, and would be the most informative outcome.
- **Prediction 1 fails (`zero` still active):** the extra graph (optic lobe, VNC) sustains activity by itself. That is a harder
  problem and a different write-up.

This is diagnostic. It changes no model and passes no gate. No tuning follows it: if `zero` is silent, the next question is
whether the model can respond to anything at all without those currents, which is a new preregistration.
