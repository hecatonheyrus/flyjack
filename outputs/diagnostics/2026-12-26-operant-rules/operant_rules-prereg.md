# Preregistration: can an action-dependent plastic rule pass gate 4?

Written 2026-12-26 before any run. Abstract simulation only (no brain model), extending `scripts/valence_check.py`:
same hand generator, same seeds, same credit assignment (only the LAST decision of a lost hand is credited),
same 200,000 training hands, same measure D = P(HIT|LOW) - P(HIGH|HIGH->HIT) = p[LOW] - p[HIGH].

## Rules compared

| Mode | Plastic site | Reinforcement | Action term |
|---|---|---|---|
| `none` | none | none | - |
| `valence` | one cue weight (doomfly v6 rule) | punishment only | none |
| `conjunctive` | one weight per (cue, action) | punishment only | eligibility tagged by the action taken |
| `twocomp` | two compartments per cue, driving opposite actions | punishment only, action-contingent | depression applied to the taken action's compartment |
| `twocomp_noaction` | as `twocomp` | punishment only, NOT action-contingent | both compartments depressed equally |

`twocomp` depresses multiplicatively (w *= 1-lr), as KC->MBON plasticity does; the choice compares the two
compartment outputs. `twocomp_noaction` is the control that isolates action-contingency.

## Predictions (fixed before running)

1. `conjunctive` reaches D >= +0.30, averaged over 5 seeds.
2. `twocomp` reaches D >= +0.30, averaged over 5 seeds.
3. `twocomp_noaction` stays at |D| <= 0.10, like `valence`.
4. `valence` reproduces |D| <= 0.10 (replication of the 2026-12-07 result at new seeds).
5. Every rule with |D| <= 0.10 still beats the `none` return, confirming that return alone is not evidence.

## What a pass would and would not mean

A pass shows only that the rule FORM is capable of the task in an abstract simulation with stochastic choice.
It is not a gate pass: it does not show the fly has such a rule, that it can be built in the doomfly engine, or
that it works with a deterministic spike decoder. Gate 4 still needs a separately validated model version.
