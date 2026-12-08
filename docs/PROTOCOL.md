# Flyjack protocol v0: blackjack choice conditioning in the doomfly brain model

Status: **pre-registered, not yet run as a learning experiment.** Written before any
training run. Changes after the first interpretable run must be recorded as a new
protocol version; earlier versions and their results are kept.

## Question

Can the doomfly full-connectome model, with its dopamine-gated KC→MBON11
plasticity, learn to choose HIT or STAND differently for two blackjack hand
classes, measurably better than matched controls?

This is **two-cue choice conditioning presented as blackjack**. It is not a test of
whether a fly can read cards, add card values or play blackjack strategy.

## What is measured, inferred, chosen and unresolved

| Kind | Item |
|---|---|
| Measured | MaleCNS v1.0 wiring (all 166,700 retained neurons, 25,582,938 edges, none removed); blackjack rules and card order (engine at a recorded commit) |
| Inferred | Photoreceptor display coordinates and colour proxies (doomfly); MBON11 → descending-neuron influence (static propagation index) |
| Chosen | Hand classes and cue images; decoder cells; timing; punishment current and duration; thresholds of the gates; sample sizes |
| Unresolved | Graded photoreceptor/KC/APL physiology; receptor effects of dopamine beyond the KC→MBON11 rule; whether any MBON11 path can drive action choice |

## Task

- Engine: the unmodified blackjack engine from `~/claude/blackjack/engine`, bundled at
  setup (`bridge/build.sh`); commit and source digest recorded in every run.
  One deck, dealer stands on soft 17, peeks, blackjack pays 3:2.
- Fixed table procedure (not fly decisions): bet the minimum; decline insurance and
  even money; never double, split or surrender; refill the bankroll when it cannot
  cover the minimum bet.
- The fly decides every HIT/STAND. No policy, telemetry or rule overrides it.
- Hand classes, computed by the table: **LOW** hard 4–11 (HIT never worse),
  **HIGH** hard 17–20 (STAND best against every upcard), **MID** everything else.
- Stimulus: one full-frame image per class, identical to doomfly's controlled cues.
  Default v0: LOW = left blue half-field, HIGH = right blue half-field, MID = white.
  The cue set must be confirmed by the vision gate before training.

## Trial timing (neural time)

| Window | Default | Content |
|---|---|---|
| Inter-trial | 200 ms | black |
| Decision | 500 ms | class cue; decoder counts spikes |
| Between decisions | 200 ms | black |
| Outcome | 1,000 ms | last cue stays on; punishment, if any, in its first 200 ms |

Integration stays at 0.1 ms; no steps are skipped.

## Reinforcement

A lost hand with at least one decision delivers +4 mV-equivalent current to the two
PPL101 cells (11327, 11900) for 200 ms, as in doomfly live training. Wins and pushes
deliver nothing. Reward plasticity is not modelled. Earlier decisions in a hand
receive only what remains of their 1 s eligibility trace; credit assignment is
deliberately not engineered.

## Decoder

Two readout populations named by body ID, chosen **before training** from the step 2
wiring check (`flyjack.wiring`) and held fixed. HIT iff summed HIT-population
spikes exceed STAND-population spikes in the decision window; a tie is recorded as
no response and played as STAND. If no descending pair receives an
action-differential MBON11 influence, the experiment is not run: changed
KC→MBON11 weights could not alter choices.

## Arms and controls

All arms play identical seeded shoes. Evaluation: learning off, weights frozen, no
punishment, held-out seeds.

- **naive**: evaluation only.
- **plastic**: training with punishment after losses.
- **frozen**: same training and punishment, plasticity off.
- **shuffled**: plasticity on; the plastic arm's own punishment flags, permuted by
  hand with a fixed seed. Delivered dose is checked; a mismatch is logged.
- **reset**: plastic training, then learned efficacies erased before evaluation.

## Gates (must pass before training)

1. Vision gate (`flyjack.gates`), on the task cues: each of LOW and HIGH activates
   0.5–15% of KCs, LOW/HIGH active-KC Jaccard overlap < 0.5, KC activity in the last
   recovery second ≤ 2 × baseline + 50 spikes.
2. Conditioning gate: doomfly's conditioning `development_gate` is true.
3. Decoder: an action-differential path exists (above).
4. Operant capacity: the plastic site must be able to change a cue's response
   differently depending on the action taken. The doomfly v6 rule cannot: its KC
   eligibility is cue-only, with no action or postsynaptic term, and there is one
   punishment-only compartment. `scripts/valence_check.py` shows that such a site
   with any fixed decoder drives every cue to the same action (D ≈ 0). Passing this
   gate needs a new, separately validated model version, for example a cue×action
   conjunctive input at the plastic synapses or a second compartment whose output
   has the opposite action effect, with action-contingent reinforcement. Which of
   these exists in the fly is unresolved.

The runner refuses to train without (1) and (2) unless `--diagnostic` is given;
diagnostic runs are labelled non-interpretable in their manifest and analysis.

## Analysis

Primary measure, per arm, on evaluation decisions:
D = P(HIT | LOW) − P(HIT | HIGH). Learning is supported only if the run is
interpretable, D(plastic) − D(frozen) and D(plastic) − D(shuffled) each have a 95%
bootstrap lower bound above zero (hands resampled), and D(reset) − D(naive) has a
95% interval including zero. Secondary: mean result per hand in bets.
Replication on independent seeds is required before any claim beyond "this run".
Changed weights, punishment counts and long runtimes are never evidence alone.

## Sample size (v0 defaults)

Training 1,000 hands; evaluation 2 seeds × 500 hands; about 2.2 LOW/HIGH decisions
per 3 hands. These are pilot sizes to estimate effect and variance, not a powered
study; the power analysis is redone from pilot variance.
