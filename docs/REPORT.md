# Flyjack: why the learning experiment was not run

Status: **draft, updated 2026-12-26** (odour-cue run included). Dates in brackets refer to entries in [RESULTS.md](RESULTS.md), which holds the full record, including
failed and stopped runs. The planned experiment is in [PROTOCOL.md](PROTOCOL.md).

## Summary

Flyjack asked whether the doomfly full-connectome fly brain model could learn, through its dopamine-gated KC → MBON11 plasticity, to choose
HIT or STAND differently for two blackjack hand classes. **The experiment was not run, because the model did not pass the tests set
beforehand for it to mean anything.** This is a result about the model as built, not about flies, and not a measurement of learning.

Three problems each block it:

1. **No usable cue code, in either sense.** The visual task cues activate almost no Kenyon cells (KCs), or about a third of them in
   a runaway. Odour cues, tried afterwards, activate 40% of KCs and **the same ones for both cues**.
2. **No resting state it reliably returns to.** Several recurrent circuits switch on and stay on after the input ends. The network
   is silent without an added current, but that current is what makes it see at all.
3. **No way to learn an action.** The plasticity rule sees the cue but not the action, so it can't learn a different choice for each cue.

Problems 1 and 2 turned out not to be independent: see "Why the cue cannot be fixed on its own" below.

## What was tested

The model has 166,700 spiking neurons and 25,582,938 edges from MaleCNS v1.0, with signs from predicted transmitters. Version v6 is
the baseline. v7 is a candidate that adds a constant current to four medulla cell types; it was never adopted.

The protocol required these gates before any training:

| Gate | Requirement | Result |
|---|---|---|
| Vision | each task cue activates 0.5–15% of KCs, the two codes differ, and activity recovers | **Fail** (v6; also fails with odour cues) |
| Conditioning | doomfly's own development gate | **Fail** (recorded for v5; not rerun here) |
| Decoder | a path from MBON11 to the readout cells | Path exists on paper only: the chosen pair, DNp52, never fired in 16 cue presentations |
| Operant | plasticity can depend on the action taken | **Fail** (by design of the rule) |

## Finding 1: no usable cue code

- **The LOW cue activates 1 of 4,064 KCs. The HIGH cue activates 1,464 (36%)** and the network runs away [2026-12-07, repeated exactly
  2026-12-08].
- **Other cues don't help.** None of the 7 cues tested lands in the required band [2026-12-12].
- **The large HIGH response wasn't vision.** With the antennal-lobe loop cut, HIGH drives 6 KC spikes, not 4,829 [2026-12-14].
- **Where the signal stops:** in v6, the medulla cells that carry the ON and OFF pathways stay silent for every cue. Light reaches the
  lamina, but nearly all the visual cells that feed the KCs stay silent [2026-12-14, 2026-12-15].
- **Attempts to repair the early visual path gave no adopted fix.** The medulla current, lamina adaptation, synaptic depression and
  photoreceptor antagonism were tried. The best point failed its preregistered confirmation, 4 of 5 seeds where 5 were needed
  [2026-12-15 to 2026-12-19]. Those light-step runs also need repeating, because some were made on a network already in runaway.

### Why the cue cannot be fixed on its own

Odour cues were tried as a way round the visual path, since the mushroom body is built for them: the median olfactory KC needs its
projection neurons at about 38 Hz, against about 150 Hz for the median visual KC, and the wiring puts the KC overlap between two
odours at 0.008 [2026-12-26]. Two cues of six glomeruli each, a size inside the measured 4–8 channels per odour, were run through
the same gate [2026-12-26].

- **All four criteria failed, in 3 of 3 seeds.** Each cue activated about 40% of KCs, against the 0.5–15% band.
- **The two cues activated almost the same KCs: Jaccard 0.89–0.90, where the wiring predicted 0.008.** The code the connectome
  offers is not what the network expresses.
- **The end state matches the visual runaway.** About 1,650 KCs (40%) and about 9,000 KC spikes in the last recovery second, against
  1,464 KCs (36%) and about 9,287 for the right_blue cue [2026-12-08]. The same state is reached from a different sense.

So the two cue failures are the same failure seen from opposite sides: too little reaches the KCs through the eye, too much through
the antenna, and none of it is cue-specific once the network latches. **Finding 2 is the blocking problem**, and findings 1 and 2 are
not two of three independent reasons, as this report said before 2026-12-26.

A further caveat follows from the same run: **static wiring was a poor predictor of the active code**, by two orders of magnitude.
Wiring-only results in this report and in RESULTS.md say which cells could be addressed, not which fire.

## Finding 2: activity that switches on and stays on

**What the model rests on.** With the lamina bias and the tonic currents switched off, the network is **exactly silent**: 0 spikes
from 0 cells in 3 of 3 seeds [2026-12-26]. The connectome and the published parameters do not ignite by themselves. doomfly uses the
Shiu et al. 2024 parameterisation exactly, down to their one free parameter (W_syn = 0.275 mV), and that model states "The baseline
firing of each neuron in our model is 0 Hz".

