# Flyjack: why the learning experiment was not run

Status: **draft, 2026-12-21.** Dates in brackets refer to entries in [RESULTS.md](RESULTS.md), which holds the full record, including
failed and stopped runs. The planned experiment is in [PROTOCOL.md](PROTOCOL.md).

## Summary

Flyjack asked whether the doomfly full-connectome fly brain model could learn, through its dopamine-gated KC → MBON11 plasticity, to choose
HIT or STAND differently for two blackjack hand classes. **The experiment was not run, because the model did not pass the tests set
beforehand for it to mean anything.** This is a result about the model as built, not about flies, and not a measurement of learning.

Three problems each block it:

1. **No usable visual code.** The task cues activate almost no Kenyon cells (KCs), or about a third of them in a runaway.
2. **No resting state it reliably returns to.** Several recurrent circuits switch on and stay on after the input ends.
3. **No way to learn an action.** The plasticity rule sees the cue but not the action, so it can't learn a different choice for each cue.

## What was tested

The model has 166,700 spiking neurons and 25,582,938 edges from MaleCNS v1.0, with signs from predicted transmitters. Version v6 is
the baseline. v7 is a candidate that adds a constant current to four medulla cell types; it was never adopted.

The protocol required these gates before any training:

| Gate | Requirement | Result |
|---|---|---|
| Vision | each task cue activates 0.5–15% of KCs, the two codes differ, and activity recovers | **Fail** (v6) |
| Conditioning | doomfly's own development gate | **Fail** (recorded for v5; not rerun here) |
| Decoder | a path from MBON11 to the readout cells | Path exists on paper only: the chosen pair, DNp52, never fired in 16 cue presentations |
| Operant | plasticity can depend on the action taken | **Fail** (by design of the rule) |

## Finding 1: no usable visual code

- **The LOW cue activates 1 of 4,064 KCs. The HIGH cue activates 1,464 (36%)** and the network runs away [2026-12-07, repeated exactly
  2026-12-08].
- **Other cues don't help.** None of the 7 cues tested lands in the required band [2026-12-12].
- **The large HIGH response wasn't vision.** With the antennal-lobe loop cut, HIGH drives 6 KC spikes, not 4,829 [2026-12-14].
- **Where the signal stops:** in v6, the medulla cells that carry the ON and OFF pathways stay silent for every cue. Light reaches the
  lamina, but nearly all the visual cells that feed the KCs stay silent [2026-12-14, 2026-12-15].
- **Attempts to repair the early visual path gave no adopted fix.** The medulla current, lamina adaptation, synaptic depression and
  photoreceptor antagonism were tried. The best point failed its preregistered confirmation, 4 of 5 seeds where 5 were needed
  [2026-12-15 to 2026-12-19]. Those light-step runs also need repeating, because some were made on a network already in runaway.

## Finding 2: activity that switches on and stays on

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

## Finding 3: the learning rule can't solve the task

- The rule weakens KC → MBON11 connections for whichever cue was active when punishment came. It has no term for the action, and only one
  compartment, which responds to punishment only.
- In an abstract simulation of 200,000 hands, every cue ended up with the same action. The learning measure D, the difference in HIT
  probability between the two cues, was −0.01 or 0.00 [2026-12-07].
- One fixed mapping still lost less money (−15.2% per hand against −30.2% without learning), with no discrimination between cues at all.
  **Better returns alone would not have shown learning.**

This would block the experiment even if findings 1 and 2 were solved.

## Interpretation

**Supported by the tests**

- This model can't support the planned experiment, for three separate reasons.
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

1. A stable resting state, from one published mechanism applied uniformly (for example adaptation in all neurons), without a separate fix for each loop.
2. KC responses to the two cues that are sparse, distinct and recover, across seeds and platforms.
3. A plasticity model that can depend on the action, validated separately.
4. Readout cells that fire and respond to changes at MBON11.

Each needs its own literature check and preregistration. Only then would the protocol's five-arm experiment be worth running.

## Data and code

- **This repository:** results in `outputs/gates/`, `outputs/wiring/` and `outputs/diagnostics/`. Most later tests include their driver,
  their log, and the rule and hashes written before the runs.
- **doomfly:** v7 work is on branch `v7-medulla-baseline`, up to `a568b66`. Raw spikes are in `outputs/doom-learning/physiology-v7/`, which
  git does not track, so **they exist only on this machine**.
