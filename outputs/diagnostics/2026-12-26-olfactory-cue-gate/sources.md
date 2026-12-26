# ORN physiology: sources for the cue drive

**Arrived after the gate runs were launched** (the preregistration, hashed at launch, recorded the drive choice as resting on
review-level search summaries and said that primary numbers could not change it, because no achievable ORN rate other than 44 Hz
falls below 50 Hz). These numbers confirm that choice and sharpen two limits. **Depth of check: collected by a delegated fetch
agent, not read in full by hand.** Quotes are as that agent reported them; the papers marked "full text" were retrieved by it.

| Quantity | Value | Source and depth |
|---|---|---|
| Spontaneous rate | **8 spikes/s mean**, ~1-30 across types | Wilson 2013, *Annu Rev Neurosci* 36:217-241 ([PMC3933953](https://pmc.ncbi.nlm.nih.gov/articles/PMC3933953/)), full text: "On average, a Drosophila ORN fires 8 spikes/s in the absence of an odor (de Bruyne et al. 1999, 2001)." One directly measured type: 12.8 ± 2.6 spikes/s (Nagel & Wilson 2011, [PMC3030680](https://pmc.ncbi.nlm.nih.gov/articles/PMC3030680/), full text). Ultimate primary source (de Bruyne et al. 1999, 2001) **not retrieved**. |
| Typical evoked, sustained | **< 50 spikes/s** | Wilson 2013, full text: "most odor-evoked ORN firing rates are low (<50 spikes/s) compared with the maximum ORN firing rate (~300 spikes/s)". Corroborated: Seki et al. 2017 ([PMC5493115](https://pmc.ncbi.nlm.nih.gov/articles/PMC5493115/), full text) found only 13.8% of 493 odour-OSN pairs reached >= 50 spikes in a 1 s pulse at 10^-3; Gorur-Shandilya et al. 2017, *eLife* 27670, full text: "ORNs maintained firing rates between 0-50 Hz to fluctuating odor stimuli". |
| "Strong" evoked | > 100 spikes/s | Hallem, Ho & Carlson 2004, *Cell* 117:965-979, full text (their own threshold). |
| Maximum | ~300 spikes/s (290 observed) | Wilson 2013 and Gorur-Shandilya et al. 2017, both citing Hallem & Carlson 2006; 290 Hz directly in Olsen et al. 2010 ([PMC2866644](https://pmc.ncbi.nlm.nih.gov/articles/PMC2866644/), full text). Hallem & Carlson 2006 itself: **abstract only**, Elsevier blocked. |
| Peak latency | **100-300 ms** after odour onset | Bhandawat et al. 2007, *Nat Neurosci* 10:1474-1482, full text: "ORN responses typically do not peak until 100-300 ms after odor onset". It is the PNs that peak faster. |
| Channels per odour | **~4-8 of ~50**, strongly concentration-dependent | Hallem, Ho & Carlson 2004, full text: ethyl butyrate strongly activated 9 of 24 functional receptors, pentyl acetate 8, while geranyl acetate and methyl salicylate activated 1. Derived from Seki et al. 2017: ~4 classes per odour above 50 spikes/s, ~5.4 above 30. **No source states "N of 54 glomeruli".** |
| Adaptation in a 1 s pulse | Present; peak-to-steady ratio **< 1.7**, exact value not published in text | Wilson 2013, full text: "ORN responses peak rapidly, then decay". Nagel & Wilson 2011 give the measurement convention and a mutant ratio of 1.7-2.3, stating knockdown *increases* it, so wild type is below 1.7; the control value appears only in their Fig. 5d. |

## What this changes

- **The cue rate stands.** 44.2 Hz is inside the "typical evoked, below 50 spikes/s" range, and is the only achievable rate there.
- **The missing spontaneous rate is now a quantified gap, not a vague one.** Real ORNs fire at about 8 Hz with no odour; this model
  offers 0 or 44 Hz, so the lead-in is 8 Hz too quiet and nothing can be done about it without an engine change. Wilson 2013 notes
  the consequence: "the brain is continuously barraged by ~20,000 ORN spikes/s, even when no odor is present". The model's
  antennal lobe starts from silence instead.
- **Six glomeruli per cue is now supported rather than arbitrary**, landing inside the measured 4-8 channels per odour.
- **Two mechanisms the model lacks are now named with sources:** ORN adaptation within the pulse, and the 100-300 ms rise to peak.
  The model's drive is a step with neither.
- **Glomerulus count:** sources say ~50-52; the retained graph has 54 ORN types. Not reconciled.

## Access note

`pmc.ncbi.nlm.nih.gov`, `europepmc.org`, the EBI REST `fullTextXML` endpoint, cell.com and jneurosci.org all refuse automated
fetches. **NCBI E-utilities works** and is how these full texts were obtained:
`https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=<numeric PMCID>&retmode=xml`.
Also `https://cdn.elifesciences.org/articles/<id>/elife-<id>-v2.pdf`. Worth reusing: several earlier entries in RESULTS.md record
papers abandoned as unreachable.

## Citation correction for docs/PHYSIOLOGY.md

Hallem & Carlson 2006, *Cell* 125:143-160 is **"Coding of odors by a receptor repertoire"**. "The molecular basis of odor coding
in the Drosophila antenna" is the 2004 paper, Hallem, Ho & Carlson, *Cell* 117:965-979.