All of doomfly's dark activity, about 267,000 spikes/s, comes from one addition: the lamina bias of 12. Removing the tonic MBON and
DAN currents instead changes it by 0.04%. 99.8% of that activity is in optic-lobe intrinsic cells.

**Why the bias is there, and why removing it is not a fix.** Photoreceptors are histaminergic, so every photoreceptor output edge is
inhibitory and light can only *reduce* activity [2026-12-15]. The lamina needs a standing baseline for light to have something to
reduce. Switch it off and the model is silent, and also blind. The compensation that makes vision possible is what floods the optic
lobe. This is the shape of the problem, not a bug with a known fix.

Two things follow. The earlier loop results below were measured on a network already carrying that standing activity, not on a quiet
one. And it is still **untested** whether a model that encodes light some other way latches at all: this run shows what the dark
activity is, not that the latching is caused by it.

**The runaway.** After some cues, the v6 network jumps to about 2.9 times its dark activity and stays there. Which cue does it depends on the
protocol, and a run on another platform gave different outcomes [2026-12-07, 2026-12-08].

- It needs the 16,465 excitatory connections among cholinergic antennal-lobe local neurons, 0.06% of the graph. With them cut, no cue
  causes it (0 of 3) [2026-12-14].
- Stronger APL inhibition reduces KC firing but doesn't stop the rest of the network from running away [2026-12-13].
- With the v7 current, it starts in the dark with no cue: 10 of 10 runs with the current, 0 of 10 without [2026-12-19]. Cutting the same
  connections prevents it: 0 of 10.

**The precursor.** Below the runaway is a second state, at about 1.3 times dark activity, with the central complex, the ventral nerve cord (VNC)
and the descending pair DNg33 active. Cutting the antennal-lobe connections doesn't remove it.

- **It outlasts its trigger.** It was still on in 8 of 8 runs 2 s after the medulla current was switched off [2026-12-21].
- **It is several loops.** DNg33 (two cells that excite each other) and the central complex each hold themselves in 3 of 3 seeds. The VNC
  is unclear [2026-12-21].
- **No combination of cuts met the preregistered rule for a quiet network.** The closest, all three loops cut, missed the 5% limit in one of
  three seeds (5.1%).

## Why every repair failed: a chain of compensations

The three findings above were collected separately, over three weeks. Read together with the 2026-12-26 runs, they describe one
mechanism rather than three accidents.

**The root is a sign.** Photoreceptors are histaminergic, so the transmitter rule makes every photoreceptor output edge inhibitory
[2026-12-15]. Light therefore cannot excite anything in this model. It can only *reduce* activity, and only where there is activity
to reduce. That is a property of the connectome plus one uniform sign rule, not a bug in any particular circuit.

**So each layer needs a standing baseline, and each one costs more than the last.**

| Layer | Compensation added | What it bought | What it cost |
|---|---|---|---|
| Lamina | bias 12 on L1–L3 | L1–L3 fire 24–53 Hz in the dark, so light can lower them | 267,000 spikes/s with no input, 99.8% of it optic-lobe intrinsic [2026-12-26] |
| Medulla | v7 current 12 on Mi1, Tm3, Tm1, Tm2 | the first light response past the lamina, in the right sign [2026-12-15] | the dark network ignites: 10 of 10 runs with the current, 0 of 10 without [2026-12-19] |
| Next layer | never attempted | — | T4, T5, Mi4, Mi9 and Tm9 remained silent at every current tried [2026-12-15] |

The lamina bias alone leaves Mi1, Tm3, Mi4, Mi9, Tm9, T4 and T5 at exactly zero spikes, in the dark and for every cue
[2026-12-15]. So the first compensation does not propagate; it only moves the problem one layer deeper, where the same sign
inversion demands the same fix again. The second compensation ignites the network. There is no reason to expect the third to behave
better, and it was never reached.

**This explains the shape of every failure in this report.** The visual cues failed because the signal stops where the standing
baseline stops. The odour cues failed in the opposite direction, because the antennal lobe needs no such compensation and so gets
too much, with the runaway overwriting the cue code [2026-12-26]. The loop hunt found several circuits latching because it was
conducted on a network already carrying 133,000 spikes per half-second of standing optic-lobe activity — the cuts were applied to
the symptom. And switching the compensations off restores the published model's 0 Hz rest exactly [2026-12-26], which shows the
instability was never in the connectome or the parameters.

**What this does and does not establish.** It is an account that fits every result here, assembled from them after the fact, not a
prediction tested in advance. It does not show that a model encoding light differently would be stable; that is untested. It says
only where the next attempt should start: not with per-loop fixes, not with a different parameterisation, and not with a different
cue, but with how a sign-inverting sensory pathway is represented at all. Graded, non-spiking units — which is what these cells
are in the fly [2026-12-15] — would remove the need for a standing baseline at every layer, because a graded cell can signal both
directions around a resting potential without firing. That is an engine change, and it is the one change this report can point to
with evidence behind it.

## Finding 3: the learning rule can't solve the task

