# Physiology notes for model questions

Sources checked for specific model questions. Each entry says how much was actually read, because a
model change must rest on what the sources say, not on recollection.

## Excitatory (cholinergic) antennal-lobe local neurons — checked 2026-12-14

Question (RESULTS 2026-12-14): the antennal-lobe runaway needs the 16,465 chemical, fast-excitatory
edges from cholinergic local neurons onto other local neurons. Does the physiology support treating that
output as chemical excitation at the same scale as every other synapse?

**Depth of check:** abstracts and search-result summaries only. Full texts weren't read, so figure-level
details (blockers used, coupling coefficients, connection rates) are unconfirmed.

| Source | What it says (abstract level) |
|---|---|
| Shang, Claridge-Chang, Sjulson, Pypaert & Miesenböck 2007, *Cell* 128:601–612 ([PMC2866183](https://pmc.ncbi.nlm.nih.gov/articles/PMC2866183)) | Describes a population of cholinergic, multiglomerular local neurons that respond broadly to odours and spread excitation laterally to projection neurons, with little glomerular specificity. Proposed acetylcholine release as the mechanism. |
| Yaksi & Wilson 2010, *Neuron* 67:1034–1047 ([PMC2954501](https://pmc.ncbi.nlm.nih.gov/articles/PMC2954501)) | Lateral excitation of projection neurons is carried by **electrical** synapses from excitatory local neurons. eLN → PN connections pass both depolarization and hyperpolarization, aren't reduced by blocking chemical transmission, and are abolished by a gap-junction mutation. Lateral excitation boosts weak stimuli and, for strong stimuli, helps recruit inhibitory gain control. |
| Huang et al. 2010, *Neuron* 67:1021–1033 ([PubMed 20869598](https://pubmed.ncbi.nlm.nih.gov/20869598/)) | Paired recordings: krasavietz eLNs and PNs are reciprocally connected by **both** dendrodendritic cholinergic synapses **and** gap junctions. |
| Chou et al. 2010 (cited by Yaksi & Wilson, not read) | Not all krasavietz eLNs are choline-acetyltransferase positive. |

### What this supports

- **eLN → PN:** the main effect is electrical (Yaksi & Wilson); there's also a cholinergic component
  (Huang et al.). The model has no gap junctions and represents this output as chemical excitation only.
- **eLN → LN, the edge class the runaway needs:** these abstracts don't characterise it. Yaksi & Wilson
  say lateral excitation recruits inhibition for strong stimuli, which implies eLNs excite inhibitory LNs
  in some way, but the abstract doesn't say whether that's chemical or electrical, or how strong it is.
- A gap junction is bidirectional and roughly linear, and it shunts as well as excites. It can't
  sustain a self-exciting pool the way one-way, spike-triggered chemical excitation can. If much of the
  real eLN output is electrical, the model's chemical-only representation would overstate recurrent
  drive. **This is a plausible mechanism, not yet a justified change.** To be decided from the full texts
  of Yaksi & Wilson and Huang et al. (eLN → iLN and eLN → eLN connections, chemical vs electrical, sizes).

### Still to read

1. Yaksi & Wilson 2010 full text: eLN → LN connections and which blocker was used.
2. Huang et al. 2010 full text: eLN → eLN and eLN → iLN pairs, and the chemical vs electrical split.
3. Schlegel, Bates et al. 2021, *eLife* 66018: hemibrain olfactory connectome, antennal-lobe local neuron types
   (cross-check lLN1_bc / lLN2X12 identity with the krasavietz eLNs).
