# Results log

Newest first. Every run is kept, including failures.

## 2026-12-26 — The dark activity is entirely the lamina bias: with it off and tonic currents off, the network is exactly silent (diagnostic only, no model change)

Question: doomfly uses the Shiu et al. 2024 parameterisation exactly, and that model states "The baseline firing of each neuron in
our model is 0 Hz", yet doomfly's dark network fires about 267,000 spikes/s with no input. Is that caused by the currents doomfly
adds, or by the extra graph (optic lobe and VNC, neither of which Shiu et al. include)? Stopping rule reopened by the user for this
run. doomfly `a568b66`, v6 calibrated brain, 3 s dark, weights frozen, 4 conditions x seeds 1-3. Preregistration hashed before any
run, with driver, log, runs and verdict: `outputs/diagnostics/2026-12-26-zero-current-dark/`.

### Parameter comparison (reading only, full text via NCBI E-utilities)

Shiu et al. 2024, *Nature* ([PMC11446845](https://pmc.ncbi.nlm.nih.gov/articles/PMC11446845/)) against doomfly: V_rest = V_reset =
−52 mV, V_threshold = −45 mV, T_refractory = 2.2 ms, membrane tau 20 ms, synapse tau 5 ms, spike delay 1.8 ms, and **W_syn =
0.275 mV**, their single free parameter, which is doomfly's `doom/prepare.py:23` factor. **Every constant matches.** The
differences are that doomfly adds currents (lamina bias 12, MBON 9.87, DAN 11.3125, KC rest −60 with adaptation; v7 adds a medulla
current) and runs a larger graph: Shiu et al. model the FlyWire **central brain only**, 125,000 neurons; the strings "optic lobe"
and "ventral nerve cord" do not occur in their paper.

### Results: total spikes in the last 0.5 s of 3 s dark

| Condition | Lamina bias | Tonic | Seeds 1-3 | Cells firing | Of which optic-lobe intrinsic |
|---|---|---|---|---|---|
| `v6` | 12 | on | 133,498 / 133,577 / 133,717 | 7,963-7,976 | 133,284-133,503 (99.8%) |
| `notonic` | 12 | **off** | 133,441 / 133,520 / 133,660 | 7,959-7,972 | same |
| `nobias` | **0** | on | 57 / 57 / 57 | 4 | 0 |
| **`zero`** | **0** | **off** | **0 / 0 / 0** | **0** | 0 |

KCs and the VNC fire 0 spikes late in every condition; descending neurons fire 21-23 with the bias on, 0 without.

### Verdict

**The connectome and the published parameters do not self-ignite. All of doomfly's dark activity is the lamina bias.** With the bias
and the tonic currents off, the network is exactly silent: 0 spikes from 0 cells, in 3 of 3 seeds, matching Shiu et al.'s stated
0 Hz baseline. Removing the tonic currents alone changes the late total by 0.04%. Removing the bias alone leaves 57 spikes from the
4 tonic cells.

### Predictions

All four held: `zero` silent 3/3; `nobias` under 5% of v6; `notonic` active and within 2x of v6; `v6` reproducing about 26,700
spikes per 100 ms, matching the 2026-12-26 no-cue runs.

### Interpretation

- **The extra graph is not the cause.** The optic lobe and VNC that Shiu et al. omit are in this graph and are silent without drive.
  This removes the hypothesis raised earlier today that the larger connectome sustains activity by itself.
- **The cause is a compensation, and it is hard to remove.** Photoreceptors are histaminergic, so every photoreceptor output edge is
  inhibitory (2026-12-15) and light can only *reduce* activity. A tonic lamina baseline is what gives light something to reduce. The
  bias of 12 was added for that, and it alone produces about 267,000 spikes/s, 99.8% of it in optic-lobe intrinsic cells. **Switching
  it off makes the model silent, which also makes it blind.** So this is not a fix; it is a statement of the trap.
- **This bears on finding 2 but does not settle it.** It shows what the dark activity is, not that the latching is caused by it. The
  runaway and the precursor were measured on networks carrying this bias, and the precursor needed the v7 medulla current on top.
  Whether a model that encodes light some other way still latches is untested.
- **It does revise how the earlier loop results should be read.** "Several recurrent circuits hold themselves on" (2026-12-21) was
  measured on a network already flooded with about 133,000 spikes per 0.5 s of standing optic-lobe activity, not on a quiet one.
- **Limits.** 3 seeds, 3 s, dark only, v6, one host. KC rest and adaptation were left in place; both reduce KC excitability. "Silent"
  here is the absence of spikes, not a demonstration that the model is stable under input.

### Next time

Nothing is running and no brain is loaded. No further runs under the stopping rule unless the user reopens it again.

1. **The question this sharpens:** can this model encode light without a standing current, for example with graded optic-lobe units
   (2026-12-15), sign-inverting input, or a baseline small enough not to flood the optic lobe? That is the same model question as
   before, now with evidence that the standing current is the thing to remove.
2. Findings 1 and 3 are untouched. Gate 4 still blocks any learning experiment.

## 2026-12-26 — Odour cues fail the gate on all four criteria: the two cues drive almost the same KCs, because the runaway overwrites the odour code (stopping rule reopened for this run, then applied again)

The user reopened the 2026-12-21 stopping rule on 2026-12-26 for this run. doomfly `a568b66`, **v6** calibrated brain, no engine
change; odour delivered through the existing `stimulation` argument, screen black throughout. Preregistration, hashed before the
runs, with driver, sweep, logs, per-run records and verdict: `outputs/diagnostics/2026-12-26-olfactory-cue-gate/`. Sources for the
drive, which arrived after launch: `sources.md`. 9 runs: cues A, B and no-cue, seeds 1-3, 6 s each.

### Drive calibration (sweep, run before the gate runs)

**The model has no low ORN rate.** Output jumps from silence to 44 Hz between currents 6 and 8; achievable rates are {0, 44, 57, 68} Hz.

| ORN current | ORN Hz | ALPN Hz | ALLN Hz | Total spikes per 100 ms |
|---|---|---|---|---|
| 0, 2, 4, 6 | 0 | 0 | 0 | 26,773 |
| **8 (used)** | **44.2** | **142.3** | **190.9** | **95,820** |
| 12 | 68.4 | 150.5 | 196.0 | 106,419 |

Cue current 8 was chosen because 44.2 Hz is the only achievable rate inside the measured "typical evoked, below 50 spikes/s" band
(Wilson 2013, full text). Spontaneous current 0 was forced: real ORNs fire at about 8 Hz with no odour, and this model cannot
produce it, so the lead-in and recovery windows are **not physiological**.

### Results

| Measure | Cue A, seeds 1-3 | Cue B, seeds 1-3 | No cue | Criterion |
|---|---|---|---|---|
| KCs active in cue | 40.6, 40.5, 40.4% | 40.3, 41.5, 40.9% | 0% | 0.5-15% — **fail** |
| **A vs B KC Jaccard** | **0.899, 0.903, 0.891** | | — | < 0.5 — **fail** |
| KC spikes, last recovery second | 8,753, 8,895, 9,164 | 9,011, 8,894, 9,108 | 0, 0, 0 | <= 2 x baseline + 50 — **fail** |
| Total spikes, last recovery second | ~790,000 | 790,000-816,000 | 267,568-267,697 | <= 1.05 x baseline — **fail** (2.95x) |

### Verdict

**Gate 1 fails on all four criteria, in 3 of 3 seeds.** The decisive number is the overlap: **the two cues activate almost the same
KCs (Jaccard 0.90), where the wiring predicted almost disjoint sets (0.008, 2026-12-26).** The odour-specific code the connectome
offers is not what the network expresses.

### Predictions

1. **Held.** Both cues activate KCs above 0.5%: about 40%.
2. **Failed, and this is the finding.** Separation was predicted to pass with Jaccard < 0.2. It is 0.89-0.90.
3. **Held.** Sparseness fails high: about 40% against the 15% limit, for both cues.
4. **Held.** The quiet-network criterion fails for both cues in 3 of 3 seeds, at 2.95x the no-cue baseline.
5. **Failed as stated.** Gate 1 was predicted to fail on the network state but pass on the cue code. It fails on both.

### Interpretation

- **The runaway overwrites the cue code.** About 1,650 KCs fire whichever cue is given. The earlier visual runaway reached a
  closely matching state: 1,464 KCs (36%) and about 9,287 KC spikes in the last recovery second for right_blue (2026-12-08),
  against about 1,650 KCs (40%) and about 9,000 here. **The same end state is reached from a different sensory modality**, which
  supports the 2026-12-21 reading that the latching is general rather than a property of the visual path.
- **Changing the cue cannot fix finding 1 while finding 2 stands.** The visual cues failed because almost nothing reached the KCs;
  the odour cues fail because far too much does, and none of it is cue-specific. Both failures are downstream of the same unstable
  network. Finding 2 is therefore the blocking problem, not one of three parallel ones.
- **The wiring proxy was a poor predictor of the active code, by two orders of magnitude** (0.008 against 0.90). Static efficacy
  says which KCs could be addressed; it says nothing under runaway. Earlier wiring-only conclusions in this log should be read
  with that in mind.
- **The drive is harsher than a real odour in two ways now named with sources:** the lead-in is 8 Hz too quiet, and the cue is a
  step with no adaptation and no 100-300 ms rise to peak (`sources.md`). A gentler, adapting cue from a non-silent baseline is a
  different experiment, and would need the engine to produce sub-44 Hz ORN rates at all.
- **Limits.** 3 seeds, one host, one cue rate, one cue size (6 glomeruli), 6 s runs, v6 only. The cue sets were chosen by a fixed
  rule from the wiring, not from any odour. No claim is made about flies.

### Stopping rule: applied

The preregistration said that if prediction 4 held, stop and record, and specifically **not** to cut the LN -> LN edges, raise APL
inhibition or lower the cue rate to make the criteria pass. Prediction 4 held in 3 of 3 seeds. **No further runs.** The question
this leaves is the one already stated on 2026-12-21: whether a single published, uniform mechanism removes the latching across the
whole network. That is a new model version with its own literature check and preregistration.

## 2026-12-26 — Odour cues: the olfactory route into the KCs is strong and gives distinct codes, but it drives the runaway circuit harder than the projection path (wiring only, no simulation)

Question (user, 2026-12-26): can odour cues replace the visual cues that fail the vision gate? doomfly `a568b66`, v6 calibrated brain,
read only. Script and output: `outputs/diagnostics/2026-12-26-olfactory-wiring/`. A measurement with no criterion and no
preregistration; the 2026-12-21 stopping rule is untouched, since nothing was simulated.

**The olfactory receptor neurons are in the graph.** 2,639 cells in 54 glomeruli, under class `olfactory` (not `ORN`, which matches
nothing). They can be driven with the existing per-cell current injection, the same mechanism as the PPL101 punishment, so no engine
change is needed to present an odour cue.

| ORN excitatory efficacy onto | Units |
|---|---|
| Antennal-lobe projection neurons (ALPN) | 138,290 |
| **Antennal-lobe local neurons (ALLN)** | **174,145** |
| Kenyon cells, direct | 0 |

Per glomerulus, KC input attributable in two steps (the share of each ALPN's input from that glomerulus, times its efficacy onto each KC):

| Glomerulus | ORNs | Attributable KC units | Max single KC |
|---|---|---|---|
| ORN_DP1m | 31 | 3,454 | 14.5 |
| ORN_DM1 | 74 | 3,364 | 14.9 |
| ORN_VA2 | 83 | 2,566 | 12.5 |
| ORN_DA1 | 204 | 2,194 | 12.6 |

Jaccard overlap of the top-200 KCs by attributable drive, between the six strongest glomeruli: **0.01 to 0.05**, against the gate's
limit of 0.5. Across all 54 glomeruli the median KC has 15.9 attributable units, against 36.9 units of total ALPN input for the median
olfactory KC (2026-12-14).

### Verdict

**Anatomically this is the pathway the visual route never was, and it has the one property the visual cues could not produce: different
odours address almost disjoint sets of KCs.** The median olfactory KC needs its projection neurons at about 38 Hz to fire, against
about 150 Hz for the median visual KC. But ORNs put **more efficacy onto the local neurons than onto the projection neurons**, and the
cholinergic LN → LN loop among those local neurons is what carries the runaway (2026-12-14, 2026-12-19).

### Interpretation

- **An odour cue feeds the runaway circuit head-on, and harder than it feeds the route to the KCs.** Finding 2 is therefore not
  bypassed by changing the cue; it is approached from the worst side. Whether a cue of a plausible size triggers the runaway is a
  simulation question this check cannot answer.
- **The overlap numbers are a wiring proxy, not the gate.** Gate 1 measures active KCs during a real cue, with APL feedback inhibition
  running. Static efficacy says which KCs *could* be addressed, not how many fire.
- **No KC reaches threshold from one synchronous volley** of attributable drive. That is expected rather than a failure: KCs are driven
  by sustained projection-neuron rates, not single volleys, and the attributable share dilutes the total ALPN input roughly in half.
- **Gate 4 still blocks the experiment** (2026-12-26, above). Even a clean olfactory KC code would not make a training run
  interpretable, because the v6 rule has no action term. Odour cues address finding 1 only.
- **It is a protocol change, not a repair.** The cue is engineered either way, so two odours are no less legitimate than two colour
  fields, but the fly would no longer look at anything, and `docs/PROTOCOL.md` would need a v1 with its own cue choice and gate.
- **Limits.** Efficacies come from the model's uniform rule. Two steps only; ORN → ALLN → ALPN → KC routes are not counted in the
  attributable drive. No source was checked for which glomeruli the two cue odours should activate, or at what rate ORNs fire.

### Next time

1. **The decision is whether to reopen the stopping rule.** If it stays closed, this entry stands as a wiring result.
2. **If reopened,** the first run is cheap and decisive: drive one glomerulus set in the dark under the gate protocol, and record KC
   activation, overlap with a second set, and whether the network runs away. That needs a preregistered rule, cue rates with a source,
   and a decision on what ORN firing rate an odour means.

## 2026-12-26 — Gate 4 candidates: both action-dependent rule forms solve the task abstractly; action-contingency is the necessary ingredient (abstract simulation, no brain model, no gate pass)

Question: do the two rule forms named in `docs/PROTOCOL.md` gate 4 (cue×action conjunctive eligibility; two compartments with
opposite action effects and action-contingent reinforcement) give D > 0, where the v6 rule gives D ≈ 0? Abstract simulation only,
extending `scripts/valence_check.py`: same hand generator, same credit assignment (only the last decision of a lost hand), 200,000
hands, 5 seeds. Rules and predictions written and hashed before the run: `outputs/diagnostics/2026-12-26-operant-rules/`
(`operant_rules-prereg.md`, `prereg.sha256`, `operant_rules.py`, `operant_rules.log`). No brain was loaded; no simulation was run,
so the 2026-12-21 stopping rule is untouched.

| Mode | Action term | D (mean of 5 seeds) | P(HIT) LOW / MID / HIGH, seed 3 | Return per hand |
|---|---|---|---|---|
| none | — | +0.00 | 0.50 / 0.50 / 0.50 | −30.3% |
| valence (v6), punished cue → HIT | none | −0.02 | 0.99 / 1.00 / 1.00 | −64.3% |
| valence (v6), punished cue → STAND | none | −0.00 | — | −15.9% |
| **conjunctive** | eligibility tagged by the action taken | **+0.61** | 0.99 / 0.56 / 0.37 | −23.3% |
| **twocomp** | depression of the taken action's compartment | **+0.48** | 0.98 / 0.50 / 0.50 | −28.3% |
| twocomp_noaction (control) | both compartments depressed equally | +0.00 | 0.50 / 0.50 / 0.50 | −30.3% |

Optimal is D = +1.00 (HIT at LOW, STAND at HIGH). Seed-to-seed spread is ≤ 0.02 for every mode.

### Verdict

**Both rule forms work; neither needs reward, only punishment that knows which action was taken.** The control pins down why: with
the action term removed, the two-compartment rule collapses to D = 0.00, exactly matching no learning. Action-contingency, not the
number of compartments, is what the v6 rule lacks.

### Predictions

1. **Held.** conjunctive ≥ +0.30: +0.61.
2. **Held.** twocomp ≥ +0.30: +0.48.
3. **Held.** twocomp_noaction |D| ≤ 0.10: +0.00.
4. **Held.** valence |D| ≤ 0.10: −0.02 (replicates 2026-12-07 at new seeds).
5. **Failed.** Not every rule with |D| ≤ 0.10 beats the `none` return. The v6 rule mapped to HIT returns −64.3%, twice as bad as
   no learning. The 2026-12-07 figure (−15.2%) was the STAND mapping, the favourable one of the two.

### Interpretation

- **Return is still not evidence, in both directions.** The best return of any arm here (−15.9%) belongs to a rule with D = 0, and the
  worst (−64.3%) to the same rule under the other mapping. A rule that learns nothing can look like the best or the worst performer.
- **Most of D comes from LOW.** The two-compartment rule never moves HIGH off 0.50. That follows from the credit assignment the protocol
  deliberately keeps: hitting at LOW moves the hand to MID, so HIGH is the credited cue only when the player stands there. A rule form
  can pass this check while still learning only half the task.
- **This is not a gate 4 pass, and it does not reopen the project.** It shows the rule form is capable in an abstract simulation with
  stochastic choice. It does not show the fly has such a rule, that it can be built in the doomfly engine, or that it works with the
  deterministic spike decoder the protocol specifies.
- **Limits.** Choice is stochastic here, which supplies the exploration an action-dependent rule needs; the real decoder compares spike
  counts and is deterministic. No noise, no eligibility decay, one learning rate (0.002), one hand generator. Where such a rule sits in
  the fly (conjunctive KC input, or paired compartments of opposite valence) was not checked against any source.

### Next time

1. **If this line is followed up,** the open question is biological, not computational: is there evidence for action-contingent
   reinforcement at KC → MBON synapses, or for paired compartments driving opposite actions? That needs a literature check before any
   doomfly version.
2. **Exploration needs its own answer.** With a deterministic decoder, nothing varies the action for a given cue, so no action-dependent
   rule can sample the alternative. That is a second unresolved requirement, separate from the rule.
3. Findings 1 and 2 (vision, no stable resting state) are untouched by this.

## 2026-12-26 — T4/T5 motion output barely reaches the cells that feed the KCs, so HRC filtering wouldn't fix the vision gate (wiring only, no simulation)

Question: could Hassenstein-Reichardt correlator (HRC) filtering, as in Behnia et al. 2014 (`docs/PHYSIOLOGY.md`), improve the results?
doomfly `a568b66`, v6 calibrated brain, read only. Script and output: `outputs/diagnostics/2026-12-26-t4t5-kc-wiring/`. A measurement
with no criterion and no preregistration. The simulation stopping rule of 2026-12-21 still applies; nothing was simulated.

Method: for the visual cells with excitatory synapses onto KCs, the share of their input that traces back to a source in exactly 1, 2 or 3
steps, averaged with each cell weighted by its efficacy onto KCs. Shares ignore sign, so they show reach, not activity.

| Steps back | From T4/T5 (13,580 cells) | From Mi1, Tm3, Tm1, Tm2 (7,370 cells) | Reference: T4/T5 onto HS/VS |
|---|---|---|---|
| 1 | 0.01% | 0.09% | 79.2% |
| 2 | 0.38% | 1.48% | 20.3% |
| 3 | 0.95% | 3.30% | 16.4% |

### Verdict

**T4/T5 have no direct synapses onto KCs, and supply under 1% of the input to the visual cells that do, at each of 1–3 steps.** The
HS/VS reference shows that the method finds a strong T4/T5 target where one is known.

### Interpretation

- **The task cues don't move.** A basic opponent HRC with linear inputs gives zero for a static half-field switched on or off, so it
  can't tell LOW from HIGH (argument from the equations, not a run).
- Moving cues would give an HRC a signal, but they change the protocol, and the route to the KCs stays weak.
- The four medulla types reach further than T4/T5, but their share is small too. Imposing their recorded responses would bypass the early visual
  path; whether that drives any KC is untested, and it couldn't count as passing the light-step benchmark.
- An HRC doesn't address the other blocks: weak visual input per KC, no stable resting state, and a learning rule with no action term.
- **Limits.** Efficacies come from the model's uniform rule. Routes longer than 3 steps weren't measured. A small share doesn't prove
  that a path can't matter.

## 2026-12-21 — Loop cuts: the precursor is several loops, not one; DNg33 and the central complex each hold themselves (diagnostic only, no model change)

doomfly `v7-medulla-baseline`, driver `doom_learning_v7/loop_cuts.py` (on top of 36e7612). Rule, predictions and hashes, written before any
run, with logs, `runs.jsonl` and `verdict.json`: `outputs/diagnostics/2026-12-21-v7-loop-cuts/`. Raw spikes stay in doomfly, untracked:
`outputs/doom-learning/physiology-v7/loop-cuts/`. State started as in the entry below (LN → LN edges cut, current for 1 s); at 1 s the
current goes off and a set of loops is cut in memory; 2 s more. Seeds 1–3, all 7 sets, 21 runs.

- **pair:** DNg33 → DNg33, 2 edges. **cx:** central complex → central complex, 439,500 edges. **neck:** brain–VNC, 817,529 edges.
- **Checks passed:** each first second equals the stored run; for seed 1, a restored branch with nothing cut equals the stored run to 3 s.
- **Driver bug, fixed after seed 1:** seed 1's last cuts were still in place when seed 2 started. The first-second check stopped the job.
  The fix restores the weights before each seed; rule and predictions unchanged. Seed 1's runs restore weights per branch, so they stand.
  Original driver (`loop_cuts-prereg.py.txt`) and amended hash are kept.

### Verdict

**DNg33 holds itself. The central complex holds itself. The VNC is unclear. No set of cuts meets the rule for a quiet network.**

Seeds on (of 3), and total activity against the quiet dark run, at 2.5–3.0 s:

| Cut | DNg33 | Central complex | VNC + ascending | Total / quiet |
|---|---|---|---|---|
| pair | 0 | 3 | 3 | 1.27–1.30 |
| cx | 3 | 0 | 3 | 1.06–1.37 |
| neck | 3 | 3 | 0 | 1.22–1.24 |
| pair + cx | 0 | 0 | **1** | 1.01, 1.01, 1.17 |
| pair + neck | 0 | 3 | 0 | 1.23–1.25 |
| cx + neck | 3 | 0 | 0 | 1.00, 1.01, 1.07 |
| all three | 0 | 0 | 0 | 1.00, 1.01, **1.051** |

All three cuts miss the 5% limit by 0.1 points in one seed. The rule isn't relaxed: no quiet set.

### Predictions

1. **Held.** DNg33 holds itself.
2. **Held.** The central complex holds itself.
3. **Failed.** The VNC was predicted off with pair + cx cut. It was on in 1 of 3 (seed 1, where it died down and came back several times).
4. **Failed.** pair + cx was predicted to be a quiet set. It isn't, though no single cut is quiet, as predicted.

### Exploratory (written after the verdict; `explore_residual.py.txt`)

- **A further loop inside the VNC:** in 2 of 3 seeds, about 2,300 spikes per s stay on in the VNC with the neck cut, whatever else is cut,
  mostly flight motor neurons (DLMn, DVMn) and IN19B040. It is below the threshold for "on".
- With the pair cut, DNg33 still fires at 104–142 spikes per s from other input, and at 40–46 with the neck cut as well.
- The central complex goes from about 24,000 spikes per s to near 0 within 200 ms of its cut.

### Interpretation

- **There is no single loop to fix.** Together with the antennal lobe, at least three separate circuits latch on in this model: antennal-lobe
  local neurons, DNg33 and the central complex; the brain–VNC loop and a flight motor loop probably do too.
- **That points to something general** (inference, not tested): recurrent excitation that is too strong, or lacks what ends activity in the fly
  (adaptation, synaptic depression, graded inhibition), rather than one wrong connection.
- **Not all of it is necessarily wrong.** The compass loop is expected to hold activity in the fly. No evidence here says so for DNg33:
  its two-cell loop rests on predicted transmitter and a uniform synapse strength.
- **Limits.** 3 seeds, 2 s, one host, LN → LN edges cut, lamina bias on. The central-complex cut removes all its internal edges, inhibition too.

### Stopping rule (agreed with the user on 2026-12-21, before these runs)

If the loop cuts don't lead to a fix supported by physiology, stop and write up the negative result. **It applies:** the cuts show several
loops and no physiological basis for changing any of them. (The message of commit 838ddb0 says the rule was already in this file; it was
added only here.)

### Next time: continue from here

Nothing is running and no brain is loaded. All gates still fail. No more simulations under the stopping rule unless the user reopens it.

1. **Write up the negative result:** what the model can't support (vision, conditioning and operant gates; no stable dark state) and the evidence.
2. **If reopened,** the question is general: does a published, uniform mechanism (for example spike-frequency adaptation in all cells, not only
   KCs) remove every latch while keeping the responses? That is a new model version with its own literature check and preregistration.

## 2026-12-21 — The dark precursor holds itself up: it stays on in 8 of 8 runs after the medulla current is switched off (diagnostic only, no model change)

doomfly `v7-medulla-baseline`, driver `doom_learning_v7/current_off.py` (on top of be484df). Rule, predictions and hashes, written before any
run, with log, `runs.jsonl` and `verdict.json`: `outputs/diagnostics/2026-12-21-v7-current-off/`. Raw spikes stay in doomfly, untracked:
`outputs/doom-learning/physiology-v7/current-off/`. Dark, d = 0, cholinergic LN → LN edges cut (blocks ignition); current 12 for 1 s, then
0 for 2 s with no reset. Current on all four types (seeds 1–5) or on Mi1 only (seeds 1–3).

### Verdict

**Self-sustaining** (on after the switch in 5/5 four-type runs). **Mi1 alone is sufficient** with the edges cut (on before it in 3/3), which
settles the "unclear" below. Both validity checks passed: the four-type runs equal the stored cut runs for the first 1 s, and in every
run the driven types fell below 10% of their rate (Mi1 and Tm3 to 0).

| Spikes per s | Before (0.5–1.0 s), 8 runs | After (2.5–3.0 s), 8 runs | Current 0 from the start (stored) |
|---|---|---|---|
| VNC + ascending | 17,052–20,796 | 15,570–25,112 | 0 |
| Central complex | 22,434–24,168 | 23,096–24,374 | 0 |
| DNg33 | 400–404 | 398–402 | 0 |
| Precursor | on 8/8 | **on 8/8** | off |

All three predictions held: 5/5 on after; Mi1 sufficient and on after in 3/3; no KC ignition.

### Interpretation

- **The dark network has two states under the same input:** silent in these groups, or in the precursor. The medulla current only
  triggers the second. There is no sign of decay over the 2 s (per 100 ms, in `runs.jsonl`).
- **So a smaller or shorter medulla current doesn't remove the fault.** It could at best avoid the trigger. Any input that reaches
  the same cells, such as a cue, can switch the state on.
- **It looks like v6's precursor after cues:** total activity afterwards is 34–37k spikes per 100 ms against 26.7k in the quiet dark,
  about 1.3× (1.27–1.40), with matching group rates. The medulla current is a second way into a v6 fault.
- **What may hold it** (from the 2026-12-13 v6 cuts, not tested here): with all brain–VNC edges cut, DNg33 still kept firing at about 385 Hz
  total, and in one of three cues the central complex came on without the VNC. There may be more than one loop.
- **Limits.** 2 s, one host, LN → LN edges cut, lamina bias still on. Sustained activity isn't wrong in itself (central-complex cells can
  persist in the fly); a state that never decays, triggered in the dark, isn't a usable rest state here.

### Next time: step 1 done, see the entry above

Nothing is running and no brain is loaded. All gates still fail. Lamina and medulla tuning stays paused.

1. **Find which loop holds the state.** Start it as here (current for 1 s, then off), then cut edges at the switch: brain–VNC, recurrence within
   the central complex, inputs to DNg33, and combinations. Score VNC, central complex and DNg33 separately, since each may hold itself.
   Check the wiring first (signs, strengths and transmitter of the recurrent edges), then write the rule and predictions.
2. **Then the physiology of that loop,** before any model change. A cut is a probe, not a fix.
3. **Physiology:** read Yaksi & Wilson 2010 and Huang et al. 2010 in full before any change to the LN → LN edges.

## 2026-12-21 — Which medulla type drives the dark precursor: Tm3 alone is enough, Tm1 and Tm2 are not, none is necessary (diagnostic only, no model change)

doomfly `v7-medulla-baseline`, driver `doom_learning_v7/medulla_types.py` (on top of d00b15a). Rule, predictions and hashes, written before
any run, with log, `runs.jsonl` and `verdict.json`: `outputs/diagnostics/2026-12-21-v7-medulla-types/`. Raw spikes stay in doomfly,
untracked: `outputs/doom-learning/physiology-v7/medulla-types/`. Dark, d = 0, current 12 on one type or on all but one, noise seeds 1–3,
up to 3 s; runs stop 50 ms after ignition. Validity check passed: all-on and all-off equal the stored runs for the first 300 ms.

### Verdict

| Current on | Precursor (3 seeds) | Ignited | Rule |
|---|---|---|---|
| Tm3 only | on, on, on | 1/3 | **sufficient** |
| Mi1 only | on, unscored, unscored | 2/3 | unclear |
| Tm1 only | off, off, off | 0/3 | **not sufficient** |
| Tm2 only | off, off, off | 0/3 | **not sufficient** |
| All but Mi1 | on, unscored, unscored | 2/3 | unclear |
| All but Tm3 | on, on, unscored | 2/3 | unclear |
| All but Tm1 | on, unscored, unscored | 3/3 | unclear |
| All but Tm2 | on, on, unscored | 2/3 | unclear |

"Unscored" means ignited before 300 ms, too early for the preregistered window: 8 of 24 runs. "Necessary" needed the precursor off in
3/3, and every all-but-one condition has at least one run with it on, so **no type is necessary by the rule**. "Not necessary" needed
on in 3/3, so that label isn't earned either.

### Predictions

1. **Not met as written.** Precursor on in 3/3 of every all-but-one condition: all 6 scored runs are on, but 6 are unscored.
2. **Held.** At least one type is sufficient (Tm3).
3. **Held where it can be scored.** The 6 ignited runs with a score all had the precursor on; the other 8 ignited runs are unscored.

### Exploratory (written after the verdict; `explore_unscored.py.txt`)

In 7 of the 8 unscored runs there is a short stretch from 100 ms to 50 ms before ignition (20–120 ms). All 7 are at full precursor level
there (VNC 16–25k, central complex 21–26k, DNg33 400), with no KC spikes. The eighth ignited at 130 ms. So **Mi1 alone probably
suffices too** (3 of 3 with this window), but that is not the preregistered result.

### Interpretation

- **Either ON type seems enough; neither OFF type is.** With only Tm3 driven Mi1 is silent, and the reverse, so neither works through
  the other. Tm1 and Tm2 fire strongly (27–34k spikes per s) while the VNC, central complex and DNg33 stay at 0.
- **The precursor looks all-or-none.** It has about the same level with one type driven as with four, as if the medulla switches on a
  state that then keeps its own level. Whether it stays on without the current is not tested.
- Removing the current from one type won't give a quiet dark network. Removing it from both Mi1 and Tm3 might, but those are the
  cells that need a baseline for the light-off response.
- **Limits.** 3 seeds; ignition counts can't rank types. The current is a stand-in, not physiology. The route is not shown.

### Next time: steps 1 and 2 done, see the entry above

Nothing is running and no brain is loaded. All gates still fail. Lamina and medulla tuning stays paused.

1. **Does the precursor sustain itself?** Turn the current off after 1 s and see whether it persists. If it does, the fault is a
   self-sustaining loop (probably the VNC loop of 2026-12-13) and the medulla is only a trigger. Rule and predictions first.
   Use the cholinergic LN → LN cut in these runs: it blocks ignition, so no run is lost to an early jump.
2. **Optional, in the same batch:** Mi1 only, seeds 1–3, with that cut, to settle the "unclear".
3. **Then the route** from Tm3 and Mi1 to the central brain and VNC (first cells to fire after start-up, then cuts).
4. **Physiology:** read Yaksi & Wilson 2010 and Huang et al. 2010 in full before any change to the LN → LN edges.

## 2026-12-19 — Antennal-lobe cut in the dark: the v7 runaway needs the cholinergic LN → LN edges, but the precursor stays on (diagnostic only, no model change)

doomfly `v7-medulla-baseline`, d00b15a (`doom_learning_v7/dark_cut.py`). Rule, predictions and hashes, written before any
run, with log and `runs.jsonl`: `outputs/diagnostics/2026-12-19-v7-dark-cut/`. Raw spikes stay in doomfly, untracked:
`outputs/doom-learning/physiology-v7/dark-cut/`. v7, d = 0, medulla current 12, APL ×1, 6 s dark, noise seeds 1–10, with the 16,465
cholinergic ALLN → ALLN edges at 0 in memory. Compared with the 10 stored uncut runs (3 s) of the medulla-current test.

### Verdict

**Necessary: 0 of 10 cut runs ignite, against 10 of 10 uncut** (one-sided Fisher p = 5 × 10⁻⁶). None ignites by 6 s either.
Validity check passed: every cut run equals its uncut run in every neuron until the first cholinergic LN spike (0.12–2.77 s).

| | Uncut, 3 s (stored) | Cut, 3 s | Cut, 6 s |
|---|---|---|---|
| Ignited | 10/10 | 0/10 | 0/10 |
| Active KCs | 1,389–1,497 | 0 | 0 |
| Precursor on | not scored | **10/10** | **10/10** |
| VNC + ascending, spikes per s | – | 15,854–19,042 | 15,322–25,126 |
| Central complex, spikes per s | – | 23,972–24,676 | 24,156–24,942 |
| DNg33, spikes per s | – | 400–404 | 400–404 |

All four predictions held: no ignition by 3 s, none by 6 s, precursor on in 10/10 at both times, and no partial run.

### Interpretation

- **The dark runaway in v7 and the cue-driven runaway in v6 need the same edges.** The medulla current opens another way into the same
  antennal-lobe loop.
- **The cut network is still not at rest.** The precursor runs at a steady level with no light. With the current at 0 these cells are
  silent. So this is not a state to calibrate on, as stated before the runs.
- In seed 1, VNC activity was higher at 6 s (25,126 against 15,854–19,042 at 3 s across runs). One run, not followed up.
- **Limits.** Necessity by lesion, on one host; 0/10 bounds the ignition probability within 6 s only below 26% (one-sided 95%). It doesn't
  show a physiological error in those edges, so it doesn't justify changing them.

### Next time: step 1 done, see the entry above

Nothing is running and no brain is loaded. All gates still fail. Lamina and medulla tuning stays paused.

1. **Find which medulla type drives the precursor:** dark runs at d = 0 with the current on one of Mi1, Tm3, Tm1 and Tm2 at a time, and on
   all but one, scored for precursor and ignition separately. The precursor is the earlier fault, and v6 has it after cues.
   - **Not written yet:** no driver, rule or predictions exist. Write and hash them before any run.
   - Proposed: 8 conditions × 3 noise seeds, 3 s each, so 24 runs, one at a time (1 CPU, no swap). Quiet runs take about 35 s,
     ignited ones about 140 s. Work from `~/doomfly`, branch `v7-medulla-baseline`.
   - Reuse: `medulla_dark.py` (`measure`, setting the current through `b.tonic`), `dark_cut.py` (`rates`, `PRECURSOR` thresholds).
   - Score the precursor **before** any jump: ignition raises VNC activity too. The all-on and all-off conditions are already
     stored for seeds 1–10 in `outputs/doom-learning/physiology-v7/medulla-dark/`.
2. **Physiology:** read Yaksi & Wilson 2010 and Huang et al. 2010 in full before any change to the LN → LN edges.

## 2026-12-19 — Review of the 2026-12-14 cuts against the v7 dark runaway (stored data only, no simulation)

Question: do the antennal-lobe cuts made in v6 after cues carry over to v7, which runs away in the dark? Script and output:
`outputs/diagnostics/2026-12-19-dark-runaway-route/` (read-only, exploratory, on the saved d = 0 spikes of the entry below).

### What the earlier cuts established (v6, right_blue, blue and horizontal, one seed each)

| Change | Plateau after |
|---|---|
| Cholinergic LN → LN edges cut (16,465), APL ×1 and ×3 | 0 of 3 cues |
| Same edges × 0.25 / × 0.5 / × 0.75 (APL ×3) | 0 / 1 / 3 of 3 cues |
| lLN1_bc output cut; ambiguous-sign LNs flipped (APL ×3) | 3 of 3; 2 of 3 |
| All brain–VNC edges cut (APL ×3) | 1 of 3 |

They left two gaps: a 1.3× precursor state (VNC loop and central complex) that survives the cut, and no physiological reason to
change the LN → LN edges (full texts of Yaksi & Wilson 2010 and Huang et al. 2010 not read).

### What the stored v7 runs show

- **The same antennal-lobe stage.** In all 11 runs with the current, the cholinergic LNs go from at most 2 spikes per 10 ms to over
  250 within about 40 ms around the jump, at or just before the projection neurons. In the 8 runs with a usable quiet stretch they
  fire nothing before it. KCs follow.
- **The "quiet" v7 state is not quiet.** Before the jump, in those 8 runs, VNC and ascending cells fire 17–21k spikes per second, the
  central complex 21–24k and DNg33 about 400. These match the 1.3× precursor levels (18–20k, 22–24k, about 385). With the current at 0,
  all these groups are silent in all 11 runs.
- So the medulla current seems to hold v7 in the precursor state from the start, and the antennal lobe then ignites from it at a random
  time. This is ordering, not cause.

### What follows

- The LN → LN cut will probably stop the dark jump but leave the precursor on. The network would then still not be at rest, so
  **"no jump" is not enough to call the dark state healthy or to calibrate on it.**
- A cut is a probe. It doesn't justify a model change; the physiology is still missing.

### Next time: step 1 done, see the entry above

Nothing is running and no brain is loaded.

1. **Preregister and run the cut in the dark:** v7, d = 0, current 12, cholinergic LN → LN edges cut, noise seeds 1–10, compared with the 10
   stored uncut runs. Primary: KC ignition as below. Also score the precursor (VNC, central complex, DNg33) separately.
2. **Then the precursor:** which of Mi1, Tm3, Tm1 and Tm2 drives it, and by what route.
3. **Physiology:** read the two full texts before any change to the LN → LN edges.

## 2026-12-19 — The v7 medulla current makes the dark network run away: 10 of 10 with it, 0 of 10 without (diagnostic only, no model change)

doomfly `v7-medulla-baseline`, driver `doom_learning_v7/medulla_dark.py` (on top of 77900f5). Rule, predictions and hashes, written before
any run, with log and `runs.jsonl`: `outputs/diagnostics/2026-12-19-v7-medulla-dark/`. Raw spikes stay in doomfly, untracked:
`outputs/doom-learning/physiology-v7/medulla-dark/`. 3 s dark, d = 0, lamina bias 12; medulla current 12 (v7) or 0 (v6) on Mi1, Tm3,
Tm1 and Tm2; the same 10 noise seeds in both. Two unperturbed runs reproduced the stored runs exactly (first 2 s).

### Verdict

**Supported** (one-sided Fisher p = 5 × 10⁻⁶). Ignited means at least 10% of KCs active in the last 0.5 s.

| Medulla current | Ignited | Active KCs, last 0.5 s | Spikes per 10 ms, last 0.5 s | Jump time |
|---|---|---|---|---|
| 12 (v7) | **10/10** | 1,389–1,497 (34–37%) | 9,334–9,645; seed 10: 6,603, jumped late | 0.15–1.12 s; seed 10: 2.79 s |
| 0 (v6) | **0/10** | 0 | 2,666–2,677 | none |

All three predictions held: n12 ≥ 4; n0 = 0; of the unperturbed runs, only the one with the current ignited (at 0.92 s).

### Interpretation

- **The v7 working point is not usable as it stands.** With this current, the network falls into the runaway within 3 s in the dark.
- **The calibration target is contaminated** (the entry below said "probably"). The unperturbed d = 0 run that defines it ignited at
  0.92 s, and the target window is 1.0–2.0 s. The lamina biases for d = 7.5 and 10 were matched to a network in runaway.
- The light-step results since v7 was introduced need repeating on a quiet network before they are used. Their verdicts stay as records.
- d = 7.5 ignited in 6 of the same 10 seeds, against 10 here. Dark drive and lamina bias both differ, so this is only a description.
- **Limits.** 0/10 in 3 s only bounds the ignition probability below 26% (one-sided 95%), and v6 still runs away after some cues.
  The test doesn't show which of the four types matters, the route to the central brain, or whether a smaller current is safe.

### Next time: direction (b) chosen, see the entry above

Nothing is running and no brain is loaded. All gates still fail. Lamina and medulla tuning stays paused.

1. **Choose the direction (user's decision).** (a) Look for a smaller current that stays quiet: dark runs at, for example, 3, 6 and 9, same
   scoring. (b) Go after the runaway itself, which v6 also has after cues, starting with the antennal-lobe local neurons.
   Recommended: (b). A smaller current may only delay the jump, and cues would still set it off.
2. After either: recalibrate on quiet runs over several seeds, then repeat the light-step tests with new seeds.
3. Every later run should report total spikes and KC activity.

## 2026-12-19 — The dark "switch" is the network-wide runaway, with no light at all (diagnostic only, no model change)

doomfly `v7-medulla-baseline` 77900f5 (`darkstate.py`). Outputs: `outputs/diagnostics/2026-12-19-v7-dark-state/` (rules and hashes,
log, `analysis.json`, exploratory script and log). Raw spikes of every neuron (54 MB) stay in doomfly, untracked:
`outputs/doom-learning/physiology-v7/darkstate/`. 20 dark-only runs of 3 s at d = 7.5; seeds 1–10 reproduce the stored runs exactly.

### Verdict

**In 10 of 20 dark runs the whole network ignites, at 0.16–1.25 s, and stays ignited.** Activity goes from 0.54 to 1.03 million
spikes per second, and from 0 to about 1,500 of 4,064 KCs (37%) are active. The 3 Hz step in L3 is only a side effect.

**Correction:** the entry below calls this "two dark levels" depending on the start. All 20 runs start low; half then switch, one way.

### Preregistered result

1. **Held.** All held-out runs start low.
2. **Held.** No switched run returns to low.
3. **Not supported.** Types do ignite (2,178 of them), but the five candidates (AVLP076, AVLP078, AVLP434_a, CB0609, CB0677) are an
   artifact: the first five by alphabet in a 61-way tie at −325 ms. Their "onset" falls in the start-up burst (first 60 ms) of
   early-switching runs. My onset rule did not exclude that burst.
4. **Held formally, but uninformative.** The five marked the switch in 4/4 switched and 0/6 unswitched held-out runs. With 2,178
   types igniting together, almost any of them would. It says nothing about the source.

### Exploratory (written after seeing the runs)

- Aligned to the network jump in the five late switchers (seeds 3, 7, 9, 12, 15), almost everything ignites within about 30 ms.
  Among the earliest (median −20 ms) are the antennal-lobe local neuron lLN2P_c (9 cells, to 326 Hz) and five lateral-horn types.
- Extra spikes: 80% central-brain intrinsic; by class, AL projection neurons 18%, AL local neurons 15%, olfactory receptor neurons 4%.
  That resembles the 2026-12-13 plateau (16%, 14%, 4%), where lLN2P cells also ignited early.
- **No build-up:** no type is raised in all five runs 150–50 ms before the jump. At this resolution it looks like a chance trigger.

### What this means for earlier results

- **The v7 working point is unstable in the dark.** The same L3 step shows in the stored unperturbed runs: at about 1 s with d = 0
  and medulla current 12, but not with medulla current 0 (v6) in 2 s of dark. One run each, and read from L3 only. This suggests
  that the medulla current makes ignition possible (inference, not tested).
- **The calibration target is probably contaminated.** The d = 0 dark rates (1–2 s) were taken just after such a step, so
  the lamina biases for d = 7.5 and 10 were matched to a network that was probably in runaway.
- **The light-step benchmarks mix ignited and quiet networks.** Verdicts are unchanged as records, but the lamina and medulla
  comparisons need repeating on a network that stays quiet. Of the confirmation seeds, 7 and 9 ignited in the dark; 9 is the one that failed.

### Next time: step 1 done, see the entry above

Nothing is running and no brain is loaded. All gates still fail. **Pause lamina and medulla tuning until the dark network is stable.**

1. **Test whether the medulla current causes it:** dark-only runs at d = 0 with medulla current 0 and 12, same seeds, 3 s, scored by
   ignition (total spikes > 7,800 per 10 ms). Rule and predictions first. Note that no ignition in 3 s doesn't prove stability.
2. **Then test cause in the antennal lobe** with in-memory cuts (local neurons, as in the 2026-12-14 entries), in the dark.
3. Any later benchmark must report total spikes and KC activity, so that a runaway can't pass unnoticed.

## 2026-12-19 — Medulla confirmation at d = 7.5, k = 0.9, tau = 30: not confirmed, 4 of 5 (diagnostic only, no point adopted)

doomfly `v7-medulla-baseline`, driver `doom_learning_v7/medulla_confirm.py` (on top of 050597c). Rule, predictions and hashes, written
before any run: `outputs/diagnostics/2026-12-19-v7-medulla-confirm/`, with the outputs. 10 runs: new noise seeds 6–10, each
with antagonism and with k = 0, from the same starting voltages. Validity check passed: the dark part of every pair is identical.

### Verdict

**Not confirmed.** The rule needed 5/5 with antagonism; it got **4/5**. The control got 0/5. Seed 9 failed on Tm2 alone: its
light-off rate was 0.07 Hz *below* baseline, where it must be above.

| Type | Passes, antagonism | Passes, control | Onset − baseline, antagonism (Hz) | Offset − baseline, antagonism (Hz) | Offset − baseline, control (Hz) |
|---|---|---|---|---|---|
| Mi1 | 5/5 | 0/5 | +1.86 to +2.46 | −1.34 to −0.84 | +0.75 to +1.64 |
| Tm3 | 5/5 | 0/5 | +5.89 to +6.80 | −2.41 to −1.92 | +1.16 to +3.04 |
| Tm1 | 5/5 | 0/5 | −2.71 to −2.46 | +1.23 to +2.01 | −1.03 to −0.39 |
| Tm2 | **4/5** | 1/5 | −2.27 to −2.12 | **−0.07 to +0.66** | −0.88 to +0.44 |

### Predictions

1. **Failed.** Antagonism passes 5/5: it was 4/5.
2. **Held.** Control passes 0/5.
3. **Held.** Robust L1: 5/5 with antagonism, 0/5 in the control.
4. **Held.** L1, L2 and L3 together in at most 2/5: it was 0/5 (L2 4/5, L3 0/5).

### Interpretation

- **Mi1, Tm3 and Tm1 respond with the right signs in every antagonism run and in no control run**, with non-overlapping
  offset changes. This per-type reading was not the preregistered outcome.
- **Tm2's light-off response is too small to be reliable.** It was 0.02–0.91 Hz in the earlier five repeats too. Adding those
  gives 9/10 overall, but the rule was 5/5 on new seeds, and the earlier five are what selected this point.
- **The dark state has two levels at this bias** (corrected in the entry above: a one-way network-wide runaway)**.** Over seeds 1–10, L3 starts at about 37 Hz (seeds 1, 6, 8, 10) or 40 Hz (the
  other six); L2 and Mi1 shift with it. The d = 7.5 bias was calibrated on a run at the upper level. The one failure was at the
  upper level, but other upper-level seeds passed.

### Next time: step 1 done, see the entry above

Nothing is running and no brain is loaded. All gates still fail, so no run counts as learning.

1. **Find what sets the two dark levels** (about 37 or 40 Hz in L3). Use dark-only runs at d = 7.5 over many seeds, and compare spike
   counts per cell type between levels. Dark doesn't depend on k or tau, so one set covers them all. It may also explain the
   L2/L3 fluctuations that fail the lamina rule.
2. **Then calibrate the bias over several seeds**, and only then retest lamina and medulla, with new seeds.
3. Don't rerun this confirmation with more seeds or a looser Tm2 rule to turn it into a pass.

## 2026-12-19 — Antagonism robustness repeats: no robust pass; L1 transients hold in 20 of 20 runs (diagnostic only, no point adopted)

doomfly `v7-medulla-baseline` 050597c. Outputs, rule and hashes: `outputs/diagnostics/2026-12-18-v7-antagonism-robustness/`.
20 runs, 65 min of simulation wall time. Every neuron's starting voltage got uniform ±0.5 mV noise, seeds 1–5 at each point.

### Verdict

**The claim "subtractive antagonism with dark release can make LMC transients in this model" is not accepted.** No point
passes `lamina_robust` for L1, L2 and L3 in 5 of 5 runs. Two points are fragile (1 of 5) and two fail (0 of 5).

| d / k / tau | All three types | L1 | L2 | L3 | Nominal lamina | Medulla sign | Medulla transience | Verdict |
|---|---|---|---|---|---|---|---|---|
| 7.5 / 0.9 / 30 | 1/5 | 5/5 | 1/5 | 2/5 | 5/5 | 5/5 | 5/5 | fragile |
| 7.5 / 0.75 / 30 | 0/5 | 5/5 | 0/5 | 0/5 | 3/5 | 3/5 | 2/5 | fail |
| 10 / 0.9 / 30 | 1/5 | 5/5 | 2/5 | 1/5 | 5/5 | 4/5 | 4/5 | fragile |
| 10 / 0.9 / 100 | 0/5 | 5/5 | 1/5 | 1/5 | 5/5 | 5/5 | 5/5 | fail |

### Interpretation

- **L1's on and off transients are robust** at these points: 20 of 20 runs. L2 and L3 sit at the margin.
- **The robust check is strict.** off50 must beat the highest of 76 late-dark windows, so fluctuations of L2 and L3 in the
  dark count against it. Against mean rates (the nominal check), three points pass 5/5. The rule was fixed beforehand and
  is not relaxed now.
- **Medulla (description only):** both criteria pass 5/5 at 7.5/0.9/30 and 10/0.9/100. These counts were not the
  preregistered test, and the points were selected, so this needs a separate confirmation.
- **The calibration is also fragile.** Tiny noise moves the dark baseline between levels. At d = 10 the unperturbed run
  that set the bias had L3 at 39.9 Hz, but four of five seeds give 42.4–43.7 (target 37.4). At d = 7.5, seed 1 gives
  L3 37.1 against 40.0–40.5 for the others. Calibrating on one deterministic run can pick an untypical state.

### Next time (step 1 done: see the entry above)

Nothing is running and no brain is loaded. The vision, conditioning and operant gates still fail, so no run counts as learning.

1. **Confirm the medulla result**, with rule and predictions written first: d = 7.5, k = 0.9, tau = 30, new noise seeds, with
   the k = 0 control under the same seeds. d = 7.5 is preferred over 10 because the article's numbers support it (inference).
2. **Calibrate over several noise seeds**, not one run, before comparing values of d again.
3. Whether a medulla pass is enough to go on while L2 and L3 miss the lamina rule is a decision for the user.

## 2026-12-19 — Antagonism grid finished: no point passes for L1, L2 and L3 together (model change)

doomfly `v7-medulla-baseline`, grid code de54a14, robustness driver 050597c. Outputs: `outputs/diagnostics/2026-12-17-v7-antagonism/`
(`antagonism.jsonl`, all 16 points; `antagonism-calib.jsonl`; `antagonism-3.log`, the last 12 runs).

### Verdict

**The existence rule fails: 0 of 12 points with dark release and antagonism pass `lamina_robust` for L1, L2 and L3.**
L1 passes at 10 of those 12 points and at none of the four controls.

Margins are spike-count ratios; above 1 passes. On = lowest 50 ms sustained-light window / on50. Off = off50 / highest
50 ms late-dark window. The nominal check compares with mean rates instead of the extreme windows.

| d | k | tau (ms) | L1 on | L1 off | L2 on | L2 off | L3 off | Robust | Nominal lamina | Medulla sign / transience |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | – | 0.826 | 0.780 | 0.783 | 0.706 | 0.938 | none | fail | fail / fail |
| 0 | 0.75 | 30 | 1.181 | 0.963 | 1.008 | 0.937 | 0.885 | none | fail | fail / fail |
| 7.5 | 0 | – | 0.936 | 0.780 | 0.973 | 0.716 | 0.872 | none | fail | fail / fail |
| 7.5 | 0.75 | 10 | 1.017 | 1.035 | 1.053 | 0.970 | 0.916 | L1 | fail | fail / fail |
| 7.5 | 0.75 | 30 | 1.036 | 1.014 | 1.043 | 0.984 | 0.942 | L1 | pass | fail / fail |
| 7.5 | 0.75 | 100 | 1.025 | 0.926 | 1.052 | 0.846 | 0.943 | none | pass | pass / pass |
| 7.5 | 0.9 | 10 | 1.098 | 1.052 | 1.095 | 1.006 | 0.907 | L1, L2 | pass | pass / pass |
| 7.5 | 0.9 | 30 | 1.155 | 1.075 | 1.125 | 1.057 | 0.976 | L1, L2 | pass | pass / pass |
| 7.5 | 0.9 | 100 | 1.092 | 0.952 | 1.125 | 0.902 | 0.864 | none | fail | pass / pass |
| 10 | 0 | – | 0.967 | 0.848 | 0.856 | 0.934 | 0.890 | none | fail | fail / fail |
| 10 | 0.75 | 10 | 1.022 | 1.118 | 0.892 | 1.044 | 0.961 | L1 | fail | pass / fail |
| 10 | 0.75 | 30 | 1.042 | 1.118 | 0.898 | 1.073 | 0.990 | L1 | fail | pass / pass |
| 10 | 0.75 | 100 | 1.043 | 1.023 | 0.910 | 0.988 | 0.973 | L1 | fail | pass / fail |
| 10 | 0.9 | 10 | 1.069 | 1.127 | 0.919 | 1.069 | 0.930 | L1 | fail | pass / pass |
| 10 | 0.9 | 30 | 1.112 | 1.180 | 0.937 | 1.098 | 0.982 | L1 | pass | pass / pass |
| 10 | 0.9 | 100 | 1.087 | 1.084 | 0.932 | 1.128 | 1.007 | L1, L3 | pass | pass / pass |

The d = 10 calibration chose bias 13.812 (dark L1 50.5, L2 21.5, L3 39.9 Hz, against targets 53.9, 24.1, 37.4).

### Predictions

1. **Held.** With k = 0, no robust L1 off-overshoot at d = 0, 7.5 or 10.
2. **Held.** d = 0, k = 0.75: an L1 on-transient, no off-overshoot.
3. **Held.** Robust L1 off-overshoot at 10 of 12 points (not at d = 7.5, tau = 100, either k), and the L1 off margin is
   larger for d = 10 than for d = 7.5 in all six matched pairs.
4. **Held.** L1 sustained light stays below late dark at every k > 0 point.

### Interpretation

- Dark release and antagonism together give L1 its on/off transients, as predicted. The failure is in the other types.
- **What blocks the pass changes with d.** At d = 7.5 the L3 off side fails at every point. At d = 10 the L2 on side
  fails at every point: L2's onset rate is within 1 Hz of its sustained light rate (slightly below it at two points). Why is not tested.
- Closest: d = 7.5, k = 0.9, tau = 30 (L1 and L2 pass, L3 off 0.976).
- Several points pass the medulla sign and transience criteria. These are single runs of a verdict already seen to flip,
  so they are not results yet; the repeats below count them, as description only.

### Robustness repeats (finished: see the entry above)

Rule and driver: `outputs/diagnostics/2026-12-18-v7-antagonism-robustness/`, hashed before any of the last 12 points had
been looked at. Points within 10% of passing, at most 4, each repeated 5 times with ±0.5 mV noise on every starting voltage.
Chosen by the rule: 7.5/0.9/30, 7.5/0.75/30, 10/0.9/30, 10/0.9/100 (d/k/tau). Only 5/5 counts as a pass.

## 2026-12-18 — Laughlin & Osorio full text; subtractive presynaptic antagonism: first L1 off-overshoot, grid stopped at 4 of 16 (model change, in progress)

doomfly `v7-medulla-baseline` commits c9cb606 (code, driver, predictions) and de54a14 (bug fix, below).
Outputs: `outputs/diagnostics/2026-12-17-v7-antagonism/`. Article notes and numbers: `docs/PHYSIOLOGY.md`.
The predictions were hashed before the first run (`prereg-sha256.txt`) and committed while the grid was already running.

### Why the 12-point dark-drive + depression grid (entry below) was not run

The article, now read in full, argues against transmitter depletion, and favours a presynaptic, subtractive and probably
incomplete reset. Its resistance data put dark release at roughly 5–13% of peak (inference), so d ≈ 7.2–7.5. The
old grid's d = 10 and 15 were too high. **The new grid replaces it.**

### What was built

`V7Brain(antagonism_gain=k, antagonism_tau=tau)`, default off. For R1–R6 only: drive = max(0, p − k·a), where p is the
smoothed drive and a follows max(0, p − d) with time constant tau. Grid: d ∈ {7.5, 10}, each with k = 0 and
k ∈ {0.75, 0.9} × tau ∈ {10, 30, 100} ms, plus two d = 0 runs: 16 in all. Rule: the mechanism "can make LMC transients" if
any point with d > 0 and k > 0 passes `lamina_robust` for L1, L2 and L3. Predictions are in `antagonism.py`.

### Results so far (4 of 16; no verdict on the existence rule yet)

The equivalence run passed, spike for spike in all 12 recorded groups. For d = 7.5 the recalibrated lamina bias is 12.875
(dark L1 52.4, L2 22.9, L3 40.1 Hz, against targets 53.9, 24.1, 37.4).

| d | k | tau (ms) | L1 sustained / off50 / late dark (Hz) | Robust L1 | Robust L2 | Robust L3 | Medulla sign |
|---|---|---|---|---|---|---|---|
| 0 | 0 | – | 29.7 / 43.1 / 53.9 | no | no | no | none |
| 0 | 0.75 | 30 | 44.2 / 52.6 / 53.9 | no | no | no | none |
| 7.5 | 0 | – | 33.2 / 41.8 / 52.4 | no | no | no | none |
| 7.5 | 0.75 | 10 | 37.9 / **55.6** / 52.3 | **yes** | no | no | Mi1, Tm3, Tm1 |

- **First robust L1 off-overshoot in this model.** off50 is 4,941 spikes; the largest late-dark 50 ms window has 4,774.
  It appears with dark release and antagonism together, and in neither control, as predicted (1, 2, and 3 for d = 7.5).
- L1 keeps a sustained light response at this point (prediction 4, so far).
- **L2 misses the robust check** on the off side only (2,127 against a maximum of 2,192); it passes the nominal check. L3
  fails both. The L1 on-transient is small (36.6 against 37.9 Hz sustained).

### Bug, and what it showed: verdicts near the margin are fragile

In the first version, a went negative while p rose from 0 to d after a reset. That moved the dark baseline by ≤ 0.13 Hz,
and the driver's baseline assertion stopped the job. The fix floors p − d at 0. The affected point had been seen before
the fix and was repeated; the grid, scoring and predictions are unchanged. The old run is in `antagonism-crash1.jsonl`.

| d = 7.5, k = 0.75, tau = 10 | Robust L1 | Robust L2 | Robust L3 | Medulla sign / transience |
|---|---|---|---|---|
| before the fix (discarded) | yes | no | yes (3,874 against 3,872) | pass / pass |
| after the fix | yes | no | no (3,515 against 3,836) | fail / fail (Tm2 offset below baseline) |

A tiny change at the start of the run flipped L3 and both medulla verdicts. Only the L1 overshoot survived. So **a single
deterministic run can't settle verdicts this close**, including the final pass/fail of this grid. The discarded medulla pass
is not a result.

### Next time: continue from here

Nothing is running and no brain is loaded. The d = 7.5, k = 0.75, tau = 30 run was stopped partway and has no result.

1. **Run the 12 remaining points.** From `~/doomfly`, branch `v7-medulla-baseline` (de54a14 or later). It appends to the
   same file and reuses the stored d = 7.5 calibration; d = 10 gets a new one:
   `F=outputs/doom-learning/physiology-v7; OPENBLAS_NUM_THREADS=1 .venv-neural/bin/python -u -m doom_learning_v7.antagonism $F/antagonism.jsonl $F/antagonism-calib.jsonl 7.5:0.75:30 7.5:0.75:100 7.5:0.9:10 7.5:0.9:30 7.5:0.9:100 10:0:30 10:0.75:10 10:0.75:30 10:0.75:100 10:0.9:10 10:0.9:30 10:0.9:100 > $F/antagonism-3.log 2>&1`
   Runs so far took 194–363 s each, so about 40–75 min plus ~10 min or more for the d = 10 calibration.
   If it is interrupted during that calibration, delete the partial `d=10.0` lines from `antagonism-calib.jsonl` before
   restarting, because the driver reuses whatever is there.
2. **Score** by the preregistered rule and report each prediction. Copy the outputs to
   `outputs/diagnostics/2026-12-17-v7-antagonism/`.
3. **Then test robustness** before believing any pass: repeat passing and near-miss points with small perturbations of the
   starting state, with the number of repeats and the rule written down first.

## 2026-12-17 — Dark photoreceptor drive + depression, lamina bias recalibrated: built, stopped before any grid point (model change, in progress)

doomfly `v7-medulla-baseline` commits eed4ae1 (code, driver and preregistration, before any run) and 5c981a6 (bug fix).
Outputs so far: `outputs/diagnostics/2026-12-17-v7-dark-drive/` (`darkdrive-crash1.log`, `darkdrive-calib-crash1.jsonl`,
`darkdrive-stopped.log`).

### What was built

- **`photoreceptor_dark_drive` d** on `V7Brain`. It needs `photoreceptor_filter='drive'`. Drive = d + (30−d)·L/(0.02+L):
  the dark level rises and the light-saturated drive (30) is unchanged. With rest −52 mV and threshold −45 mV, dark
  spiking needs d > 7. Source for existence: Uusitalo et al. 1995a ("tonic, even in dark"). The size is a free parameter.
- **`lamina_bias`** is now a brain attribute (default 12, equal to v6's `step(lamina_bias=12.)`). It is the constant
  current on L1, L2, L3, L5.
- **`doom_learning_v7/darkdrive.py`**, the driver. Its docstring holds the full preregistration. For each point it
  recalibrates the lamina bias so that the L1–L3 dark rates (1.0–2.0 s after reset) match the current model's: L1
  53.913, L2 24.094, L3 37.435 Hz. Objective: mean log ratio. Search: up from 12 by 4, 8, 16… until the sign changes
  (cap 60), then up to 6 bisections. The best *observed* point is used. Then it runs the light-step benchmark on the
  same brain.
- **`lamina_robust`** in `benchmark.py`, written before these runs: on50 below every 50 ms sustained-light window, and
  off50 above every 50 ms late-dark window. The existence rule uses it: any point passing for L1, L2 and L3.
- The benchmark also records photoreceptor (R1–6, R8) rates, d, and the bias. Tests: 12 v7 + 4 v6 pass.

### Grid and predictions (from the darkdrive.py docstring)

d ∈ {8, 10, 15} × depression ∈ {off, 0.2/200, 0.5/200, 0.2/800}: 12 points, after a d = 0 equivalence point.
Predictions:
1. No L1 off-overshoot with depression off.
2. An L1 off50 overshoot at one or more points with d > 0 and depression on.
3. Depression points need less bias change than depression-off points.

### Results so far

- **Run 1 crashed** after its first calibration evaluation (a benchmark `KeyError` on the new photoreceptor groups;
  fixed in 5c981a6). Before the crash, the **d = 0 calibration reproduced the target dark rates exactly** at bias 12
  (m = 0.0000), as it must. One evaluation took 78 s wall.
- **Run 2 was stopped by the user** during the d = 0 calibration. No grid point has a result, and `darkdrive.jsonl`
  doesn't exist yet.

### Next time: continue from here

Nothing is running and no brain is loaded.

1. **Run the grid.** From `~/doomfly` on branch `v7-medulla-baseline` (commit 5c981a6 or later):
   `F=outputs/doom-learning/physiology-v7; OPENBLAS_NUM_THREADS=1 .venv-neural/bin/python -u -m doom_learning_v7.darkdrive $F/darkdrive.jsonl $F/darkdrive-calib.jsonl 0:0:200 8:0:200 8:0.2:200 8:0.5:200 8:0.2:800 10:0:200 10:0.2:200 10:0.5:200 10:0.2:800 15:0:200 15:0.2:200 15:0.5:200 15:0.2:800 > $F/darkdrive.log 2>&1`
   Delete the empty `darkdrive.log` from the stopped run first, or let the redirect overwrite it. Expect ~2–2.5 h:
   each point takes 5–8 calibration evaluations of ~80 s, plus a ~3.5 min benchmark.
2. **Check the d = 0 point first:** its `per_10ms` must equal row 2 of `input-filter.jsonl` (drive, no depression)
   spike for spike.
3. **Score** by the existence rule (`lamina_robust`, L1+L2+L3). Report the chosen bias, the calibration residuals per
   type, the photoreceptor dark rates and the medulla dark rates against the current ones. Copy `darkdrive.jsonl`,
   `darkdrive-calib.jsonl` and `darkdrive.log` to `outputs/diagnostics/2026-12-17-v7-dark-drive/`.

## 2026-12-17 — Tonic photoreceptor release in the dark: sourced, size not (reading only, no model change)

Sources and quotes: `docs/PHYSIOLOGY.md`, "Lamina monopolar cells". Abstracts came from NCBI E-utilities: the PubMed web
pages and the publisher pages refused the fetch agent. Dau et al. 2016 was read in full as text.

### Verdict

- **Existence: yes.** Uusitalo, Juusola, Kouvalainen & Weckström 1995a (*J Neurophysiol* 74:470): "The results
  strongly suggest that the photoreceptor transmitter release in fly is tonic, even in dark." Evidence: hyperpolarizing
  the photoreceptors removes the LMCs' "conspicuous postsynaptic dark noise", depolarizes them, and raises their input
  resistance by 5–10 MΩ. So a Cl⁻ conductance is on at rest. Release falls "dramatically" ~12 mV below photoreceptor rest.
- **Size: no.** No abstract gives the dark release, or the dark conductance, as a fraction of the light-driven one.
  In the model, a dark drive level stays a free parameter, with its sign and existence sourced.
- **Dau et al. 2016 is not independent evidence.** It states transmission is "graded and continuous in darkness and
  light", citing Uusitalo et al. 1995a,b among others; its own data are on interneuron feedback to photoreceptors.

### Also found: a sourced intrinsic off-mechanism in L1 and L3

Uusitalo, Juusola & Weckström 1995b (*J Neurophysiol* 73:1782, abstract, truncated): dark-adapted L3 gives a
light-OFF spike, and L1 does so when hyperpolarized. L2 does neither. Blocking Na⁺ channels (QX-314) "decreased or even
abolished the light-OFF response". This qualifies Laughlin & Osorio's "LMCs are passive". For L3 at least, part of the
off-response is intrinsic. In doomfly's LIF model, L1–L3 already spike. What the model lacks is the
hyperpolarization-then-release that triggers such a spike, and that again needs input that falls below its dark level.

### Next time: continue from here

Nothing is running and no brain is loaded.

1. **Existence test, dark photoreceptor drive + depression** (needs a design decision first, see 2). A constant dark
   drive added to every light-driven photoreceptor (R1–R6, mapped R8), with `photoreceptor_filter='drive'`, crossed
   with the depression points that gave the clearest on-transient. Scored on the lamina check, with dark rates of
   L1–L3 and the medulla reported against the current ones. Prediction to write before running: an L1 off50
   overshoot appears only when both dark drive and depression are on.
2. **Decision needed:** dark drive lowers the L1–L3 dark rates (more inhibition at rest). Either accept the new dark
   rates, or recalibrate the lamina bias (now 12) to restore them. The second adds a fitted step; the first changes
   every downstream baseline.
3. Size of dark release: full text of Uusitalo et al. 1995a, or Laughlin, Howard & Blakeslee 1987.

## 2026-12-17 — Laughlin & Osorio 1989, abstract only: the LMC off-response is a drop in photoreceptor input (reading only, no model change)

The full text couldn't be fetched: the journal PDF host refused the request, an automated download was blocked, and
the open citing papers (PMC bot check, Europe PMC timeouts) also failed. The user pasted the abstract. Notes:
`docs/PHYSIOLOGY.md`, "Lamina monopolar cells".

### What it settles (abstract level)

- **LMCs are passive.** "Voltage-sensitive conductances and feedback mechanisms driven by the potential of a single
  LMC played a minor role." Intrinsic LMC mechanisms are therefore the wrong place to look for the off-transient. That
  includes the v7 spike-triggered lamina adaptation (already failed, 2026-12-15/16) and a K⁺ rebound.
- **The off-depolarization comes mainly from "a reduction in direct synaptic input from the photoreceptors"**, with
  depolarizing conductances of positive reversal potential as a secondary contributor to large light-off responses.
- **Antagonism works by "shutting down the direct photoreceptor input, presumably by presynaptic regulation."**

### What it means for the model (inference)

An off-response *above dark rest* needs photoreceptor input to fall below its dark level after a light period. That
needs input at rest (tonic release in the dark). doomfly's photoreceptor drive is 0 in the dark, so no mechanism at
the synapse or in the LMC can give an overshoot. This matches the 0-of-10 result in the entry below. The depression
built on 2026-12-16 would act on such tonic release if it existed: dark release depletes during light, and the
synapse delivers less than its dark level after light-off.

### Next time: continue from here

Nothing is running and no brain is loaded.

1. **Find a source for tonic photoreceptor transmitter release in the dark** (blowfly or Drosophila), ideally with its
   size relative to light-driven release. Without it, a dark drive level would be another free parameter.
2. If supported: an existence test of **dark photoreceptor drive + existing depression**, on the lamina check, with
   `photoreceptor_filter='drive'`. Caution: dark drive lowers every lamina dark rate, so the L1–L3 baselines and
   everything downstream move. The test must report dark rates against the current ones.
3. Still open: Laughlin & Osorio 1989 full text (numbers), and whether `'drive'` becomes the v7 default.

## 2026-12-17 — Photoreceptor input order fixed (saturate, then smooth): light-off delay 50 → 30 ms; still no LMC off-overshoot (model change, optional, not adopted)

doomfly `v7-medulla-baseline` commit 9bfe993 (code and predictions committed before any run).
Outputs: `outputs/diagnostics/2026-12-17-v7-photoreceptor-filter/` (`input-filter.jsonl`, `input-filter.log`).
171–211 s wall per run.

### Change

- **The bug.** Photoreceptor drive (R1–R6 and mapped R8) was `30·L_s/(0.02+L_s)`, with `L_s` the light smoothed
  over 10 ms. Half-saturation (0.02) is far below a white frame (1.0), so after light-off `L_s` had to fall ~50-fold
  before the drive dropped. That gave ~40 ms of full drive in the dark.
- **The fix**, `V7Brain(photoreceptor_filter='drive')`: saturate the instantaneous light, then smooth the *drive* with
  the same 10 ms constant. No new parameter. Default `'luminance'` is the old order.
- v6 got two hooks that don't change its behaviour (`_retina_drive`, `_r8_drive`). V7 overrides them.
- Benchmark: spec field 6 (0 = luminance, 1 = drive), plus a descriptive **off-latency**: ms from light-off to the
  first 10 ms bin reaching the midpoint between the sustained-light and late-dark counts. It is only meaningful when
  the light response is large, as the docstring notes.
- Tests: 13 v6/v7 pass. New: the drive falls by e⁻¹ per 10 ms after light-off (it was still >20 of 30 after 30 ms),
  and an off-latency test.

### Results

- **Equivalence passed.** `12:0:100:0:200:0` reproduces the 2026-12-17 equivalence run `per_10ms` spike for spike.
- **L1's light-off delay drops from 50 to 30 ms** (no depression). Prediction was ≤ 20 ms: **missed by one bin.**
  L1 per 10 ms from light-off: old 511 559 549 585 684 799 959; new 538 701 724 933. Light-on now also takes one
  extra bin (first drop at 2.01 s, was 2.00 s), because the drive reaches 63% in the first 10 ms instead of ~99%.
- **Lamina check: 0 of 10 runs pass** (no depression + the 9-point depression grid).

| use | tau (ms) | L1 | L2 | L3 | L1 off-latency (ms) | Medulla sign pass |
|---|---|---|---|---|---|---|
| 0 | – | no | no | yes | 30 | none |
| 0.05 | 50 | no | no | yes | 10 | none |
| 0.2 | 50 | no | no | yes | 10 | none |
| 0.5 | 50 | no | no | no | 10 | none |
| 0.05 | 200 | no | no | yes | 10 | none |
| 0.2 | 200 | no | no | yes | 0 | Mi1, Tm3 |
| 0.5 | 200 | **nominal** | no | yes | 0 | Mi1, Tm3 |
| 0.05 | 800 | no | no | yes | 10 | Mi1, Tm3 |
| 0.2 | 800 | no | yes | no | 10 | Tm2 |
| 0.5 | 800 | no | no | no | 10 | none |

No point passes the medulla transience criterion.

- **The one L1 "pass" (0.5/200) is not an overshoot.** off50 is 54.1 Hz vs late-dark 53.9: 4,800 spikes against
  4,791 expected, a difference of 9. Poisson SD is ~69, and the late-dark 50 ms windows themselves range from 4,729
  to 4,856. The preregistered prediction ("L1 off50 does not exceed late dark at any point") is **refuted only
  nominally**: the strict inequality holds by noise.
- **L3 now passes its off-only condition at 6 of 10 points** (before: 5 of 10 under the old order), with off50
  0.3–3.6 Hz above late-dark. That is small, and partly at the same noise scale.
- The L1 on-transient under depression persists, as predicted (0.2/800: dip to 577, back to ~900 by 2.15 s).

### Interpretation

- The input fix does what it was for: the ~40 ms of full drive in the dark is gone. The 30 ms that remain are
  inference, not tested. One bin is the 10 ms chunk structure, which appears at light-on too. The rest is
  photoreceptor LIF cells still firing while the drive decays (10.8, then 4.0, after 10 and 20 ms).
- **The off-overshoot is still absent, as predicted.** With zero drive in the dark, release from light can only
  bring L1 back to its dark rate. This holds with or without the delay, so the delay was not what hid the
  overshoot.
- Nothing is adopted. `'drive'` is the better-justified input order and the one to use in further lamina tests, but
  making it the default would change every downstream result (gates included) and needs its own decision.

### Next time: continue from here

Nothing is running and no brain is loaded.

1. **The LMC off-overshoot needs a mechanism that puts L1 above its dark rate**, which nothing in the model can do
   now. Read Laughlin & Osorio 1989 (LMC off-transient mechanisms) before building anything. Candidates in the read
   papers: the field-potential "subtraction mechanism" (Laughlin & Hardie 1978, via Juusola et al. 1995), and LMC
   K⁺ conductances giving rebound (Rusanen & Weckström 2016).
2. Photoreceptor adaptation (steady state 39 ± 9% of dark max, Juusola & Hardie 2001) is still not modelled. It
   wouldn't give an overshoot either, since the dark drive stays 0.
3. Decide whether `'drive'` becomes the v7 default (it changes everything downstream).

## 2026-12-17 — v7 synaptic depression grid: 0 of 9 pass the lamina check; L1 gets an on-transient, never an off-overshoot (model change, existence test, not adopted)

doomfly `v7-medulla-baseline` commit 10d60bc, command as in "Next time" of the 2026-12-16 entry below.
Outputs: `outputs/diagnostics/2026-12-16-v7-synaptic-depression/` (`depression.jsonl`: equivalence run + 9 grid
points; `depression-grid.log`). 178–282 s wall per point.

### Verdict

**No grid point passes the lamina check.** By the preregistered rule, short-term depression on photoreceptor →
L1–L3 at these parameters can't make LMC transients in this model. No point passes the medulla transience
criterion either. Nothing is adopted.

| use | tau (ms) | L1 on50 < sust | L1 off50 > late dark | L2 (both) | L3 off | Medulla sign pass |
|---|---|---|---|---|---|---|
| 0.05 | 50 | no | no | no | no | none |
| 0.2 | 50 | no | no | no | no | none |
| 0.5 | 50 | yes | no | no | yes | none |
| 0.05 | 200 | yes | no | no | yes | none |
| 0.2 | 200 | yes | no | on only | no | none |
| 0.5 | 200 | yes | no | on only | yes | Mi1 |
| 0.05 | 800 | yes | no | on only | no | none |
| 0.2 | 800 | yes | no | **yes** | yes | Mi1, Tm3 |
| 0.5 | 800 | yes | no | on only | yes | Mi1 |

**L1's off-overshoot fails at every point; it is the single condition that blocks every pass.**

### L1 at 10 ms (spikes per 10 ms bin, all L1 cells; light-on at bin 200, light-off at bin 300)

| Run | 2.00–2.10 s | 2.10–2.16 s | 3.00–3.08 s | 3.08–3.16 s |
|---|---|---|---|---|
| no depression | 850 511 565 520 498 550 534 516 536 519 | 507 549 516 522 531 521 | 511 559 549 585 684 799 959 933 | 964 938 965 978 948 950 953 976 |
| 0.2 / 800 | 850 521 600 568 620 672 691 746 798 819 | 877 861 891 897 891 942 | 908 913 922 971 918 1003 897 1005 | 918 976 939 942 957 953 990 924 |
| 0.5 / 800 | 850 536 664 719 892 952 895 955 921 981 | 894 963 912 952 934 965 | 892 1000 892 988 941 967 946 969 | 943 969 962 947 970 937 961 951 |

Dark rate is about 950–980 spikes per bin.

- **Depression gives the model its first L1 on-transient.** L1 drops at light-on as before, then climbs back toward
  the dark rate over 50–150 ms. Before, it held a flat step. This is the shape the lamina check was looking for at onset.
- **The transient eats the sustained response.** At the points with a clear on-transient, L1 recovers nearly all the
  way to its dark rate (0.5/800: sustained 52.9 Hz vs dark 53.9). Little of the light signal is left in the
  sustained period. Real LMCs keep a maintained response after the transient.
- **No off-overshoot anywhere.** After light-off, L1 returns to the dark rate and never goes above it. At strong
  depression there is almost no light response left to rebound from. (In 0.5/50, bins after 3.08 s alternate
  ~1,070 / ~840. That is oscillation around the dark rate, not an overshoot, and it falls after the off50 window.)

### Interpretation (inference from the data and the code, not separately tested)

- **Why depression can't make the off-overshoot here.** An overshoot needs L1 to be released from more inhibition
  than it gets in the dark. Photoreceptor drive is `30·L/(0.02+L)`, which is 0 in the dark. So the depressed synapse
  carries little or no inhibition at rest, and recovering it can't push L1 above its dark rate. In real LMCs, the
  off-transient is generally attributed to other mechanisms (Laughlin & Osorio 1989, not yet read).
- **The off50 window (3.00–3.05 s) falls inside the ~40 ms off-delay from input saturation.** Even with a working
  overshoot mechanism, L1 couldn't rise in that window with the current input function. Both points send the
  search to the input function, as the earlier entry anticipated (step 3).

### Next time: continue from here

Nothing is running and no brain is loaded.

1. **Input function first.** Check `30·L/(0.02+L)` (`doom_learning_v6/visual.py:85–88`) against Juusola & Hardie
   2001 (Drosophila steady state 39 ± 9% of the dark maximum) and against any number on photoreceptor dark
   activity. Fix the ~40 ms off-delay before any further lamina mechanism is judged on off50.
2. **Read Laughlin & Osorio 1989** for what makes the LMC off-transient. Depression of a synapse that is silent in
   the dark can't.
3. Depression stays available as an optional v7 mechanism (default `use = 0`, equivalence verified). Revisit it
   once the input function and the off-mechanism are settled. Its on-transient at 0.2/800 is the best onset shape so far.

## 2026-12-16 — v7 synaptic depression on photoreceptor → L1–L3: built, equivalence verified, grid stopped at 0 of 9 (model change, in progress; grid completed 2026-12-17, see above)

doomfly `v7-medulla-baseline` commit 10d60bc. Outputs: `outputs/diagnostics/2026-12-16-v7-synaptic-depression/`
(`depression.jsonl`: the equivalence run, now followed by the 9 grid points; `depression-equiv.log`).

### What was built

- **`doom_learning_v7/kernel.cpp`.** Each flagged presynaptic neuron has a resource in (0, 1] that recovers toward
  1 with time constant `depress_tau`. A delivered spike scales its flagged edges by the resource, then uses up a
  fraction `depress_use` of it. With `depress_use = 0`, the depression code is skipped.
- **`doom_learning_v7/brain.py`.** `depression_use` and `depression_tau` on `V7Brain`. Flagged edges are all edges
  from light-driven photoreceptors (R1–R6 retina, mapped R8p/R8y) onto L1–L3: **11,540 edges**, all inhibitory
  (histamine). R1–R6 alone give 9,623, which carry 35% of L1's input weight, 23% of L2's and 12% of L3's.
  The resource state is part of `reset()`.
- **Site:** Juusola, Uusitalo & Weckström 1995. In the blowfly, the LMC transient is made at this synapse. The
  parameters have no source.
- **Rule, written in `benchmark.py` and committed before any depression run:** this is an existence test on the
  **lamina check** (2026-12-16, 10 ms entry). The mechanism "can make LMC transients" if any grid point passes
  it; no point is adopted. Grid: `depression_use` 0.05 / 0.2 / 0.5 × `depression_tau` 50 / 200 / 800 ms, with
  medulla current 12 and lamina adaptation off. Medulla verdicts are reported beside it. Spec format is now
  `current:jump:tau:use:rec`.
- **Tests:** 11 v6/v7 tests pass. The kernel test now allows the depression lines, and a new test checks that the
  code is skipped when `use = 0`.

### Results so far

- **Equivalence passed:** `12:0:100:0:200` reproduces the 10 ms run of `12:0:100` (`fine.jsonl`), `per_10ms`
  spike for spike.
- The user stopped the grid before its first point finished. None of the 9 points has a result.

### Expectation (written before any grid result; a prediction, not a finding)

At light-on, photoreceptor inhibition of L1 should start strong and fade as the resource depletes. That would give
a deep on-dip, then partial recovery. At light-off, the depleted synapses should leave L1 above its dark rate for a
while, giving an off-overshoot. The ~40 ms light-off delay from the input saturation may hide part of the off-overshoot.

### Next time: continue from here

Nothing is running and no brain is loaded. Each point takes about 3–8 minutes.

1. **Run the grid**, appending to the same file. From `~/doomfly` on branch `v7-medulla-baseline`:
   `OPENBLAS_NUM_THREADS=1 .venv-neural/bin/python -u -m doom_learning_v7.benchmark outputs/doom-learning/physiology-v7/depression.jsonl 12:0:100:0.05:50 12:0:100:0.2:50 12:0:100:0.5:50 12:0:100:0.05:200 12:0:100:0.2:200 12:0:100:0.5:200 12:0:100:0.05:800 12:0:100:0.2:800 12:0:100:0.5:800 > outputs/doom-learning/physiology-v7/depression-grid.log 2>&1`
   Then copy `depression.jsonl` and `depression-grid.log` to `outputs/diagnostics/2026-12-16-v7-synaptic-depression/`.
2. **Read it as an existence test.** For any passing point, also look at the 10 ms L1 time course
   (`per_10ms`, bins 196–216 and 296–316) to check the shape, not only the 50 ms windows. If none passes,
   depression at this site can't make the transient with this input function; check the input function next
   (step 3).
3. **Still open:** the photoreceptor input function (`30·L/(0.02+L)`) has no adaptation, and its saturation
   delays light-off by ~40 ms; Drosophila photoreceptors settle to 39 ± 9% of their dark maximum (Juusola & Hardie
   2001). Readings: Laughlin & Osorio 1989; Laughlin, Howard & Blakeslee 1987; Laughlin & Hardie 1978 (needs a library copy).

## 2026-12-16 — Light-step benchmark at 10 ms resolution: the lamina gives a delayed step, with no transients (benchmark change, no model change)

doomfly `v7-medulla-baseline` commit c94401b (`doom_learning_v7/benchmark.py`, docstring "Time resolution").
Outputs: `outputs/diagnostics/2026-12-16-v7-benchmark-10ms/` (`fine.jsonl`, `fine.log`).

### Change

- Runs now record spikes per 10 ms (`per_10ms`, 400 bins). `per_100ms` is the sum of these bins. The brain already
  integrates in 10 ms chunks whatever the call length, so dynamics are unchanged.
- New **lamina check**, written before any 10 ms run was seen and reported apart from the medulla verdicts.
  Windows: on50 = 2.00–2.05 s, off50 = 3.00–3.05 s.
  - L1 and L2: on50 < sustained light rate, **and** off50 > later dark rate.
  - L3: off50 > later dark rate only.
  - Sources: Juusola et al. 1995 (blowfly LMC transients of tens of ms) and Rusanen & Weckström 2016 (L3's
    maintained response with a light-off spike).
- The medulla windows and criteria are unchanged, since no source gives the time course of the medulla transients.
- Tests: 10 v6/v7 tests pass, including a new one for the lamina check.

### Result

Two points were rerun: no adaptation (current 12, jump 0), and the former corner pass (jump 1.0, tau 200).

- **Equivalence passed.** For both points, the summed 10 ms counts reproduce the stored `per_100ms` spike for spike.
- **The lamina check fails for L1, L2 and L3 at both points.**
- **L1 at light onset is a clean step, with no transient.** It falls from about 54 to about 29 Hz within 10–20 ms
  and stays there (no adaptation: 48, 29, 32, 29, 28, … Hz per 10 ms bin). Real LMCs give their largest response
  at onset, then relax toward a plateau.
- **L1 at light offset is delayed about 40 ms, with no overshoot.** It stays at the light rate until 3.04 s, then
  returns to the dark rate (about 54 Hz) by 3.06 s without exceeding it. Real LMCs give an off-transient
  "generally larger than the corresponding on" one.
- **Mi1 and Tm3 follow the lamina inverted, again with no transient.** Without adaptation, Tm3 steps from 11–12 to
  about 24 Hz at onset and holds that rate. At offset, it stays high for about 50 ms, then drops to about 10 Hz.
- With adaptation (jump 1.0, tau 200), every rate is lower and shows the same shapes.

### Why the offset is delayed (inference from the code; matches the data, not separately tested)

Photoreceptor drive is `30·L/(0.02+L)`. L approaches the frame value by a factor of 1 − e⁻¹ once per 10 ms chunk.
After light-off, L falls 1 → 0.37 → 0.14 → 0.05 → 0.02. The drive stays at 28, 26, 21, 15 for those chunks:
saturation holds it near maximum for about 30–40 ms. This matches the L1 rise at 3.04 s. Light-on has no such
delay, because the drive saturates almost at once. **This ~40 ms off-delay comes from the input function; no
physiological source for it has been read.**

### What this means

The model's visual front end is a delayed step filter. Nothing in the photoreceptors, the photoreceptor → LMC
synapse or the LMCs makes transients. The lamina adaptation tested earlier changes rates but not this shape. Any
mechanism added next has to produce an L1 on-dip in the first 50 ms. The benchmark can now see that.

### Next time (step 1 started 2026-12-16, see the synaptic depression entry above)

1. **Short-term depression on photoreceptor → L1–L3 edges**, the site the blowfly data support. Build it as an
   optional v7 mechanism, with an equivalence check when it's off. Test it against the lamina check first, as an
   existence test, because no time constant is known.
2. **Check the input function against physiology.** It has no adaptation, and its saturation delays light-off by
   about 40 ms. Juusola & Hardie 2001 give a Drosophila steady state of 39 ± 9% of the dark maximum, which
   `30·L/(0.02+L)` doesn't reproduce: it holds the response at the maximum.
3. Readings for numbers: Laughlin & Osorio 1989; Laughlin, Howard & Blakeslee 1987; Laughlin & Hardie 1978 (needs
   a library copy).

## 2026-12-16 — Laughlin & Hardie 1978: paywalled; two open papers read instead (reading + diagnostic only, no model change)

Goal: find numbers for lamina or photoreceptor adaptation before building another mechanism. Full notes:
`docs/PHYSIOLOGY.md`, "Lamina monopolar cells".

### Sources

- **Laughlin & Hardie 1978: not read.** Springer redirects to a login, and no open copy was found. Two open papers
  that cite it were tried: PMC5073142 (blocked by a bot check) and Meece et al. 2021, a general review that
  doesn't cite it.
- **Juusola, Uusitalo & Weckström 1995** (*J Gen Physiol*, blowfly, photoreceptors and LMCs on 300 ms light steps):
  read in full as text.
- **Juusola & Hardie 2001** (*J Gen Physiol*, Drosophila photoreceptors, noise stimuli): read in full as text.

### What they settle

1. **In the blowfly, the fast LMC transient is made at the photoreceptor → LMC synapse (or in the LMC), not
   inherited from the photoreceptor.** Photoreceptors do adapt: a peak, then a slow decay to a plateau. But "the
   slowly decaying potentials of the photoreceptors during 300-ms steps were far less obvious in LMC responses".
2. **LMC transients last tens of ms.** The light-step benchmark uses 100 ms bins and a 200 ms onset window, so it
   can't see a transient on that scale.
3. **Still no decay time constant** for either cell class. The only ratio found: the Drosophila photoreceptor
   steady state is 39 ± 9% of its dark maximum (an impulse, not a step).

### Diagnostic on the stored grid (post hoc, after the criterion was fixed; informs design only)

Per-100 ms rates at light onset, from `adaptation.jsonl`:

| Run | L1 2.0–2.1 s | L1 sustained | Mi1 2.0–2.1 s | Mi1 sustained |
|---|---|---|---|---|
| no adaptation (current 12) | 31.5 | 29.7 | 7.5 | 8.4 |
| jump 1.0, tau 200 | 13.7 | 13.9 | 9.6 | 9.4 |

- **L1 has no on-transient in any run.** At onset, real LMCs give their largest response, a hyperpolarization that
  saturates 40–58 mV below rest. In the model, the first 100 ms of light is at or *above* L1's sustained light
  rate. The first-bin pattern is the same across all 11 runs. Lamina adaptation didn't create an onset transient
  even in L1, so it couldn't pass one downstream.
- The model's photoreceptor drive (`30·L/(0.02+L)` after 10 ms smoothing, `doom_learning_v6/visual.py:85–88`)
  is a flat, non-adapting step.

### Next time (step 1 done 2026-12-16, see the 10 ms entry above)

1. **Fix the benchmark's time resolution first.** Record per-10 ms counts for L1–L3, Mi1, Tm3, Tm1 and Tm2, and
   add an L1 check (on-transient: first 50 ms below sustained). Write the windows down before any run. The cost
   is a rerun of the no-adaptation equivalence point.
2. **Mechanism, if built:** short-term depression on the photoreceptor → L1–L3 edges is the site the blowfly data
   support. Photoreceptor adaptation exists too, but by the 1995 paper it isn't what shapes the LMC transient.
   Both have no decay time constant, so any grid is again an existence test only.
3. **Readings that might give the numbers** (old *J Exp Biol* and *Proc R Soc B* papers are often free): Laughlin &
   Osorio 1989 (LMC off-transient mechanisms); Laughlin, Howard & Blakeslee 1987 (LMC synaptic gain and adaptation).
4. Laughlin & Hardie 1978 still needs a library copy.

## 2026-12-16 — Transience added to the light-step criterion: no lamina-adaptation grid point passes (rescore, no new runs)

doomfly `v7-medulla-baseline` commit 5214416 (`doom_learning_v7/benchmark.py`, docstring and `score()`).
Output: `outputs/diagnostics/2026-12-15-v7-lamina-adaptation/adaptation-rescore-transient.log`.

### The criterion

On top of the original sign criterion, with a new window late_dark = 3.2–4.0 s:

- **Mi1 and Tm3:** onset rate (2.0–2.2 s) > sustained light rate (2.2–3.0 s), **and** offset rate
  (3.0–3.2 s) < late_dark rate.
- **Tm1 and Tm2:** no added condition.

Source: Behnia et al. 2014, Fig. 2A: "Both Mi1 and Tm3 responded with a strong, transient depolarization at
the onset of a 1 s light step, and then transiently hyperpolarized to below pre-stimulus levels at light
offset." For Tm1/Tm2, the text gives only the sign ("hyperpolarized at light onset, and depolarized strongly
at light offset"), so no time-course condition is imposed on them. The figure traces haven't been read. No
minimum effect size: the paper reports voltage, so there is no source for a rate margin.

**When it was added:** after the 9-point grid had been seen, and with the prediction that every point would
fail. It is strictly stricter than the original, so it can only remove passes. It is reported beside the
original criterion, not in place of it. Unit test: `test_transience_criterion_is_stricter_and_only_on_mi1_tm3`
(all 9 v6/v7 tests pass).

### Result

All 11 stored runs were rescored from their `per_100ms` counts. The rescore reproduces every stored original
verdict; the script asserts this.

- **No point passes the transience criterion.** By the preregistered existence rule, spike-triggered
  adaptation on L1–L3 at these parameters **can't produce** a Behnia-like light-step response in this model.
- **The former corner pass (jump 1.0, tau 200) fails on the onset only.** Onset equals sustained for both Mi1
  (9.4 vs 9.4 Hz) and Tm3 (29.1 vs 29.1). Its offset dip *is* transient: Mi1 7.4 vs 9.7 late dark, Tm3
  21.0 vs 25.2. Adaptation in the lamina makes an offset transient downstream but no onset transient.
- Only one type passes at any other point: Tm3 at jump 0.5, tau 200, with onset 30.8 vs sustained 30.1 (0.7 Hz).
- Without adaptation (current 12, jump 0), onset is *below* sustained for both cells (Mi1 8.0 vs 8.4). The
  ON response rises slowly instead of peaking.

### Next time: continue from here

Nothing is running and no brain is loaded.

1. **Don't extend the grid** past jump 1.0 / tau 200. The onset has stayed flat across all 9 points, so more
   of the same mechanism is unlikely to help (inference). No source pins the parameters anyway.
2. **Look for an onset transient elsewhere** (see the 2026-12-16 reading entry above, which refines this). Candidates: photoreceptor-level adaptation (the input itself
   peaks and decays), or short-term synaptic depression on lamina → medulla edges. Each needs a source for
   its time course before it's built. Laughlin & Hardie 1978 (not read) is the first to get.
3. **Read the Behnia Fig. 2 traces** if a copy of the figure can be got. They would show whether Tm1/Tm2 are
   transient too, and roughly how big the onset peak is relative to the plateau.
4. **Still open:** T4/T5, Mi4, Mi9 and Tm9 silent; full texts on excitatory antennal-lobe local neurons and
   Strother et al. 2017; dopamine, DPM and KC → KC edges onto KCs; the Mi18 bilateral response; the 1.3×
   precursor state; the cross-platform rerun.

## 2026-12-15/16 — v7 lamina adaptation: 1 of 9 grid points passes, at the grid corner (model change, existence test only, not adopted)

Option (a) from the entry below: add adaptation to the visual path so a light step can produce a rebound.
doomfly branch `v7-medulla-baseline`, commit f0286ef. Outputs (copied from doomfly, where outputs are
ignored): `outputs/diagnostics/2026-12-15-v7-lamina-adaptation/` (`adaptation.jsonl`: equivalence runs and
all 9 grid points; `adaptation.log`: first grid point; `adaptation-2.log`: the other 8, run 2026-12-16).
Sources: `docs/PHYSIOLOGY.md`, "Lamina monopolar cells".

### What was built

- `doom_learning_v7/kernel.cpp`: a copy of the v6 kernel. Its one change: the existing spike-triggered adaptation
  takes a per-neuron jump and a second time constant. KCs keep the v6 values (8 mV, 200 ms).
- `doom_learning_v7/brain.py`: `V7Brain`, the v6 visual brain on that kernel, with optional adaptation on L1–L3.
- `doom_learning_v7/calibration.py`: runs v6's own calibration function on `V7Brain` (reused, not copied), then
  the medulla current.
- `doom_learning_v7/benchmark.py`: specs `current:jump:tau`. The docstring states the rule, written before any
  adaptation run: the parameters have no quantitative source, so the grid (jump 0.25 / 0.5 / 1.0 ×
  tau 50 / 100 / 200 ms, medulla current 12) is an **existence test**. The mechanism "can pass" if any point
  passes the light-step criterion; no point is adopted from it.
- Tests: `tests/test_doom_learning_v7.py`, 4 tests. They check the medulla current placement, that v6
  calibration is reused and the v6 class restored, that the kernel differs from v6 only in adaptation lines,
  and that the v6 source is unchanged. With the v6 tests, all 8 pass.

### Results

- **Equivalence passed:** with adaptation off, the v7 kernel reproduces the v6 run (current 0) and the first v7
  run (current 12) spike for spike (`per_100ms` identical).
- **Grid (medulla current 12).** Pass per type; criterion from `benchmark.py` (Mi1/Tm3 up at onset and below
  baseline at offset; Tm1/Tm2 the reverse).

| Jump \ tau | 50 ms | 100 ms | 200 ms |
|---|---|---|---|
| 0.25 | fail (Tm2 only) | fail (none) | fail (none) |
| 0.5 | fail (none) | fail (Tm2 only) | fail (Mi1, Tm3) |
| 1.0 | fail (none) | fail (Mi1, Tm3) | **pass (all four)** |

- **By the preregistered rule, the mechanism "can pass".** Only the strongest, slowest corner passes. No point is adopted.
- Rates at the passing point (Hz; base / onset / offset):

| Type | Base | Onset | Offset | Margin that decides pass |
|---|---|---|---|---|
| Mi1 | 8.8 | 9.4 | 7.4 | onset +0.6 |
| Tm3 | 23.4 | 29.1 | 21.0 | offset −2.4 |
| Tm1 | 9.9 | 7.3 | 10.5 | offset +0.6 |
| Tm2 | 4.5 | 2.5 | 5.0 | offset +0.5 |
| L1 | 25.5 | 13.5 | 27.4 | — |

- **How it passes.** As jump × tau grows, the steady dark rate of L1 falls (53.9 Hz with no adaptation →
  25.5 at the corner). The offset dip/rebound appears only once the dark rate is pushed this far down. The
  offset rate barely clears baseline (L1 27.4 vs 25.5). It does not show the large transient overshoot
  of the recordings.
- **The responses are not transient.** At every point, including the passing one, the "onset" rate equals the
  sustained light rate within about 1 Hz (e.g. Tm3 29.1 vs 29.1). The criterion as written doesn't test
  transience, so this is a pass on a criterion weaker than the physiology it was taken from (Behnia et al. 2014, Fig. 2).
- **Margins are small.** Three of the four deciding margins are 0.5–0.6 Hz, at the edge of the grid. The run is
  deterministic on this host, but the 2026-12-07 cross-platform divergence shows this model can flip on small
  perturbations. This pass alone shows nothing about robustness.
- Wall time was 140–545 s per point, slower than the 3 minutes estimated. The host was suspended during part of the run.

### Next time (superseded by the 2026-12-16 transience entry above)

1. **Don't adopt the corner point.** It sits on the grid edge, its parameters have no source, and its margins
   are within the size of known platform effects.
2. **Before any further grid:** decide whether the criterion should require transience (onset rate above the
   sustained light rate). That needs a physiological argument written down *before* rerunning. Under such a rule,
   every point here would likely fail (inference from the onset ≈ sustained rates, not tested).
3. **Find a source for the parameters** (Laughlin & Hardie 1978, or LMC adaptation time constants) before
   extending the grid past jump 1.0 / tau 200. Extending the grid in the passing direction without a source
   would be fitting the model to the benchmark.
4. **Alternative mechanisms** if transience is required: photoreceptor-level or synaptic (depressing) adaptation
   rather than spike-triggered adaptation in L1–L3.
5. **Still open:** T4/T5, Mi4, Mi9 and Tm9 silent at every grid point; full texts on excitatory antennal-lobe
   local neurons and Strother et al. 2017; dopamine, DPM and KC → KC edges onto KCs; the Mi18 bilateral
   response; the 1.3× precursor state; the cross-platform rerun.

## 2026-12-15 — v7 candidate (medulla working point): light-step benchmark fails (model change, not adopted)

First model change from this line of work. doomfly branch `v7-medulla-baseline` (commit 7982a9f, off `main`
bc0084f; v6 untouched): `doom_learning_v7` = v6 calibrated brain plus a constant current on Mi1, Tm3, Tm1 and Tm2
(7,370 cells). The value, 12, is the existing lamina bias, chosen before any run and not fitted.
Benchmark: `doom_learning_v7/benchmark.py`. Protocol: 2 s dark, 1 s full-field white, 1 s dark; no antennal-lobe
cut, weights frozen. Criterion fixed in its docstring, from Behnia et al. 2014 Fig. 2:
ON cells (Mi1, Tm3) above baseline in the first 200 ms of light and below it in the first 200 ms after;
OFF cells (Tm1, Tm2) the reverse. Outputs: `outputs/diagnostics/2026-12-15-v7-benchmark/`
(`benchmark.jsonl`, `benchmark.log`). Currents 0, 8 and 10 were run as sensitivity checks only.

| Current | Mi1 base / onset / offset (Hz) | Tm3 | Tm1 | Tm2 | Pass |
|---|---|---|---|---|---|
| 0 (= v6) | 0 / 0 / 0 | 0 / 0 / 0 | 0.1 / 0.2 / 0.1 | 0 / 0 / 0 | no |
| 8 | 0 / 1.3 / 1.1 | 0 / 5.8 / 2.8 | 10.8 / 7.7 / 9.8 | 3.9 / 2.4 / 4.3 | Tm2 only |
| 10 | 0.8 / 4.7 / 2.5 | 2.8 / 14.4 / 6.3 | 15.1 / 9.7 / 13.1 | 8.7 / 5.2 / 7.8 | no |
| **12 (preregistered)** | 2.8 / 8.0 / 4.9 | 10.7 / 23.1 / 14.3 | 18.2 / 11.7 / 15.2 | 12.7 / 7.6 / 10.7 | **no** |

### Verdict

**v7 fails the benchmark it was built against, so it isn't adopted.** It gets half of it right: at light
onset all four types now move in the right direction (Mi1 ×2.9, Tm3 ×2.2; Tm1 −36%, Tm2 −40%), where v6 had
all four silent. The offset half fails for all four: after light off each cell relaxes back toward
baseline but never overshoots it.

- The missing overshoot isn't specific to the medulla. The lamina doesn't rebound either (L1: 54 Hz
  baseline, 30 in light, 48 after). Nothing in the visual path adapts, so a light step can only give
  a sustained response that decays, never the transient-plus-rebound shape that Behnia et al. recorded.
- Downstream is still silent at every current: Mi4, Mi9, Tm9, T4a and T5a fire 0 spikes. T4 gets
  Mi1 and Tm3 excitation at 8–23 Hz and still doesn't reach threshold.

### Interpretation

- The working point does what it was meant to do: light changes the output of the ON and OFF cells, in the
  right sign. That's the first visual signal past the lamina in the model, apart from the hand-set
  R8 → aMe12 route.
- The failure points to a second missing mechanism: adaptation in the visual path (photoreceptors or lamina).
  That's a different change from a working point, and needs its own source, such as photoreceptor or LMC
  recordings of transient responses.
- Whether v7's onset signal is enough to reach the KCs, or to make the cues distinguishable, hasn't been
  tested, and shouldn't be until the benchmark passes or the criterion is revised **on physiological
  grounds** (for example, if onset alone were judged the relevant part for 1 s cues). Changing it now, after
  seeing the data, would be fitting.
- Papers: neither PDF could be saved. PMC returns a reCAPTCHA page to scripted downloads, and Strother et al.
  has no free copy found. Only citations, notes and quotes are in `docs/PHYSIOLOGY.md`.
- One host, one seed, one stimulus.

### Next time: continue from here

Nothing is running and no brain is loaded. A benchmark run takes about 1–3 minutes.

1. **Decide the next step for v7.** Options: (a) find a source for adaptation in photoreceptors or lamina
   monopolar cells and add it as a separate, tested change; (b) revise the criterion to onset-only, which
   needs a physiological argument written down first; (c) graded output (option 2 from before).
2. **Still open:** T4/T5, Mi4, Mi9 and Tm9 silent; full texts on excitatory antennal-lobe local neurons and
   Strother et al. 2017; dopamine, DPM and KC → KC edges onto KCs as fast excitation; the source of the Mi18
   bilateral response; the 1.3× precursor state; the cross-platform rerun.

## 2026-12-15 — Medulla physiology from the full text of Behnia et al. 2014 (reading only)

Step 1 of the plan below. Behnia et al. 2014 was read in full (main text and Methods). Strother et al. 2017
couldn't be reached (PubMed cookie wall, cell.com 403, no PMC copy found). The details and quotes are in
`docs/PHYSIOLOGY.md`.

### Verdict

**The paper gives a concrete benchmark but doesn't decide between graded and spiking.** In vivo current
clamp: Mi1 and Tm3 depolarize at light onset and hyperpolarize below baseline at offset; Tm1 and Tm2 do the
reverse. The responses are sustained on a grey background. Spiking isn't mentioned, and no resting
potential is reported (held at −50 to −60 mV, "the likely range of physiological resting potentials").

### Interpretation

- Every one of the four cells changes in both directions around its baseline. A spiking cell at silent rest,
  as in the model, can only show the upward half, and can't turn the release of L1 inhibition into an ON
  response. So the model change must give Mi1, Tm3, Tm1 and Tm2 (and plausibly Mi4, Mi9, Tm9) a working point
  from which both directions change output.
- Two ways satisfy that: graded output (rate as a smooth function of voltage, no threshold), or a tonic
  baseline rate set by a constant current. Neither source picks one. The tonic-baseline option fits the
  existing engine (v6 already gives 4 cells, MBON11 and PPL101, a tonic current); graded output needs new
  engine code.
- The benchmark to pass before any gate: for a 1 s full-field light step from dark, Mi1 and Tm3 rise above
  and then fall below baseline; Tm1 and Tm2 fall then rise. The same with signs reversed for a dark step on grey.

### Next time: continue from here

Nothing is running and no brain is loaded.

1. **Decide the medulla model form** (tonic baseline vs graded). Then draft it as a doomfly version on a new
   branch off `main`, v6 untouched, and test it against the benchmark above before any gate.
2. **Still open:** Strother et al. 2017 full text; full texts on excitatory antennal-lobe local neurons;
   dopamine, DPM and KC → KC edges onto KCs as fast excitation; the source of the Mi18 bilateral response;
   the 1.3× precursor state; the cross-platform rerun.

## 2026-12-15 — MeVPMe13 output cut (diagnostic only, no model change)

Step 2 of the plan below. Base and protocol as `left_right.py`: doomfly bc0084f, v6 calibrated, APL ×1,
cholinergic ALLN → ALLN cut in memory, 2 s dark + 1 s cue, weights frozen. Cues: right_blue and blue. The
cut sets all 4,334 output edges of the 2 MeVPMe13 cells to 0, in memory. Files are in
`outputs/diagnostics/2026-12-15-mevpme13-cut/`: `mevpme13_cut.py` (criterion in its docstring),
`mevpme13_cut.jsonl` and `mevpme13_cut.log`.

Criterion, fixed before the data: the burst counts as MeVPMe13-driven if cue-second spikes of Dm8a, Dm8b,
Cm11a–d and Mi18, summed over both sides, fall by at least 90% for both cues.

| Cells (L / R), cue second | Control right_blue | Cut right_blue | Control blue | Cut blue |
|---|---|---|---|---|
| Burst total (both sides) | 2,815 | 239 (−92%) | 4,809 | 392 (−92%) |
| Dm8a | 567 / 655 | 0 / 0 | 969 / 1,101 | 0 / 0 |
| Dm8b | 208 / 182 | 0 / 0 | 361 / 299 | 0 / 0 |
| Cm11b | 285 / 265 | 0 / 0 | 463 / 435 | 0 / 0 |
| Mi18 | 82 / 81 | 126 / 113 | 148 / 199 | 177 / 215 |
| MeVPMe13 | 59 / 59 | 0 / 7 | 92 / 93 | 0 / 8 |
| L1, Tm1, aMe12, Dm9 | — | unchanged (within 2–15%) | — | unchanged |

### Verdict

**The criterion is met: the burst is MeVPMe13-driven** (91.5% and 91.8% drop). With the cut, Dm8a, Dm8b and
all Cm11 types fall to 0 on both sides. The control reproduces the `left_right.py` runs exactly.

- **Initiation is on the right.** With its output cut, the right MeVPMe13 still fires 7–8 spikes and the left
  one fires none, for both cues, including blue, which lights both eyes. The left cell is recruited only through
  the right one. That fits the weaker left eye in the graph (half the left R1–R6). This part of the inference
  is supported but still not tested directly.
- **Mi18 isn't part of it.** It keeps firing on both sides with the cut (slightly more), so its bilateral
  response has another source, not traced.
- Upstream activity (lamina, Tm1, aMe12, Dm9) is unchanged, so the cut removes the burst without changing
  the feed-forward input.

### Interpretation

- What the cues evoked beyond the lamina (outside aMe12 and a little Tm1) was a single bilateral recruitment
  through 2 cells. It carries no columnar or left/right information. So the model has no visual cue code in
  the medulla, not just in the calyx.
- That doesn't change the plan: the optic-lobe question (ON/OFF light responses in Mi1, Tm3, Tm1, Tm2) is the
  next decision. The MeVPMe13 loop is another case of a self-starting loop from a silent pool, like the
  antennal lobe; a model with active medulla baselines may behave differently there too.
- One host, one seed, two cues.

### Next time: continue from here

Nothing is running and no brain is loaded.

1. **Read Behnia et al. 2014 and Strother et al. 2017 in full** (needs a page fetch; see `docs/PHYSIOLOGY.md`).
   Then decide the medulla model change and draft it on a new doomfly branch off `main`, v6 untouched, tested
   against the ON/OFF benchmark first.
2. **Still open:** full texts on excitatory antennal-lobe local neurons; dopamine, DPM and KC → KC edges onto
   KCs as fast excitation; the source of the Mi18 bilateral response; the 1.3× precursor state; the
   cross-platform rerun.

## 2026-12-15 — Medulla physiology, and why left_blue fails past the lamina (diagnostic only, no model change)

Steps 1 and 2 of the plan below. Base and protocol as the optic-lobe trace: doomfly bc0084f, v6 calibrated,
APL ×1, cholinergic ALLN → ALLN cut in memory, 2 s dark + 1 s cue, weights frozen. Files are in
`outputs/diagnostics/2026-12-15-left-right/`: `left_right.py`, `left_right.jsonl` and `left_right.log`.
Cues: left_blue, right_blue and blue. The physiology notes are in `docs/PHYSIOLOGY.md`. Side is the soma side.

| Cells (side) | Dark | left_blue | right_blue | blue |
|---|---|---|---|---|
| R1–R6 (L / R) | 0 / 0 | 109,397 / 14,580 | 10,154 / 226,042 | 119,550 / 240,621 |
| R8p (L / R) | 0 / 0 | 22,292 / 262 | 264 / 20,438 | 22,554 / 20,703 |
| L1 (L / R) | 46,510 / 46,933 | 33,418 / 44,852 | 44,979 / 24,305 | 31,902 / 22,239 |
| Dm8a (L / R) | 0 / 0 | 0 / 0 | 567 / 655 | 969 / 1,101 |
| Cm11b (L / R) | 0 / 0 | 0 / 0 | 285 / 265 | 463 / 435 |
| MeVPMe13 (L / R) | 0 / 0 | 0 / 0 | 59 / 59 | 92 / 93 |

### Verdict

**The responses beyond the lamina that right_blue and white evoke are a bilateral all-or-nothing
recruitment, not visual coding, and left_blue simply doesn't reach its threshold.**

- **Dm8a, Dm8b, Cm11 and Mi18 fire equally on both sides** for right_blue, although only the right eye is lit.
  The two MeVPMe13 cells (one per side) link the medullas. Each excites Dm8a (about 1,050 units), Dm8b and
  Cm11 in the opposite medulla. Cm11a feeds back onto MeVPMe13, and the two MeVPMe13 cells excite each
  other. All of it is silent in the dark and switches on together.
- **The left eye drives the lamina less.** The graph has 1,107 left R1–R6 against 2,228 right (R8 is
  symmetric: 402 and 409). Left-lamina L1 drops 28% for left_blue; right-lamina L1 drops 48% for right_blue.
  The weaker left-eye input is the likely reason left_blue stays below the recruitment threshold. That's an
  inference from the counts, not tested by a cut.
- So even the cue that "works" (right_blue) gives a bilateral, non-columnar burst. Its Dm8a response carries
  no left/right information.

### Physiology (abstracts only)

Behnia et al. 2014 (in vivo current clamp): Mi1 and Tm3 respond to light increments, Tm1 and Tm2 to
decrements. Molina-Obando et al. 2019: L1 and its targets Mi1/Tm3 have opposite-sign calcium responses, so the
model's inhibitory L1 → Mi1 sign is right. What the model lacks is any way for less inhibition to become more
output: Mi1 and Tm3 rest silently 7 mV below threshold. Whether the real cells are graded or spiking isn't
confirmed at abstract level.

### Interpretation

- The light-response benchmark (ON cells up for increments, OFF cells up for decrements) is a clear,
  sourced target for an optic-lobe model change. The model fails it on both sides, independent of the
  eye asymmetry.
- The eye asymmetry comes from the reconstruction (half as many left R1–R6). A model change shouldn't
  compensate for it by tuning. Cues should be chosen or interpreted knowing that the left eye is weaker in the graph.
- The MeVPMe13 loop is a third self-exciting recruitment, after the antennal lobe and the VNC loop. Each
  starts from a silent pool with recurrent excitation and no baseline. This pattern looks systemic in the
  spiking model, and may share a cause: graded or tonically active cells modelled as silent spiking units.
- One host, one seed, three cues. Inferences on threshold crossing are untested.

### Next time: continue from here

Nothing is running and no brain is loaded. A 3 s run takes about 35–45 s with the loop cut.

1. **Read Behnia et al. 2014 in full** (resting potential, spikes or none, response amplitudes) and
   Strother et al. 2017 (Mi4/Mi9 baseline). Decide on that basis between a depolarized or graded medulla
   and a measured baseline rate. Then draft a doomfly version on a new branch off `main`, v6 untouched, with the
   benchmark from `docs/PHYSIOLOGY.md` as its test, before any gate.
2. **Test the left/right inference cheaply:** cut MeVPMe13 output (2 cells) for right_blue and blue. If
   Dm8a/Cm11 activity vanishes, the bilateral burst is MeVPMe13-driven.
3. **Still open:** full texts on excitatory antennal-lobe local neurons; dopamine, DPM and KC → KC edges onto
   KCs as fast excitation; the 1.3× precursor state; the cross-platform rerun.

## 2026-12-15 — Where optic-lobe activity stops (diagnostic only, no model change)

This is step 1 of the 12-14 plan. Base: doomfly bc0084f, v6 calibrated brain, APL→KC ×1, cholinergic
ALLN → ALLN edges cut in memory (as on 12-14). Protocol: 2 s dark, 1 s cue, weights frozen. Cues:
white, left_blue and right_blue. Files are in `outputs/diagnostics/2026-12-15-optic-lobe-trace/`:
`optic_lobe_trace.py`, `optic_lobe_trace.jsonl`, `optic_lobe_trace.log` and `photoreceptor_signs.json`. It's a
measurement with no criterion. A display quirk in the log: in the "drive" column for an inhibitory
input, the value is shown with the sign flipped (positive). The jsonl stores inhibitory drive as a negative value.

| Cell type | Dark second | white | left_blue | right_blue |
|---|---|---|---|---|
| R1–R6 | 0 | 436,888 | 123,977 | 236,196 |
| L1 | 93,443 | 50,863 | 78,270 | 69,284 |
| L2 | 42,201 | 26,433 | 36,753 | 32,819 |
| L3 | 61,865 | 43,390 | 55,455 | 52,383 |
| Mi1, Tm3, Mi4, Mi9, Tm9, T4a, T5a | 0 | 0 | 0 | 0 |
| Tm1 (1,777 cells) | 97 | 490 | 119 | 381 |
| Dm8a | 0 | 2,017 | 0 | 1,222 |
| VPNs that feed KCs (MeVP41, LoVP42, MeVP36, aMe26, aMe20, LoVP71) | 0 | 0 | 0 | 0 |
| Optic-lobe types active in the cue | — | 129 | 29 | 122 |

### Verdict

**Activity stops between the lamina and the medulla columnar neurons.** The lamina monopolar cells L1–L3
fire tonically in the dark (about 24–53 Hz per cell), and light lowers their rate, the right direction
for cells that photoreceptors hyperpolarize. The columnar medulla neurons that carry the ON and OFF
pathways (Mi1, Tm3, Mi4, Mi9, Tm2, Tm9) are silent in the dark and stay silent for every cue, as do T4 and
T5. Tm1 barely fires. The main excitatory inputs of the silent VPNs (MeTu1 onto aMe26, MeTu4c onto LoVP42,
Tm5a onto MeVP36, MeVP1 onto aMe20) don't fire either.

- **Every photoreceptor output edge is inhibitory.** R1–R6 and R8 are histaminergic and the rule makes
  histamine −1. That's right for the lamina (histamine-gated chloride channels). It also makes R8 → Dm9, Mi15,
  Mi4, Tm20 and the rest inhibitory, and the only exception is the hand-corrected R8 → aMe12.
- **No baseline in the medulla for disinhibition to act on.** In the fly, ON responses come from releasing
  inhibition (light lowers L1, and L1's glutamate inhibits Mi1). In the model, Mi1 and Tm3 sit at rest with
  no tonic current, so less inhibition from L1 can't make them fire. Their excitatory inputs (L5 11.9, L3 5.5
  units per cell for Mi1) are far too small at the lamina's rates.
- **The OFF side is also subthreshold.** Tm1 gets 31.8 units per cell from L2, which fires at about 24 Hz in
  the dark. That's about 760 units·Hz against about 1,400 needed (12-14 estimate), and light only lowers L2.
- **The left_blue cue drives almost nothing beyond the lamina** (29 active types against 122–129). Dm8a,
  Cm11 and Mi18 respond to white and right_blue but not left_blue. This fits the KC result (left_blue drove one
  KCg-s1 cell), but the cause of the asymmetry hasn't been traced.

### Interpretation

- The visual stall is a property of the neuron model, not of a wrong sign. Real medulla neurons are mostly
  graded, non-spiking and sit at a depolarized resting potential, so both disinhibition and small excitatory
  changes move their output. In the model each is a spiking LIF cell that rests 7 mV below threshold with
  silent inputs. So signals that work by lowering activity (all of the photoreceptor output) can't propagate.
  doomfly's engine docstring already declares the retina and lamina a "coarse spiking approximation to graded
  cells". This shows the approximation fails at the next layer.
- Possible model directions, none justified yet: graded (non-spiking) or tonically depolarized medulla
  columnar cells; a baseline rate in the medulla matched to recordings (Mi1, Tm3, Mi9, Tm1 and so on have
  measured resting activity); or an explicit sign-inverting light encoder for the ON pathway, like the
  R8 → aMe12 fix but systematic. Each is a new doomfly version with physiological grounds, not a gate fit.
- One host, one seed, three cues, loop cut.

### Next time: continue from here

Nothing is running and no brain is loaded. A 3 s run takes about 60–110 s on this host.

1. **Decide the optic-lobe model question.** Find measured resting membrane potentials or baseline rates
   for Mi1, Tm3, Mi4, Mi9, Tm1, Tm2 and Tm9 (Behnia et al. 2014 and Strother et al. 2017, to be checked), and
   whether they're graded or spiking. Record them in `docs/PHYSIOLOGY.md`. This decides which of the
   directions above has grounds.
2. **Trace the left/right asymmetry:** why left_blue doesn't reach Dm8a, Cm11 or Mi18. Check the eye-side
   mapping of `uv` and `r8_uv` (`doom_learning_v2/visual.py`).
3. **Still open from 12-14:** full texts on excitatory antennal-lobe local neurons (`docs/PHYSIOLOGY.md`); the
   dopamine, DPM and KC → KC edges onto KCs as fast excitation; the 1.3× precursor state; the cross-platform rerun.

## 2026-12-14 — Visual drive into the calyx, with the antennal-lobe loop cut (diagnostic only, no model change)

This is step 2 of the plan below, plus the physiology check from step 1. Base: doomfly bc0084f, v6
calibrated brain, APL→KC ×1. Two parts:

- **Wiring** (no simulation): `outputs/diagnostics/2026-12-14-calyx-visual-wiring/`
  (`calyx_visual_wiring.py`, `.json`, `.log`). "Visual" here means presynaptic cells with superclass
  visual_projection, visual_centrifugal, ol_intrinsic or ol_sensory. Thresholds come from the engine constants:
  rest −52 mV, threshold −45 mV, one spike gives 0.158 mV per unit efficacy at peak and 5.0 mV·ms of area.
  So one synchronous volley needs 44 efficacy units, and a steady mean needs 1,400 units·Hz.
- **Simulation**: `outputs/diagnostics/2026-12-14-calyx-visual-drive/` (`calyx_visual_drive.py`,
  `.jsonl`, `.log`). The 16,465 cholinergic ALLN → ALLN edges were cut in memory. Gate protocol up to cue
  end (2 s dark, 1 s cue), weights frozen. Cues left_blue, right_blue, white and blue. This is a measurement
  with no criterion.
- **Physiology**: `docs/PHYSIOLOGY.md`.

### Wiring

| KC type | Cells | Median ALPN input per cell | Median visual input per cell | Cells with any visual input | Visual rate for threshold, median / best cell |
|---|---|---|---|---|---|
| KCg-m | 1,342 | 36.9 | 0 | 17 | — |
| KCab-s/m/c | 1,681 | 22–27 | 0 | 1 | — |
| KCg-d | 206 | 0 | 9.4 | 204 | 150 Hz / 42 Hz |
| KCab-p | 129 | 0 | 2.8 | 108 | 509 Hz / 102 Hz |
| KCg-s1 | 2 | 1.5 | 108 | 2 | about 13 Hz |

- Over all KCs, excitatory input is 2,937 units from visual cells against 107,338 from ALPN. The median
  olfactory KC (KCg-m) reaches threshold with its projection neurons at about 38 Hz. The median visual KC
  (KCg-d) needs **all** its visual inputs firing at about 150 Hz. No KC except the 2 KCg-s1 reaches
  threshold from one volley of all its visual inputs.
- Main visual inputs: aMe12 (6 cells, 491 units, one hop from R8, the R8 → aMe12 sign set by hand in v2),
  aMe26 (onto KCab-p), and MeVP41, LoVP42, MeVP36, aMe20 and LoVP71 (onto KCg-d), all 2–3 hops from the
  photoreceptors.
- **Side finding, not followed up:** KCs also get large excitatory input from other KCs (317k units, more
  than from ALPN), from dopaminergic neurons (62k) and from DPM (9k). Dopamine and the DPM transmitter get
  +1 by the default rule, so the model treats them as fast excitation onto KCs. In the fly these act
  mostly as modulators on KC axons. Worth checking as a separate model question.

### Simulation (loop cut)

| Cue | R1–R6 / R8 spikes in cue | Visual inputs to KCs that fire (spikes) | KC spikes in cue (cells) |
|---|---|---|---|
| left_blue | 124k / 23k | aMe12 408 | 4 (1 KCg-s1) |
| right_blue | 236k / 21k | aMe12 278, MeVPLo2 65, LoVC18 36, others ≤14 | 6 (the same KCg-s1) |
| white | 437k / 106k | aMe12 737, MeVPLo2 129, 5thsLNv_LNd6 64, others ≤19 | 28 (2 KCg-s1, 2 KCg-d) |
| blue | 360k / 43k | aMe12 728, MeVPLo2 127, 5thsLNv_LNd6 53, others ≤18 | 26 (2 KCg-s1, 2 KCg-d) |

All counts were 0 in the dark second.

### Verdict

**Light reaches the photoreceptors but not the visual projection neurons that feed the KCs. aMe12, the
one input with a hand-corrected direct route from R8, is the only exception. On top of that, the
visual wiring onto KCs is too weak to drive them.** Of the 224 visual cells that synapse onto KCs, only
aMe12 fires much. MeVP41, LoVP42, MeVP36, aMe26, aMe20 and the LoVP types stay silent for every cue. The
KC response is almost entirely the 2 KCg-s1 cells, which get 108 units of visual input each. left_blue and
right_blue drive the same single cell, so the task cues have no KC code to tell them apart.

### Physiology check (step 1, abstracts only)

Yaksi & Wilson 2010: excitatory local neurons excite projection neurons mainly through gap junctions
(not reduced by chemical block, abolished by a gap-junction mutation). Huang et al. 2010: eLN ↔ PN
pairs are connected by both cholinergic synapses and gap junctions. The model has no gap junctions.
Neither abstract describes eLN → LN connections, which are the edges the runaway needs. **There's no
justification yet for changing the model.** It needs the full texts (`docs/PHYSIOLOGY.md`, "Still to read").

### Interpretation

- The vision gate has three separate blocks. (1) The antennal-lobe loop: excitation runs away. (2) The
  optic lobe: photoreceptor activity doesn't reach the visual projection neurons that feed the calyx,
  except through the hand-set R8 → aMe12 edge. (3) The calyx: even active visual input is far below the
  olfactory scale per KC. Fixing (1) exposes (2) and (3).
- (3) partly reflects the connectome itself: visual KCs are few and get few visual synapses. With one
  uniform efficacy scale, they can't fire at visual-PN rates the model could plausibly produce. Any change
  to that needs a physiological reason, not the gate.
- The default cues were chosen because blue half-fields recruited distinct KCg-d cells in the doomfly v2 assay
  (`flyjack/cues.py`). This suggests that response was mostly aMe12 → KCg-d/s1, a single hand-set route.
- One host, one seed, four cues, loop cut. The optic-lobe stall hasn't been located yet.

### Next time: continue from here

Nothing is running and no brain is loaded. A 3 s run takes about 35 s with the loop cut.

1. **Locate where optic-lobe activity stops**: record spikes by layer and type (lamina L1–L5, medulla
   Mi/Tm/TmY/Dm, lobula, lobula plate) during the cue, with the loop cut, then follow back from the silent
   VPNs (MeVP41, LoVP42, MeVP36, aMe26) to their silent inputs. Check whether the photoreceptor → lamina
   sign (histamine, which the rule makes inhibitory) means the ON pathway gets no excitation.
2. **Read the full texts** listed in `docs/PHYSIOLOGY.md` before any antennal-lobe change.
3. **Separate model question:** the dopamine, DPM and KC → KC edges onto KCs treated as fast excitation.
4. **Still open:** the 1.3× precursor state (the VNC loop plus the central complex), and the cross-platform
   rerun of the vision gate.

## 2026-12-14 — Cholinergic LN → LN cut at the default APL strength (diagnostic only, no model change)

This is step 2 of the graded-scale plan below. Base: doomfly bc0084f, v6 calibrated brain with
APL→KC unchanged (×1), so this is the model exactly as the 12-07 vision gate ran it. Gate
protocol, weights frozen, learning off. Cues: right_blue, blue and horizontal. Each cue was run
twice: once with no change (matched control) and once with the 16,465 cholinergic ALLN → ALLN
edges cut in memory. Files are in `outputs/diagnostics/2026-12-14-alln-cut-apl1/`:
`alln_cut_apl1.py` (the criterion is in its docstring), `alln_cut_apl1.jsonl` and
`alln_cut_apl1.log`. Criterion as before; the cut counts as necessary at ×1 if the control
forms a plateau and the cut forms none, for every cue.

| Cue | Control: ratio | Control: KC spikes, cue / last second | Cut: ratio | Cut: KC spikes, cue / last second |
|---|---|---|---|---|
| right_blue | 3.04, plateau | 4,829 / 9,287 | 1.30 | **6** / 0 |
| blue | 2.96, plateau | 26 / 9,108 | 1.28 | 26 / 0 |
| horizontal | 2.95, plateau | 2 / 8,902 | 1.27 | 2 / 0 |

### Verdict

**The cut is necessary at the default APL as well. It removes both the network plateau and
the KC runaway after every cue.** The control reproduces the 12-07 gate exactly (right_blue:
4,829 KC spikes during the cue and 9,287 in the last second, the same values).

- **With the cut, APL strength makes no difference.** All three cut runs at ×1 are
  bit-identical to the cut runs at ×3 (`net_per_100ms` equal in every bin). With the loop gone,
  KCs barely fire, so APL→KC inhibition has nothing to act on.
- **The large KC response to right_blue was the loop, not vision.** With the cut, right_blue
  drives 6 KC spikes during the cue, not 4,829. In the control, the antennal lobe ignites
  partway through the cue (about 560 ms after onset, 12-13 trace), and KC firing follows,
  presumably through the projection neurons into the calyx.

### Interpretation

- The KC runaway that failed gates V2 and V4 on 12-07, and that APL couldn't contain on 12-13,
  isn't a mushroom-body problem. It's driven from the antennal lobe through the cholinergic
  LN → LN loop. That explains why no APL strength in the 12-13 sweep contained it.
- **Removing the loop would not pass the vision gate.** Without it, all three cues drive almost
  nothing in the KCs (2–26 spikes in the 1 s cue). Combined with 12-07 (left_blue 4 spikes,
  white 28), the visual input to the calyx is close to silent for every task cue. Gate V1 (each
  cue recruits a sparse KC set) would still fail, now for every cue, not only LOW. The open
  item "visual drive for LOW into the calyx" is really visual drive for all cues.
- So two independent problems block the experiment: the antennal-lobe loop (runaway) and
  weak visual drive into the KCs (no cue code). Fixing the first exposes the second; neither
  has a justified model change yet.
- One host, three cues, one seed. Necessity by lesion only.

### Next time: continue from here

Nothing is running and no brain is loaded. Each run takes about 70–190 s on this host.

1. **Check the physiology** of excitatory antennal-lobe local neurons (unchanged from the plan
   below). This decides whether the LN → LN coupling in the model can be changed.
2. **Trace visual drive into the calyx with the loop cut**, so the runaway doesn't mask it:
   which visual projection neurons reach KCs, how much input each KC gets during each cue,
   and how far below threshold the KCs sit. Start from the wiring (no simulation), as with the
   local-neuron analysis.
3. **Still open:** the 1.3× precursor state (the VNC loop plus the central complex), and the
   cross-platform rerun of the vision gate.

## 2026-12-14 — Graded scale on cholinergic LN → LN edges (diagnostic only, no model change)

This is step 3 of the transmitter-cut plan below. It's a probe to see where the plateau goes
away, not a value to adopt. Same base and protocol as the transmitter cuts (doomfly bc0084f, v6
calibrated brain, APL→KC ×3, weights frozen). The 16,465 ALLN → ALLN edges from cholinergic
cells were scaled in memory. Files are in `outputs/diagnostics/2026-12-14-alln-ach-scale/`:
`alln_ach_scale.py` (the criterion is in its docstring), `alln_ach_scale.jsonl` and
`alln_ach_scale.log`. Criterion as before: a plateau forms if the last recovery second is above
1.5 × the dark baseline second. ×1 and ×0 come from earlier runs and weren't rerun.

| Scale | right_blue | blue | horizontal | Cues with plateau |
|---|---|---|---|---|
| ×1 (no change, 12-13) | 2.9 | 2.9 | 2.9 | 3 / 3 |
| ×0.75 | 2.93 | 2.84 | 2.91 | 3 / 3 |
| ×0.5 | **2.91** | 1.28 | 1.29 | 1 / 3 |
| ×0.25 | 1.29 | 1.28 | 1.28 | 0 / 3 |
| ×0 (cut, 12-14) | 1.30 | 1.28 | 1.27 | 0 / 3 |

### Verdict

**The plateau is all or nothing, and the switch lies near half strength.** At ×0.75 every cue
still reaches the full plateau (2.84–2.93×, the same as no change). At ×0.5 one cue of three
does, again at full height (right_blue, 2.91×). At ×0.25 none does. No run ended between 1.4×
and 2.8×: the network either stays at the 1.3× precursor level or reaches the full plateau.

- When the antennal lobe doesn't ignite, the scaled edges carry nothing. The no-plateau runs at
  ×0.5 and ×0.25 match the full cut almost exactly: blue gave 341,455 spikes in the last second
  at ×0.5, ×0.25 and ×0. Local neurons fire 100–210 spikes in the last second, projection neurons 2–7.
- Weakening these edges changes **whether** the plateau starts, not **how high** it goes. That
  fits a bistable recurrent pool with a threshold, not a gain that scales the output.
- This differs from the partial cuts on 12-14 (lLN1_bc out, ambiguous cells flipped), which
  gave lower plateaus of 2.0–2.45×. Those removed or inverted whole cells' output, including
  their edges onto projection neurons, so the plateau's makeup changed. Here only the LN → LN
  edges change, and the plateau, once reached, is the same.

### Interpretation

- The margin is small. A 25% reduction of these edges changes nothing, and a 50% reduction
  still lets one cue ignite. A plausible model change would have to weaken excitatory LN → LN
  coupling by more than half before it reliably stopped the runaway at this APL value. Whether
  any such change is justified depends on the physiology, not on this curve.
- A threshold this close to cue identity at ×0.5 (one cue ignites, two don't) is the same
  fragility seen across platforms on 12-07. A fix that sits near the threshold would not be
  robust, so it would have to clear it by a wide margin, or come from a different mechanism.
- One host, APL ×3, three cues, one seed. The exact threshold between ×0.25 and ×0.75 isn't
  pinned down, and it shouldn't be tuned.

### Next time: continue from here

Nothing is running and no brain is loaded. Each run takes about 90–140 s on this host.

1. **Check the physiology** of excitatory antennal-lobe local neurons (step 1 of the
   transmitter-cut plan below). This decides whether any model change is justified; the scale
   curve does not.
2. **The same LN → LN cut at the default APL (×1)**, to see whether the antennal-lobe loop
   is also what drives the runaway without the APL boost.
3. **Still open:** the 1.3× precursor state (the VNC loop plus the central complex), visual
   drive for LOW into the calyx, and the cross-platform rerun of the vision gate.

## 2026-12-14 — Cuts of antennal-lobe local neuron edges by transmitter (diagnostic only, no model change)

This is step 1 of the wiring plan below. Base: doomfly bc0084f (v6 calibrated brain), APL→KC
×3, gate protocol, weights frozen, learning off. Cues: right_blue, blue and horizontal. Cell
sets use the MaleCNS consensus transmitter, as the graph's sign rule does. Every change was
made in memory only. Files are in `outputs/diagnostics/2026-12-14-alln-transmitter-cuts/`:
`alln_cuts.py` (the cut definitions and criterion are in its docstring), `alln_cuts.jsonl` and
`alln_cuts.log`.

Criterion, fixed before the data and the same as in `runaway_cuts.py`: a plateau forms if the
whole network fires more than 1.5 × its dark baseline second in the last recovery second. A
cut counts as necessary if no plateau forms for any cue. With no cut the ratio is 2.9 for all
three cues. The dark baseline was 267,357 spikes in every run, so no change affected the dark
state.

| Change (edges) | right_blue | blue | horizontal | Necessary? |
|---|---|---|---|---|
| Cholinergic LN → LN edges cut (16,465) | 1.30 | 1.28 | 1.27 | **Yes** |
| All cholinergic LN output cut (75,997) | 1.31 | 1.30 | 1.39 | **Yes** |
| Ambiguous-sign LNs (69 cells) flipped + → − (29,103) | **2.03, plateau** | 1.28 | **2.03, plateau** | No |
| lLN1_bc output cut (15,980) | **2.45, plateau** | **2.45, plateau** | **2.03, plateau** | No |

### Verdict

**The loop is the excitation that cholinergic local neurons send to other local neurons.
Cutting those 16,465 edges, 0.06% of the graph, removes the plateau after every cue.** The
network stops at 1.27–1.30× dark, the same precursor level as cutting all local-neuron output
on 12-13. The antennal lobe stays nearly silent: 87–128 local-neuron spikes and 3–6
projection-neuron spikes in the last second, against about 47k and 36k at the plateau. The
VNC loop (18k) and the central complex (24k) stay on.

- **Cutting all cholinergic output** gives the same result (1.30–1.39). The extra edges onto
  projection neurons and receptors add nothing beyond the LN → LN cut.
- **Flipping the ambiguous-sign cells** lowers the plateau (2.03× against 2.9×). After blue
  the network didn't ignite at all. After the other two cues it did, and the cholinergic
  local neurons fired 22k spikes per second. The +1 default for unclear cells feeds the loop,
  but the loop doesn't depend on it.
- **Cutting lLN1_bc alone** lowers the plateau to 2.03–2.45× but doesn't prevent it. Other
  cholinergic types carry the loop without it (lLN2X12, lLN2T_a–e and others; 137 cells in
  all).

### Interpretation

- The 12-13 cut showed that local-neuron output is needed. This cut narrows it to one edge
  class: chemical excitation from cholinergic local neurons onto other local neurons. It
  matches the wiring analysis: 80% of the excitatory LN → LN drive comes from these cells,
  and inhibition onto local neurons is weak (90% of their input is excitatory).
- The plateau level depends on how much excitatory LN drive is left. The no-cut plateau is
  2.9×; removing lLN1_bc or flipping the ambiguous cells gives 2.0–2.5×; removing all
  cholinergic LN → LN edges leaves no plateau. That fits a recurrent pool with a threshold.
- **Not yet a model error.** The cells are cholinergic, and the main type's transmitter is
  ground truth. The candidate is how the model treats their output: fast chemical excitation
  at the same scale as every other synapse, with no gap junctions, against literature that
  (as I recall it, unchecked) places much of the excitatory local neurons' effect on
  electrical coupling. This must be checked against the physiology before any change.
- Necessity by lesion on one host and one APL value (×3). It hasn't been checked for
  sufficiency, at the default APL, or across platforms. The 1.3× precursor state (the VNC
  loop plus the central complex) remains and is a separate open problem.

### Next time: continue from here

Nothing is running and no brain is loaded. Each cut takes about 80–140 s per cue on this host.

1. **Check the physiology before any change.** Find what is known about excitatory
   (cholinergic) antennal-lobe local neurons: their chemical synapses onto other local
   neurons, the receptors involved, electrical against chemical coupling, and measured
   strengths. Shang et al. 2007, Huang et al. 2010 and Yaksi & Wilson 2010 are the starting
   points. Record the sources in `docs/`.
2. **If the physiology supports a weaker or different eLN → LN coupling,** draft a doomfly model
   version (new branch off `main`, v6 untouched) that changes it on those grounds only. Then
   rerun the vision gate, not just the cut protocol.
3. **Cheap checks still worth doing first:** the same LN → LN cut at the default APL (×1);
   a graded scale on the cholinergic LN → LN edges (for example ×0.5, ×0.25) to see where the
   plateau disappears (a probe, not a fit to be adopted).
4. **Still open:** the 1.3× precursor state (the VNC loop plus the central complex), visual
   drive for LOW into the calyx, and the cross-platform rerun of the vision gate.

## 2026-12-14 — Antennal-lobe local neurons: signs and strengths (wiring only, no simulation)

This is step 1 of the 12-13 plan. Base: doomfly bc0084f, v6 calibrated brain. Efficacy is
synapse count × sign × 0.275; v6 edge corrections touch photoreceptors only, and no local or
projection neuron has tonic current. Sign rule (`doom/transmitters.py`): ACh +; GABA, glutamate
and histamine −; missing, conflicting or modulator-only transmitters default to +1. Files are in
`outputs/diagnostics/2026-12-13-alln-wiring/`: `alln_wiring.py`, `alln_wiring.json` and
`alln_wiring.log`. Efficacies below are summed |efficacy| in model units.

### Verdict

**The signs follow the transmitter predictions exactly, so the sign rule has no bug. Even so,
two thirds of the local neurons' output is excitatory, and most of it goes to other local
neurons.** That gives a recurrent excitatory pool, the likely amplifier behind the plateau. It
comes mainly from cells predicted cholinergic, not from the +1 default for unclear
transmitters.

- **Transmitters (420 cells):** ACh 137, GABA 115, glutamate 99, unclear 67, octopamine 2.
  The model makes 206 cells excitatory and 214 inhibitory. Every cell's sign matches its
  consensus prediction, with unclear and octopamine cells set to +1. 65 cells have ground
  truth, and it agrees with the predictions in every case.
- **Output, excitatory share by target:**

| Target | Excitatory | Inhibitory | Excitatory share |
|---|---|---|---|
| Other local neurons | 136,391 | 41,792 | **0.77** |
| Projection neurons | 80,274 | 45,117 | 0.64 |
| Receptor neurons (ORN/HRN/TRN axons) | 36,355 | 34,367 | 0.51 |
| Everything else | 5,733 | 4,294 | 0.57 |
| All | 258,755 | 125,571 | 0.67 |

- **Who carries the excitatory LN→LN output:** cells predicted cholinergic carry 108,770
  (80%), unclear cells (+1 by default) 26,531 (19%), octopamine 1,091. lLN1_bc alone gives
  38,808 (28%). It is cholinergic by ground truth, 30 of 30 cells.
- **Input:** onto local neurons it is 90% excitatory. Receptors give 188,772 with no
  inhibition, projection neurons give 110,551 against 1,234, and other local neurons 77%. The
  median local neuron is 88% excitatory, and the most inhibited cell is 60%. Input onto
  projection neurons is 78% excitatory (median cell 79%); their inhibition comes mostly from
  local neurons (45,117) and from outside the antennal lobe (31,246).
- **Focus types** (output by target; share of excitatory input):

| Type | Cells | Transmitter (model sign) | → LN | → PN | → receptor | Input exc. share |
|---|---|---|---|---|---|---|
| lLN1_bc | 30 | ACh, ground truth (+) | 38,808 | 21,764 | 1,825 | 0.95 |
| lLN2X12 | 11 | ACh, predicted (+) | 11,615 | 4,889 | 2,136 | 0.91 |
| v2LN30 | 2 | unclear (+ by default) | 5,383 | 7,842 | 137 | 0.90 |
| lLN2P_a | 7 | GABA (−) | 2,684 | 4,456 | 246 | 0.90 |
| lLN2P_b | 12 | GABA, ground truth (−) | 3,544 | 6,157 | 6,573 | 0.96 |
| lLN2P_c | 9 | GABA (−) | 4,763 | 6,602 | 632 | 0.91 |

  Among the six focus types, the first two to ignite in the trace are cholinergic (lLN1_bc
  and lLN2X12), and v2LN30 is excitatory only by default. The lLN2P types are GABAergic; they
  ignite with the others but are fed 90–96% excitatory input. The largest unclear type,
  lLN2F_a (4 cells, 20,853 output, +1 by default), mostly targets other local neurons
  (9,896) and receptor neurons (7,747).

### Interpretation

- **A sign error isn't the main candidate.** The excitatory loop between local neurons is
  80% cholinergic cells. lLN1_bc, the biggest single source of extra spikes in the 12-13
  trace, is cholinergic by ground truth. Flipping the unclear cells could remove at most
  19% of the excitatory LN→LN drive.
- **A missing mechanism is the stronger candidate.** Cholinergic (excitatory) local neurons
  do exist in the fly antennal lobe. My understanding from the literature (Shang et al. 2007;
  Huang et al. 2010; Yaksi & Wilson 2010) is that they excite projection neurons mostly
  through gap junctions. The model has no gap junctions and treats every chemical synapse
  from these cells as fast excitation of the same strength, so their effect may be
  overestimated. I haven't checked these sources in this session, so this is a lead to
  verify, not a finding.
- **The receptor-axon edges** are about half excitatory and half inhibitory. In the fly,
  local-neuron input onto receptor terminals acts mainly presynaptically, through GABA_B, on
  transmitter release (Olsen & Wilson 2008, also not checked here). The model treats it as
  ordinary somatic input. This fits the 12-13 inference about axo-axonic edges, but the
  receptor-input cut showed these edges aren't needed for the plateau.
- **Inhibition is weak relative to excitation everywhere in the antennal lobe.** 90%
  excitatory input onto local neurons leaves little to stop a recurrent pool once it starts.
  The ×0.275 scale applies uniformly, so the model has no separate inhibitory gain.
- All of this comes from the wiring alone. It shows what could amplify; it doesn't show what
  does. Cause needs the cuts below.

### Next time: continue from here

Nothing is running and no brain is loaded. The analysis runs in about 45 s, so it's cheap to
redo. Next steps:

1. **Cut tests by transmitter**, in memory and with criteria fixed beforehand, using the same
   protocol and plateau criterion as `runaway_cuts.py` (APL ×3, right_blue, blue, horizontal):
   - Cut ALLN→ALLN edges from cholinergic cells only.
   - Cut all output from cholinergic local neurons.
   - Flip the unclear local neurons to −1. Doomfly already has this check for ambiguous
     signs (`ambiguous_sign_reversed`).
   - Cut lLN1_bc output only.
   If cutting the cholinergic LN→LN edges alone removes the plateau, the loop is located.
2. **Check the literature** on how excitatory local neurons act on projection neurons and on
   other local neurons (electrical against chemical), and on presynaptic inhibition of
   receptor terminals. Any model change has to come from this physiology, not from the gate,
   and becomes a new doomfly version branched off `main`, with v6 untouched.
3. **Still open:** what holds the 1.3× precursor state (the VNC loop plus the central
   complex); visual drive for LOW into the calyx; the cross-platform rerun of the vision gate.

## 2026-12-13 — Cuts that test what causes the runaway (diagnostic only, no model change)

This follows up the trace below. Base: doomfly bc0084f (v6 calibrated brain), APL→KC ×3,
gate protocol, weights frozen, learning off. Cues: right_blue, blue and horizontal. Each
cut set the listed edges' efficacy to 0, in memory only. Files are in
`outputs/diagnostics/2026-12-13-runaway-cuts/`: `runaway_cuts.py` (the cut definitions and
criterion are in its docstring), `runaway_cuts.jsonl` and `runaway_cuts.log`.

Criterion, fixed before the data: a plateau forms if the whole network fires more than
1.5 × its dark baseline second in the last recovery second. A cut counts as necessary if
no plateau forms for any cue. With no cut, the ratio is 2.9 for all three cues. The dark
baseline was 267,357 spikes in every run, so none of the cuts changed the dark state.

| Cut (edges removed) | right_blue | blue | horizontal | Necessary? |
|---|---|---|---|---|
| Neck: all brain↔VNC edges (817,529) | 1.00, back to dark | 1.00, back to dark | **2.70, plateau** | No |
| Antennal-lobe local neurons' output (165,061) | 1.29 | 1.31 | 1.29 | **Yes** |
| Inputs onto olfactory, hygro- and thermoreceptor neurons (155,268) | 2.68, plateau | 2.67, plateau | 2.69, plateau | No |

### Verdict

**The output of the antennal-lobe local neurons is needed for the plateau after every
cue. Input onto the receptor neurons' axons isn't, and the brain–VNC loop is needed
after two cues but not after the third.**

- **Antennal-lobe local neurons' output cut:** no plateau after any cue. The network
  stops at 1.3× dark. That's the stage-1 level from the trace, with the VNC still on
  (18–20k spikes in the last second, from 0 in the dark) and the central complex on
  (22–24k). The plateau goes, but the loop that runs before it stays.
- **Neck cut:** after right_blue and blue, the network returns fully to dark. After
  horizontal, the plateau still forms with the VNC silent (2.70×). In that run, the
  central complex comes on at cue end (about 2k spikes per 100 ms). Then, about 1.2 s
  after cue onset, the antennal lobe ignites in a single 100 ms bin: local neurons go
  from 73 to 6,055 and projection neurons from 1 to 6,818. So the VNC loop is one way
  in, not the only one. DNg33 keeps firing at about 385 spikes per second with the neck
  cut after all three cues, so it holds itself up on the brain side.
- **Receptor-input cut:** the plateau forms after every cue, slightly lower than with
  no cut (about 715k against 780k spikes per second). So the receptors firing with no
  odour follows from the runaway rather than causing it.

### Interpretation

- **Main finding:** the antennal-lobe local neurons are where the plateau forms. Several
  upstream routes can push the network there: the VNC loop, and something through the
  central complex.
- **The precursor state survives the cut:** after the cue the network stays at 1.3×
  dark, with the VNC and central complex on. This is far below runaway, but it is
  still a lasting change after the cue ends.
- **Next model question:** why do the antennal-lobe local neurons act as an amplifier
  that turns itself on? They are mostly GABAergic in the fly. Check the signs and
  efficacies of their edges in the model, especially LN→LN and LN→PN, and the
  fraction the model treats as excitatory. Silencing them is a probe only. It isn't a
  fix, because real antennal-lobe local neurons have a function.
- This is necessity by lesion on one host and one APL value. It hasn't been checked
  across platforms or for sufficiency.

### Next time: continue from here

Work stopped after the cuts. Nothing is running and no brain is loaded. Start with the
antennal-lobe local neurons (class ALLN, 420 cells):

1. **Check the signs and strengths of their connections**, from the prepared graph and
   the v6 calibrated efficacies, before running any simulation. This step only reads
   the wiring. Steps to it:
   - Look up each local-neuron type's transmitter, using the MaleCNS predictions if the
     annotations have them. Compare it with the sign the model gives the type's
     outgoing edges.
   - Count how much of their output efficacy is excitatory and how much inhibitory.
     Split it by target: other local neurons, projection neurons (ALPN), receptor
     neurons, and everything else.
   - Compare the excitatory input onto each local neuron with its inhibitory input.
     Do the same for the projection neurons.
   - Do this first for the types that ignite first or contribute most: lLN1_bc, lLN2P_a,
     lLN2P_b, lLN2P_c, lLN2X12 and v2LN30.
   - Place the results in a new folder, `outputs/diagnostics/<date>-alln-wiring/`.
2. **If a large share is excitatory** where the fly has GABA (or glutamate acting as an
   inhibitor), that's a candidate model error. Record it, and check doomfly's sign rule
   for the affected transmitters. Any fix becomes a new doomfly model version, branched
   off `main`, with v6 untouched. It has to be justified from the anatomy and
   physiology, not from the gate.
3. **If the signs are right**, find what makes them a self-starting amplifier. Possible
   causes: inhibition between local neurons that frees the projection neurons
   (disinhibition), efficacy scale, or excitatory local neurons (some are cholinergic).
   A probe would then test the specific edge class responsible.
4. **Still open:** what keeps the earlier stage (the VNC loop plus the central complex)
   running at 1.3× dark when the local neurons are cut. Visual drive for LOW
   (left_blue) into the calyx. The cross-platform rerun of the vision gate.

## 2026-12-13 — Which cells ignite the network-wide runaway (diagnostic only, no model change)

This follows the APL sweep below: it is step 5 of the 12-12 plan. Doomfly is at bc0084f
(v6 calibrated brain), unchanged. APL→KC efficacy was ×3, in memory only, so the KCs are
mostly clamped. Gate protocol: 2 s dark, 1 s cue, 3 s dark; weights frozen, learning off.
Cues: right_blue, blue and horizontal, the three that run away. For every cell type, spikes
were recorded per 10 ms bin. Files are in `outputs/diagnostics/2026-12-13-runaway-trace/`:
`runaway_trace.py`, `trace_*.npz`, `analyze_trace.py` and `trace_analysis.json`.
Totals match the sweep's ×3 runs exactly.

The criteria were fixed in `analyze_trace.py` before the data:
- **Threshold:** each type's threshold comes from the dark second before the cue. It is
  the largest of its mean + 5 SD, 2 × its mean, and 1 spike per bin.
- **Sustained:** the type is still above its threshold, on average, in the last
  recovery second.
- **Ignition:** the first 50 ms window after cue onset where the type is above its
  threshold.

### Verdict

**The runaway is a single network state that the cue only triggers, and it builds in
two stages.** First, the cue switches on a small visual → central brain → descending →
VNC loop, which then stays on. Then the antennal lobe ignites, and the network jumps
to its plateau. Whichever cue sets it off, the end state is the same: about 780k spikes
per second (2.9× dark), about 1,240 types and 8,500 cells. Every type's share of the
extra spikes matches across the three cues to within 0.1 points.

### Stage 1: a loop through the VNC (first and persistent, but not the plateau)

| | right_blue | blue | horizontal |
|---|---|---|---|
| First sustained type | PLP231 (4 cells), 40 ms | PLP231, 0 ms | PLP231, 30 ms |
| Loop on (DNg33, ascending AN09A005, untyped central-brain cells, leg INs/MNs) | 400–410 ms | 30–50 ms | 380–400 ms |

Next come PS059, MeVPLo1 (a visual projection neuron), LoVC18 and the descending pair
DNg33. Then VNC leg circuitry fires: IN19A*, IN26X001, dMS2, and the trochanter flexor,
tibia extensor and pleural promotor motor neurons. Ascending neurons (AN09A005, AN27X013,
AN08B047) carry it back up. All of these were silent in the dark second, and all stay on
to the end. This is pattern B from the 12-08 cue sweep, the cue → DNg33 route, now shown
to hold itself up through the VNC. For blue, it is on from 30–50 ms after cue onset. After the
cue ends, it holds the network at about 35k spikes per 100 ms (1.3× dark) for about
0.8 s, before stage 2 begins.

### Stage 2: the antennal lobe (just before the plateau)

| | right_blue | blue | horizontal |
|---|---|---|---|
| AL local neurons ignite (lLN2P_a/b/c; lLN1_bc, lLN2X12) | 560 / 570 ms | 380 / 1,630 ms | 720 / 970 ms |
| ORNs (VA6, DM1), HRN_VP1d, M_lPNm11D | 580–600 ms | 1,630–1,650 ms | 980–1,000 ms |
| Network reaches ~78k per 100 ms | ~800 ms | ~1,800–1,900 ms | ~1,200–1,300 ms |

In all three cues, lLN1_bc, the largest single source of extra spikes (1.9%), ignites
about 200–300 ms before the network jumps to its plateau. The timing varies by more than
a second across cues, but the order doesn't change. Central-complex PEN_a, PEN_b and EPG
ignite between the two stages.

Share of extra spikes in the last second (the same for all three cues): central-brain
intrinsic 81%, VNC intrinsic 5.6%, central-brain sensory 5.1%. By class: AL projection
neurons 16.4%, AL local neurons 13.8%, central complex 5.3%, olfactory receptor neurons
3.6%. 58% have no class annotation. No single type carries more than 2.1%.

### Interpretation

- **The runaway is cue-independent once it starts.** It looks like the network has a
  second stable state, and the cue only decides whether and when the network falls into
  it. This explains the all-or-nothing pattern and the sensitivity to state, platform and
  protocol. A cue-specific KC code can't survive while the network has this state.
- **The VNC loop comes first, but on its own it doesn't create the plateau.** For blue,
  the loop is on from 30–50 ms after cue onset. After the cue, it holds the network at
  only 1.3× dark for about 0.8 s, until the antennal lobe ignites. The
  antennal-lobe local neurons are the step to the plateau, in agreement with 12-08
  pattern C.
- Two things look biologically wrong. Olfactory and hygrosensory receptor neurons fire
  persistently with no odour, driven only by recurrent input (their axon terminals
  receive synapses). And leg motor neurons fire tonically after a visual cue. Both
  suggest the model's axo-axonic and presynaptic connections act as ordinary excitation.
  That's inference: it isn't tested here.
- All of this is ordering and correlation. It doesn't show cause.

### Next

Test cause with in-memory cuts, with criteria fixed beforehand. The question for each
cut: does the plateau still form after right_blue, blue and horizontal?
1. Cut the brain–VNC loop: DN→VNC and ascending→brain edges.
2. Silence the antennal-lobe local neurons' output.
3. Remove the input onto the receptor neurons' axons (ORN, HRN, TRN).
These are probes, not model changes. Any real fix has to come from independent physiology
and go through doomfly as a new model version.

## 2026-12-13 — APL strength sweep, full (diagnostic only, no model change): containment fails

Continues from "Next time: continue from here" under 2026-12-12. The sweep script was
fixed (window key `cue_window`, so the cue label is kept; output written to a durable
path) and rerun in full: APL→KC efficacy ×1.5, ×2, ×3, ×5 × 8 cues = 32 runs, including
the 2 runs from the stopped sweep. Doomfly at bc0084f (v6 calibrated brain), unchanged.
Efficacies were scaled in memory only. Gate protocol: 2 s dark, 1 s cue, 3 s dark,
weights frozen, learning off. Files are in `outputs/diagnostics/2026-12-12-apl-sweep/`:
`apl_sweep.py`, `apl_sweep.jsonl`, `apl_sweep.log` and `analyze_sweep.py`.

The criteria were fixed in `analyze_sweep.py` before any data came in. The thresholds
come from `flyjack/gates.py`:
- **Per run:** at most 15% of KCs active during the cue (V2). At most 2 × baseline + 50
  KC spikes in the last recovery second (V4). A cue counts as responding if at least
  0.5% of KCs are active (V1).
- **Network check (added for this sweep, not a gate check):** spikes over all neurons
  in the last recovery second must be at most 1.5 × the dark baseline second.
- **Per strength:** a strength is "contained" if all 8 cues pass V2, V4 and the network
  check, and right_blue must still respond.
- **Overall:** containment is robust only if it holds at 2 or more adjacent strengths.

### Verdict

**Not robust, and not contained at any strength.** Stronger APL does clamp the KCs, in
a graded way. But V4 passes only at ×5, where right_blue is silenced too. At every
strength, the network outside the KCs runs away after right_blue, blue and horizontal,
reaching about 2.9× its dark level. Per step 5 of the plan, this is recorded as a
failure, and the graded-APL model (step 4) is not built.

| APL→KC | right_blue: active KCs during cue | right_blue: KC spikes, last recovery s | blue / horizontal: KC spikes, last recovery s | Network, last recovery s (right_blue / blue / horizontal) | Cues responding (≥0.5%) |
|---|---|---|---|---|---|
| ×1 (v6, 12-08 gate) | 1,464 (36%) | 9,287 | 9,108 / 8,902 | not recorded in the same form | right_blue |
| ×1.5 | 654 (16.1%), fails V2 | 3,146 | 3,417 / 3,247 | 782k / 785k / 783k | right_blue |
| ×2 | 259 (6.4%) | 1,172 | 1,158 / 1,119 | 782k / 782k / 783k | right_blue |
| ×3 | 35 (0.86%) | 110 | 106 / 118 | 783k / 780k / 779k | right_blue |
| ×5 | 6 (0.15%), fails V1 | 8 | 6 / 7 | 778k / 783k / 778k | none |

The network's dark baseline second is 267k spikes in every run. Black, left_blue, green
and vertical are the same at every strength: 0–1 KCs, no KC recovery spikes, and the
network back at its dark level. White is also unchanged: 4 KCs, 28 spikes, and the
network at 346k in the last second, which is 1.3× dark and passes. The ×1.5 black and
left_blue runs match the stopped sweep exactly.

### Interpretation

- **APL controls how many KCs fire, not whether the runaway happens.** At ×5, KCs fire
  only 6–8 spikes in the last second. Yet the network outside them sits at about
  780k spikes per second after right_blue, blue and horizontal, the same level as at
  ×1.5. The runaway engine is outside the mushroom body. It confirms the 12-12 KC→KC
  result from the other side: clamping the KCs, like cutting their recurrence, leaves
  the network-wide runaway in place.
- **There's no window that works.** Only at ×5 does KC recovery fall under V4's limit,
  and there right_blue stops responding. At ×2–×3, right_blue lands in the band but
  KC recovery is still 2–23× over the limit. That's because the network keeps driving
  the KCs after the cue.
- **V1 can't be fixed by inhibition**, as expected. Only one cue in eight ever reaches
  0.5% of KCs.
- A graded APL might shift these numbers, but it can't remove drive that comes from
  outside the KCs. So building it now would only treat a symptom. This is inference
  from scaled spiking APL, not a test of a graded APL.

### Next

Find out what drives the runaway outside the KCs (step 5 of the 12-12 plan). Start
with the antennal-lobe local neurons that topped pattern C. Use a per-group trace of
the network after right_blue, blue and horizontal at ×3, where KCs are mostly clamped,
to see which group ignites first. Steps 6 (visual drive into the calyx for LOW) and 7
(the cross-platform gate rerun) still stand.

## 2026-12-12 — APL and KC recurrence in the runaway (diagnostic only, no model change)

Scratch scripts run against doomfly at commit bc0084f (v6 calibrated brain), with doomfly
left unchanged. Efficacies were scaled in memory for each run only. The scaling factors
are probes, not proposed model values. Scripts and raw output are in
`outputs/diagnostics/2026-12-12-apl/`. The scripts were run from a scratch folder, and
their output paths still point there.
Protocol as in the vision gate: 2 s dark, 1 s cue, 3 s dark; weights frozen, learning off.

### Verdict

**Stronger APL inhibition contains the right_blue runaway, and removing KC-to-KC
excitation doesn't.** With APL→KC efficacy ×3, right_blue recruits 35 KCs (0.86%,
within the 0.5–15% band) instead of 1,464 (36%). Recovery falls from 9,287 to
110 KC spikes, which still misses V4's limit of 50. Left_blue stays silent under
every condition. This is one value on one cue on one host, so it isn't a gate result.

### APL wiring (`apl_probe.py`)

| | APL_R | APL_L |
|---|---|---|
| KCs reached (of 4,064) | 2,259 | 2,374 |
| Outgoing efficacy onto KCs, sum / mean per edge | −26,274 / −11.6 | −27,681 / −11.7 |
| Incoming efficacy from KCs, sum / mean per edge | +29,793 / +13.1 | +28,054 / +11.6 |

The mean APL→KC edge (−11.6) is comparable to the 15 mV gap from KC rest (−60 mV) to
threshold (−45 mV). 62.8% of all excitatory efficacy onto KCs comes from other KCs (mostly
axo-axonal in this point-neuron model). The next sources are DPM (1.8%) and PAM08 (1.7%).

### Right_blue runaway trace (`apl_runaway.py`, `apl_runaway_trace.json`)

KCs are silent through the 2 s lead-in and for the first 620 ms of the cue. They then
ignite, at 25–381 KC spikes per 10 ms through to the end of recovery. Both APL cells
are silent until ignition, then fire on every bin, at 3–8 spikes per 10 ms for the two
cells combined (mostly 2–3 each, ~200–300 Hz). That's near their refractory ceiling. The runaway continues regardless. Network-wide spikes
rise from ~2,700 to ~4,700 per 10 ms at cue onset, and to ~8,000–10,500 once KCs ignite.

### Efficacy scaling (`apl_sensitivity.py`, `apl_sensitivity.json`)

| Condition | right_blue: active KCs during cue | right_blue: KC spikes in cue | right_blue: last recovery second | left_blue: active KCs |
|---|---|---|---|---|
| v6 unchanged (12-08 gate) | 1,464 (36%) | 4,829 | 9,287 | 1 |
| APL→KC ×3 | 35 (0.86%) | 62 | 110 | 1 |
| KC→KC ×0.5 | 1,346 (33%) | 4,290 | 8,178 | 1 |
| KC→KC ×0 | 1,254 (31%) | 3,970 | 7,902 | 1 |

### APL strength sweep (`apl_sweep.py`, `apl_sweep.jsonl`): stopped at 2 of 32 runs

The planned sweep was APL→KC ×1.5, ×2, ×3 and ×5 over 8 cues. It was stopped by request
after 2 runs, both at ×1.5. Black: 0 KCs. Left_blue: 1 KC, 4 spikes in the cue, 0 in
recovery. Both are unchanged from v6, so these runs say nothing about containment. In
`apl_sweep.jsonl`, the `cue` field was overwritten by the cue-window spike count (a
script bug). The rows are black then left_blue, in the script's cue order.

### Interpretation

- KC-to-KC recurrence isn't the engine. Removing it entirely leaves right_blue at 31%.
  The drive comes from outside the KCs, consistent with the network-wide pattern C in
  the 12-08 cue sweep (antennal-lobe local neurons most active).
- APL has the anatomical reach. In v6 it engages only after ignition, by which time
  even near-maximal spiking can't stop it. A threefold stronger APL prevents
  ignition on right_blue. A graded APL, inhibiting from the first KC spikes, is the
  candidate mechanism. That's inference, not yet tested.
- Inhibition can't fix V1 for LOW. Left_blue drives about 1 KC in every condition.
  That needs more visual drive into the calyx.
- Open: whether containment holds over a range of APL strengths and across all cues,
  or only near one value (the stopped sweep). Tuning APL strength until the gate
  passes would be circular, because the gate's band is based on reported KC sparseness.
  Any model value has to be fixed from independent physiology before a gate run.

### Next time: continue from here

Work stopped partway through the APL strength sweep. To pick up:

1. **Fix the sweep script.** In `outputs/diagnostics/2026-12-12-apl/apl_sweep.py`, the
   result dict's `cue` key is overwritten by `**win`. Rename the window key (for
   example to `cue_window`) or store the label as `cue_label`. Also point `OUT` at a
   durable path such as `outputs/diagnostics/<date>-apl-sweep/apl_sweep.jsonl`
   instead of the scratch folder.
2. **Rerun the sweep in full.** That's 32 runs: ×1.5, ×2, ×3, ×5 × 8 cues, about an
   hour on this host. Rerun the 2 finished ×1.5 runs too, so the file is complete and
   consistent. Make sure the flyjack interactive brain is unloaded (`status` shows
   `session: null`), then run it from doomfly:
   `cd ~/doomfly && PYTHONPATH=$PWD .venv-neural/bin/python <path>/apl_sweep.py`.
   Run it in the background. It appends one JSON line per run, so a stopped run
   keeps what it finished.
3. **Read it against criteria fixed now, before the data.** For each strength, does
   every cue stay at or below 15% active KCs during the cue, with last-second recovery
   at or below 2 × baseline + 50 (V2, V4)? Do cues that responded keep responding (V1),
   rather than everything going silent? Treat containment as robust only if it holds
   at two or more adjacent strengths across all 8 cues, not at one value. Check the
   `all_per_100ms` trace too: KCs can be clamped while the network-wide runaway outside
   them goes on.
4. **If containment is robust, build the graded APL in doomfly.** Branch off `main`
   (`main` is the default branch there) and add a new model version, leaving v6
   untouched (doomfly's AGENTS.md: keep failed models, keep every edge, document chosen
   dynamics separately). Replace APL's spiking output onto KCs with a graded
   inhibitory current. Drive it from the real KC→APL input, and deliver it through
   the real APL→KC edges, inside the 0.1 ms kernel loop (`kernel.cpp`). Doing it per
   10 ms Python bin would add feedback delay. Fix its gain and time constant from
   published physiology (APL graded responses and KC sparseness under APL block),
   not from gate cues. Write the values down before any gate run.
5. **If containment isn't robust** (a knife-edge, or every cue goes silent), record it
   here as a failure. Look next at what drives the network-wide runaway outside the
   KCs: the antennal-lobe local neurons on top in pattern C.
6. **Separately, LOW (left_blue) needs more visual drive into the calyx.** Inhibition
   can't fix V1. That's its own model question (visual projection neurons into KCγ-d).
7. **Before any result counts**, rerun the flyjack vision gate on the new model. Show
   it holds across platforms (the macOS/Linux divergence above) and under small
   perturbations.

## 2026-12-12 — Alternative cues under the gate protocol (diagnostic only, not a gate result)

Question: does any non-task cue land in the vision gate's 0.5–15% KC band under the
gate's own protocol (2 s dark lead-in, 1 s cue, 3 s dark recovery; weights frozen,
learning off)? The 12-08 cue sweep, the only earlier evidence, ran from reset with no
lead-in. Same host, graph and model as 12-08. Two runs, because a gate run takes
three cues:
`outputs/gates/2026-12-12-diagnostic-alt-cues-a.json` (blue, green, vertical; job
`gates-20261212-201205-331c`) and `outputs/gates/2026-12-12-diagnostic-alt-cues-b.json`
(horizontal; job `gates-20261212-203122-b07a`). The pass/fail fields in these files
apply to cues that aren't the task cues and mean nothing. Cue images are fixed in
`docs/PROTOCOL.md`, so this doesn't propose a swap.

### Verdict

**No cue lands in the band.** Under the gate protocol, all 7 cues are either silent
(0–4 KCs, ≤0.1%) or run away (36% during the cue, or about 9,000 KC spikes per second
after it). Choosing different cues can't pass the vision gate on this model.

| Cue | Active KCs during cue | KC spikes in cue | KC spikes, last recovery second | Outcome | Source |
|---|---|---|---|---|---|
| black | 0 | 0 | 0 | silent | both runs |
| green | 0 | 0 | 0 | silent | run a |
| vertical | 0 | 0 | 0 | silent | run a |
| left_blue (LOW) | 1 (0.02%) | 4 | 0 | silent | 12-08 gate |
| white (MID) | 4 (0.1%) | 28 | 0 | silent | 12-08 gate |
| horizontal | 2 (0.05%) | 2 | 8,902 | **late runaway** | run b |
| blue | 4 (0.1%) | 26 | 9,108 | **late runaway** | run a |
| right_blue (HIGH) | 1,464 (36%) | 4,829 | 9,287 | runaway during cue | 12-08 gate |

### Interpretation

- **A new failure mode: late runaway.** For blue and horizontal, almost no KCs fire
  during the cue, but the network is in runaway by the end of recovery (~9,000 KC
  spikes per second, about the level of right_blue). Something the cue sets off keeps
  building after the cue ends. The gate counts active KCs only during the cue, so how
  many KCs take part in the late runaway isn't recorded.
- **Still all-or-nothing.** The cue-window KC fraction is either ≤0.1% or 36%,
  never in between. This rules out choosing new cues as a fix for the vision gate.
- **The lead-in changes the pattern again.** From reset with no lead-in (12-08 sweep),
  blue, vertical and horizontal all gave pattern B (central complex, DNg33, 0–4 KCs, no
  runaway). With the dark lead-in, vertical stays silent but blue and horizontal run away
  late. This is more evidence that the runaway threshold is sensitive to state.
- This points back to the model: graded APL feedback inhibition (to stop the runaway
  during and after the cue) and more visual drive into the calyx (for the silent
  cues). See "What would unblock the experiment" under 2026-12-07.

## 2026-12-08 — Gate rerun with dark lead-in (`outputs/gates/2026-12-08-v6-dark-leadin.json`)

Same host, graph and model as 2026-12-07; the standard gate protocol (2 s dark lead-in,
1 s cue, 3 s dark recovery; weights frozen, learning off). Job
`gates-20261208-221604-4047`, 7.5 min wall time.

### Verdict

**Identical to 2026-12-07.** All gates still fail. With wall time and the new operant
field set aside, every check, KC count, spike count and the Jaccard value match
yesterday's file exactly.

| Cue (class) | Active KCs 12-07 / 12-08 | KC spikes in cue | KC spikes, last recovery second | Wall time 12-07 / 12-08 |
|---|---|---|---|---|
| black | 0 / 0 | 0 / 0 | 0 / 0 | 131 s / 51 s |
| left_blue (LOW) | 1 / 1 (0.02%) | 4 / 4 | 0 / 0 | 76 s / 65 s |
| white (MID) | 4 / 4 (0.1%) | 28 / 28 | 0 / 0 | 119 s / 100 s |
| right_blue (HIGH) | 1,464 / 1,464 (36%) | 4,829 / 4,829 | 9,287 / 9,287 | 225 s / 182 s |

| Gate | 12-07 | 12-08 |
|---|---|---|
| Vision | fail (V1 LOW, V2 HIGH, V4 HIGH) | fail (same checks) |
| V3 LOW/HIGH Jaccard | 0.0 | 0.0 |
| Conditioning | fail (doomfly physiology-v5) | fail (same source) |
| Operant | not recorded | fail (now written to the gate file: cue-only eligibility, one punishment-only compartment; see gate 4 below) |

### Interpretation

- The dark-lead-in protocol is deterministic on this host: same right_blue runaway,
  same near-silent white and left_blue, down to the spike.
- This confirms the protocol dependence noted in the decoder check below. From reset
  with no lead-in, white runs away and right_blue stays sparse. With a 2 s dark lead-in,
  it is the reverse, and that holds across reruns. The state-sensitivity concern is
  about protocol and platform, not run-to-run noise on one host.
- Being reproducible doesn't make it a pass: LOW still recruits ~0 KCs, and HIGH still
  runs away and fails to recover.

## 2026-12-08 — Decoder response check (interactive, diagnostic only)

Same host and graph as 2026-12-07. Doomfly commit bc0084f, engine commit 3f5f600.
Interactive MCP session `outputs/mcp-sessions/20261208-212117-07f7/` (doomfly v6
calibrated brain, decoder HIT = DNp52 L 11121, STAND = DNp52 R 15833, weights frozen,
memory equal to initial throughout). Diagnostic: nothing here is evidence about learning.
Neuron names and groups follow `flyjack/naming.py` (MaleCNS superclass mapped to the
groups of Hoeller et al. 2026).

### Verdict

**DNp52 never fires.** 0 spikes on both sides in one played hand and in 16 cue
presentations (8 cues, with and without a reset before each). The decoder can only tie,
which is played as STAND, so the current setup cannot make a choice.

### One hand (seed 1)

9♠ 10♠ (hard 19, HIGH cue right_blue) vs A♠; decoder 0 vs 0, tie, played as STAND;
dealer busted (A♠ 4♠ 8♦ 10♥), +1. 10,263 of 166,700 neurons active in the 500 ms
decision window, almost all visual input (R8p) and VINs (Dm19); 11 VPNs, 1 of 4,064 KCs.

### Cue sweep from rest (`reset_brain(keep_memory=true)` before each 1 s cue)

| Cue (task class) | DNp52 L / R | Active neurons | KCs active | DAN spikes | Pattern | Most active |
|---|---|---|---|---|---|---|
| black | 0 / 0 | 8,655 | 0 | 41 | A | Dm19 (VIN) |
| left_blue (LOW) | 0 / 0 | 10,181 | 1 | 49 | A | R8p (visual input) |
| green | 0 / 0 | 10,265 | 0 | 41 | A | R8y (visual input) |
| right_blue (HIGH) | 0 / 0 | 16,181 | 1 | 51 | B | ExR6 (CX), DNg33 L/R ~180, GLNO |
| blue | 0 / 0 | 16,266 | 4 | 51 | B | ExR6, DNg33 ~187, GLNO |
| vertical | 0 / 0 | 15,640 | 0 | 58 | B | ExR6, DNg33 ~182, GLNO |
| horizontal | 0 / 0 | 14,964 | 2 | 85 | B | DNg33 ~183, AN27X013, ExR6 |
| white (MID) | 0 / 0 | 24,496 | 1,528 (38%) | 190 | C | antennal-lobe LNs (lLN2T_a, lLN1_bc, v2LN30) ~240 |

A: activity stays in the optic lobe. B: reaches the central complex (ExR6, GLNO) and
drives the descending pair DNg33 symmetrically (L ≈ R). C: network-wide runaway with
olfactory local neurons and 38% of KCs active.

Presented back to back without reset, all 8 cues gave pattern C (22–24k active neurons,
~37% KCs, the same antennal-lobe LNs on top, black included): once the runaway starts
it persists and the cues no longer produce distinct responses.

### MBON11 → DNp52 / DNg33 (`outputs/wiring/2026-12-08-mbon11-to-descending.json`)

Rerun of step 2 with DNp52 and DNg33 added to the report; other values match 2026-12-07.

| Cell | Cumulative influence (4 steps) | Rank of 1,314 DNs |
|---|---|---|
| DNp52 L (11121) | −4.6e-3 (direct target) | 1 |
| DNp52 R (15833) | +3.0e-5 | 110 |
| DNg33 L (13317) | −2.2e-5 | 147 |
| DNg33 R (13442) | −3.3e-5 | 103 |

### Interpretation

- The only DN pair MBON11 plasticity can plausibly reach (DNp52) is silent, and the only
  DN pair the cues drive (DNg33) responds bilaterally and gets ~140× less MBON11
  influence than DNp52 L. The cue → CX → DNg33 route bypasses the mushroom body, so
  KC→MBON11 learning would have no plausible way to change it.
- MBON11 is GABAergic onto DNp52 L, so depressing it can only disinhibit. With DNp52 L at
  0 spikes and no other drive seen here, there may be nothing to disinhibit (inference,
  not tested).
- In patterns A and B, 0–4 KCs fire, so there is no cue-specific KC code for memory to form on.
- **Which cue runs away depends on the protocol.** The 2026-12-07 gate (2 s dark before
  each cue) had right_blue running away (36% KCs) and white nearly silent (4 KCs). Here,
  from reset with no dark lead-in, white ran away and right_blue stayed sparse (1 KC).
  Same host, graph and model. Together with the cross-platform divergence below, the
  runaway threshold is too sensitive to state for any single cue result to count.
- Do not swap the decoder to DNg33 from this: the protocol fixes the decoder before
  training, DNg33 L/R gives no left/right contrast, and it is not downstream of the plastic site.

### Software changes this day

Hand events now record the fly's and dealer's cards. With `play_hand(top_neurons=N)`,
each decision records the decoder cells and the N most active neurons (body ID, name,
type, class, paper group, MaleCNS superclass, spikes) and saves the full spike vector to
`neurons/*.npy`. This is off by default in experiment runs, and it is read only after the
decoder has decided.

## 2026-12-07 — Realistic path, steps 1–4, first pass

Host: Linux x86-64, 1 CPU, 3.9 GB RAM, no swap. Doomfly commit bc0084f.
Blackjack engine commit 3f5f600 (no uncommitted engine changes).
MaleCNS v1.0 downloaded and checked against doomfly's source lock; the prepared
`graph.npz` is byte-identical to doomfly's recorded graph
(sha256 346b8af8…c344b): 166,700 neurons, 25,582,938 edges, 124,177,617 contacts.

### Verdict

**No training run was started, and none should be with the current model.** Three of
the four pre-training gates fail. The fourth (decoder path) gives a candidate only.

| Gate | Result | Evidence |
|---|---|---|
| 1 Vision (task cues) | **Fail** | LOW cue silent (1 KC); HIGH cue recruits 36% of KCs and runs away after the cue |
| 2 Conditioning | **Fail** | doomfly v5 `development_gate: false` (not rerun) |
| 3 Decoder path | Candidate | Current doomfly decoder gets no MBON11 influence; DNp52 L/R is the only strong asymmetric pair |
| 4 Operant capacity | **Fail** | Cue-only plasticity with one punishment-only site cannot learn class-specific actions |

### Step 2 — MBON11 → descending neurons (`outputs/wiring/mbon11-to-descending.json`)

Signed, input-normalised propagation over 4 steps from both MBON11 cells (GABAergic,
all outgoing weights negative in the model).

- All 1,314 descending neurons are reached; median |influence| 1.2e-6, 99th
  percentile 2.8e-4, maximum 4.6e-3.
- **Current doomfly decoder cells sit at background:** DNp20 R 2.1e-6 (rank 548),
  DNp20 L 4.9e-7 (836), DNpe017 R 1.3e-6 (648), DNpe017 L 1.9e-7 (1,033).
  KC→MBON11 plasticity therefore has no plausible route to the existing controls.
- **Direct MBON11 targets among descending neurons:** DNp52 L (body 11121), −4.4e-3
  in one step, rank 1; DNp62 R (10504), rank 2.
- **Strongest left/right asymmetry:** DNp52, L −4.6e-3 vs R (15833) +3.0e-5.
  DNp52 L vs DNp52 R is the only defensible HIT/STAND readout pair. Its behavioural
  function is not established here.

This is a static anatomical index (Hoeller et al. 2026 style, with signs added).
Hoeller et al. report that signs did not systematically improve their predictions;
the pair must still be shown to respond in the spiking model.

### Gate 4 — operant capacity (`scripts/valence_check.py`)

The v6 rule's eligibility is presynaptic KC activity only; dopamine from one
punishment-only compartment (PPL101) depresses KC→MBON11 for whichever cue was
active. With DNp52 L disinhibited by depression and a fixed readout, punishment
can only push the punished cue toward one action. Abstract simulation, 200,000 hands:

| Punished cue pushed toward | P(HIT) LOW / MID / HIGH | D | Return per hand |
|---|---|---|---|
| HIT | 0.99 / 1.00 / 1.00 | −0.01 | −64.2% |
| STAND | 0.00 / 0.00 / 0.00 | 0.00 | −15.2% |
| No learning | 0.50 / 0.50 / 0.50 | 0.00 | −30.2% |

Every cue converges to the same action. The STAND mapping raises return without
any discrimination, which is why D, not return, is the primary measure.

### Step 1 — vision gate on the task cues (`outputs/gates/2026-12-07-v6-default-cues.json`)

Doomfly v6 calibrated brain; 2 s dark, 1 s cue, 3 s dark; weights frozen.

| Cue (class) | Active KCs | KC spikes in cue | KC spikes, last recovery second | Wall time |
|---|---|---|---|---|
| black | 0 | 0 | 0 | 131 s |
| left_blue (LOW) | 1 (0.02%) | 4 | 0 | 76 s |
| white (MID) | 4 (0.1%) | 28 | 0 | 119 s |
| right_blue (HIGH) | 1,464 (36%) | 4,829 | 9,287 | 225 s |

Fails V1 (LOW silent), V2 and V4 (HIGH not sparse, persistent runaway).
V3 (distinct codes) passes only because LOW recruits almost nothing.

**Cross-platform divergence.** Doomfly's recorded v6 run (macOS arm64, same graph
bytes, same protocol) gave different KC outcomes: left_blue recovery 8,950 Hz
(here 0), white during-cue 7,005 Hz (here 28 spikes in 1 s). Right_blue agreed
roughly (4,343 vs 4,829 during; 8,935 vs 9,287 recovery). The same model on two
platforms lands on opposite sides of a runaway threshold. Any future gate result
must be shown to hold across platforms and small perturbations before it counts.

### Speed on this host

0.03–0.08× real time for the full graph (6 neural seconds in 76–225 s wall, slower
when KCs run away). At about 2.2 neural seconds per hand, a 1,000-hand training arm
would take roughly 8–20 hours here, and the five-arm v0 protocol several days.

### Software checks

`tests/`: bridge determinism and HIT/STAND-only restriction, hand classes, cue
images identical to doomfly's, decoder rule, gate refusal (including the operant
gate), gate logic on synthetic data, and a full five-arm mock pipeline (labelled
non-interpretable). These test software only, not biology.

### What would unblock the experiment

1. A model version whose KC responses to the task cues are sparse, distinct and
   recover, robustly across platforms and perturbations (doomfly's open problem;
   graded APL feedback inhibition is the obvious missing mechanism to evaluate).
2. A rerun of conditioning that passes doomfly's development gate.
3. An operant-capable plasticity model, validated separately (protocol gate 4).
4. Then a spiking-model check that DNp52 L/R respond to MBON11 changes, before
   fixing the decoder and running the v0 pilot.