- The rule weakens KC → MBON11 connections for whichever cue was active when punishment came. It has no term for the action, and only one
  compartment, which responds to punishment only.
- In an abstract simulation of 200,000 hands, every cue ended up with the same action. The learning measure D, the difference in HIT
  probability between the two cues, was −0.01 or 0.00 [2026-12-07].
- One fixed mapping still lost less money (−15.2% per hand against −30.2% without learning), with no discrimination between cues at all.
  **Better returns alone would not have shown learning.** The other mapping of the same rule loses −64.3%, twice as much as not learning
  at all [2026-12-26]. Return misleads in both directions.

This would block the experiment even if findings 1 and 2 were solved.

**What the rule would need.** Two rule forms were tested in the same abstract simulation, with the action term added and nothing else
changed [2026-12-26]: eligibility tagged by the action taken (D = +0.61) and two compartments driving opposite actions, with punishment
applied to the one for the action taken (D = +0.48), against D ≈ 0 for the v6 rule and +1.00 for perfect play. Neither needs reward;
punishment is enough, provided it knows which action was taken. Removing only the action term from the second rule collapses it to
D = 0.00, exactly matching no learning, so **action-contingency, not the number of compartments, is what the v6 rule lacks.**

These are results about rule forms in an abstract simulation, not about the fly and not a gate pass. Whether either exists at
KC → MBON synapses was not checked against any source. Two further limits showed up:

- **Most of the learning is on one cue.** The two-compartment rule never moves HIGH off chance. Hitting at LOW turns the hand into MID,
  so HIGH is the credited cue only when the player stands there. A rule form can pass this check and still learn half the task.
- **A deterministic decoder can't explore.** The simulation chooses stochastically. The protocol's decoder compares spike counts, so for
  a given cue the action never varies, and no action-dependent rule can sample the alternative. This is a second requirement, separate
  from the plasticity rule, and it is not in the protocol.

## Interpretation

**Supported by the tests**

- This model can't support the planned experiment. Three gates fail: the cue code, the resting state and the learning rule.
- **The cue failure is downstream of the resting-state failure**, shown by the odour runs [2026-12-26]. They are not independent.
  The learning rule is independent of both.
- The runaway and the precursor are separate problems. The first needs the antennal-lobe connections; the second doesn't.

**Inference, not tested**

- At least three circuits (antennal lobe, DNg33, central complex) hold themselves on or are needed for a state that does. That points
  to a general cause, such as recurrent excitation that is too strong, or missing mechanisms that end activity. In v6 only KCs have
  spike-triggered adaptation.
- Wiring and transmitter signs alone, with one general rule for synapse strength, may not be enough to give a stable resting state.

**Not claimed**

- That a fly can't learn this kind of task, or that the connectome is wrong.
- That every self-sustaining loop is an error. The compass circuit in the central complex is expected to hold activity in the fly.
- That the connections cut here should be removed. Cuts were probes; no physiological evidence was found for changing those connections.

## Limits

- One simulation host. Known differences between platforms were not resolved.
- Few repeats: usually 3–10 seeds, and one run per cue in the v6 tests. 0 of 10 only bounds a probability below 26% (one-sided 95%).
- Short runs, at most 6 s of simulated time.
- The precursor tests used the v7 current as the trigger, with the antennal-lobe connections cut.
- Some findings came from looking at data after the fact. RESULTS.md marks these as exploratory.
- Two key papers on antennal-lobe local neurons (Yaksi & Wilson 2010; Huang et al. 2010) were not read in full.

## Why we stopped

Before the last test, the stopping rule was: if the loop cuts don't lead to a fix supported by physiology, stop and write up the negative
result. They showed several loops and no such fix.

## What would reopen the project

1. A way to encode light without a standing current that floods the optic lobe — graded units, sign-inverting input, or a small
   enough baseline — and then a stable resting state under input. The parameters are already those of a published model that rests
   at 0 Hz, and this graph does rest at 0 Hz without the added current [2026-12-26], so the work is in the encoding, not in
   per-loop fixes or a different parameterisation.
2. KC responses to the two cues that are sparse, distinct and recover, across seeds and platforms. This follows item 1 rather than
   standing beside it, and changing the cue, including to odour, does not substitute for it [2026-12-26].
3. A plasticity model that can depend on the action, validated separately. Two forms are now known to work in an abstract simulation
   [2026-12-26]; what is missing is evidence that either exists in the fly.
4. A source of variation in the action, since a deterministic decoder gives an action-dependent rule nothing to compare against.
5. Readout cells that fire and respond to changes at MBON11.

Each needs its own literature check and preregistration. Only then would the protocol's five-arm experiment be worth running.

## Data and code

- **This repository:** results in `outputs/gates/`, `outputs/wiring/` and `outputs/diagnostics/`. Most later tests include their driver,
  their log, and the rule and hashes written before the runs.
- **doomfly:** v7 work is on branch `v7-medulla-baseline`, up to `a568b66`. Raw spikes are in `outputs/doom-learning/physiology-v7/`, which
  git does not track, so **they exist only on this machine**.
