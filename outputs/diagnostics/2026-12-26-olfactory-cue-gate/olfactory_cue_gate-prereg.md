# Preregistration: do odour cues pass the vision gate's criteria where the visual cues failed?

Written 2026-12-26, before any run. **The 2026-12-21 stopping rule was reopened by the user on 2026-12-26 for this run only.**

## Status of this run

Diagnostic. **A pass would not make a learning experiment interpretable**, because gate 4 still fails: the v6 rule has no action
term, so D ≈ 0 whatever the cue (2026-12-07, 2026-12-26). This run tests finding 1 (no usable cue code) and bears on finding 2
(no stable resting state). It is also a protocol change if adopted: `docs/PROTOCOL.md` v0 fixes the cues as colour fields, and a v1
would be needed, with this as its cue evidence.

## Base and mechanism

doomfly `a568b66`, **v6** calibrated brain (not v7: the medulla current is visual and starts the dark runaway, 2026-12-19). No
engine change. Odour cues are delivered with the existing `stimulation` argument of `MemoryBrain.step`, a list of
`(indices, current)` pairs, as the PPL101 punishment already uses. The screen stays black throughout; `lamina_bias` stays 12.

## Cue definition (chosen, not measured)

The 54 glomeruli (ORN types, class `olfactory`, 2,639 cells) are ranked by the KC drive attributable to them in the
2026-12-26 wiring check, descending, ties by name. The top 12 are split by alternating rank: odd ranks to cue A, even to cue B.
This rule is fixed here and balances the two cues without fitting them for low KC overlap.

- **Cue A:** ORN_DP1m, ORN_VA2, ORN_DM6, ORN_DM2, ORN_DL1, ORN_DL2v — 332 ORNs.
- **Cue B:** ORN_DM1, ORN_DC1, ORN_DA1, ORN_VM5d, ORN_DM4, ORN_DP1l — 459 ORNs.
- Attributable KC drive 13,831 against 13,268 units (ratio 1.04). Wiring-level top-200 KC Jaccard 0.008.

**These are engineered cues, not real odours.** No claim is made that either set corresponds to a chemical, or that a real odour
activates six glomeruli of comparable strength. Six per cue is chosen to be more than one and fewer than all.

## Drive calibration

The drive is a current injected on the ORN somas. A sweep was run first (`--sweep`, `sweep.json`, `sweep.log`), resetting to the
same state for each current, 0.2 s settle then 0.5 s measured, no cue structure. **It was run before the gate runs and its result
is recorded here; the predictions below were written before both.**

| ORN current | ORN Hz | ALPN Hz | ALLN Hz | KC Hz | Total spikes per 100 ms |
|---|---|---|---|---|---|
| 0, 2, 4, 6 | 0 | 0 | 0 | 0 | 26,773 |
| 8 | 44.2 | 142.3 | 190.9 | 3.3 | 95,820 |
| 10 | 56.7 | 147.1 | 193.7 | 3.4 | 100,646 |
| 12 | 68.4 | 150.5 | 196.0 | 3.8 | 106,419 |

**The model has no low-rate regime.** ORN output jumps from silence to 44 Hz between currents 6 and 8; nothing in between exists.
The achievable ORN rates are therefore {0, 44, 57, 68} Hz, and the calibration has almost no freedom.

- **Cue current 8, giving 44.2 Hz.** Reviews citing Hallem & Carlson 2006 put most odour-evoked ORN rates below 50 spikes/s, with a
  maximum near 300. 44 Hz is the only achievable rate inside that range. **Source strength: search summaries of reviews, not a
  primary full text.** A request for primary numbers (spontaneous rate, evoked peak and sustained rate, glomeruli per odour,
  adaptation within a 1 s pulse) was outstanding when these runs were launched; whatever it returns cannot change the choice,
  because no other rate below 50 Hz is reachable.
- **Spontaneous current 0, giving 0 Hz.** Real ORNs have a non-zero spontaneous rate, so the lead-in and recovery windows are
  **not physiological**. This is forced by the sweep, not chosen: the lowest non-zero rate available is 44 Hz, which would be an
  odour-strength drive presented continuously. Recorded as a limit, not a modelling decision.

**Seen before the gate runs:** at current 8 the total spike count is 3.6 times the no-drive value, with ALPNs at 142 Hz and ALLNs at
191 Hz, both far above fly projection-neuron rates. This already points towards prediction 4. It is recorded rather than used to
revise any prediction.

## Protocol, per run

Gate protocol as in `flyjack.gates`, with odour in place of light: 2 s lead-in at the spontaneous rate, 1 s cue, 3 s recovery at the
spontaneous rate. Integration 0.1 ms, weights frozen, learning off. Cues A and B, seeds 1-3, plus one no-cue baseline run per seed
(spontaneous drive only, 6 s). 9 runs.

## Criteria, fixed here

From `docs/PROTOCOL.md` gate 1, unchanged, plus the quiet-network rule used on 2026-12-21:

1. **Sparseness:** each cue activates 0.5-15% of the 4,064 KCs during the 1 s cue window.
2. **Separation:** Jaccard overlap of the active-KC sets of A and B < 0.5.
3. **Recovery:** KC spikes in the last recovery second <= 2 x baseline + 50.
4. **Quiet network:** total spikes in the last recovery second <= 1.05 x the matched no-cue baseline run.

A criterion counts as met only if it holds in 3 of 3 seeds.

## Predictions, written before the runs

1. **Both cues activate KCs above 0.5%.** The olfactory route is the one the KCs are built for: the median olfactory KC needs its
   projection neurons at about 38 Hz, against about 150 Hz for the median visual KC.
2. **Separation passes**, with measured Jaccard < 0.2, well under the 0.5 limit. The wiring proxy gives 0.008.
3. **Sparseness fails high for at least one cue** (> 15% of KCs), because APL feedback inhibition did not contain KC firing in the
   earlier sweep (2026-12-13) and nothing else limits it.
4. **The quiet-network criterion fails for both cues, in at least 2 of 3 seeds.** ORNs put more efficacy onto the antennal-lobe local
   neurons (174,145 units) than onto the projection neurons (138,290), and the cholinergic LN -> LN loop among those local neurons is
   what carries the runaway (2026-12-14, 2026-12-19).
5. **Overall: gate 1 fails, on the network state rather than on the cue code.** That is the opposite failure from the visual cues,
   which failed because almost nothing reached the KCs.

## Stopping rule for this reopening

If prediction 4 holds, **stop and record it.** Do not cut the LN -> LN edges, raise APL inhibition, or lower the cue rate to make the
criteria pass: each of those was already shown to be a per-loop fix without physiological grounds (2026-12-13, 2026-12-14, 2026-12-21).
Reaching a pass that way would be fitting the gate. A further run needs a new preregistration and a uniform, published mechanism.
