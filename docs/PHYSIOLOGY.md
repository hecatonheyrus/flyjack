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

## Medulla columnar neurons of the ON and OFF pathways — checked 2026-12-15

Question (RESULTS 2026-12-15): the model's Mi1, Tm3, Mi4, Mi9, Tm2 and Tm9 are silent in the dark and during
every cue. What do the real cells do, and are they graded or spiking?

**Depth of check:** abstracts and search summaries only, as for the antennal lobe.

| Source | What it says (abstract level) |
|---|---|
| Behnia, Clark, Carter, Clandinin & Desplan 2014, *Nature* 512:427–430 ([PMC4243710](https://pmc.ncbi.nlm.nih.gov/articles/PMC4243710/)) | In vivo whole-cell current-clamp recordings. Mi1 and Tm3 respond selectively to brightness **increments** (Mi1 delayed relative to Tm3). Tm1 and Tm2 respond to **decrements** (Tm1 delayed relative to Tm2). Mi1/Tm3 contact T4; Tm1/Tm2 contact T5. |
| Strother et al. 2017, *Neuron* 94:168–182 ([ORDB record](https://ordb.biotech.ttu.edu/ORModelDB/Data/239445)) | T4 is direction selective and its major inputs (Mi1, Tm3, Mi4, Mi9) are not. Mi1/Tm3 excite T4; Mi4 and Mi9 inhibit it (as later summarised by [Gruntman et al., PMC7343402](https://pmc.ncbi.nlm.nih.gov/articles/PMC7343402)). |
| Molina-Obando et al. 2019, *eLife* 49373 ([PMC6845231](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6845231/)) | ON selectivity is multisynaptic: L1 calcium signals are of the opposite sign to those of its main targets Mi1 and Tm3. Glutamatergic (and GABAergic) inhibition is involved. |

### What this supports

- **A functional benchmark the model fails, whatever the mechanism:** light increments must drive Mi1 and Tm3,
  and decrements must drive Tm1 and Tm2. In the model, Mi1 and Tm3 never fire and Tm1 barely does.
- **Sign inversion at L1 → Mi1/Tm3 is real** (opposite-sign calcium). The model has the right sign. What's missing
  is a way for less inhibition to become more output: Mi1/Tm3 sit at a silent rest.
- **Graded vs spiking is not confirmed** by these abstracts. A general review says many fly neurons use graded
  potentials. Behnia et al.'s traces would settle it for these four types.

### Behnia et al. 2014, full text (read 2026-12-15, main text and Methods; Extended Data legends only partly)

Whole-cell current clamp in awake, immobilized flies. Light steps of 1 s from dark (Fig. 2), and 5 s steps
on an intermediate grey background (mean radiance about 250 cd/m²).

| Cell | Light onset | Light offset | Offset/onset ratio (Ext. Data Fig. 1C) |
|---|---|---|---|
| Mi1 | strong transient depolarization | hyperpolarizes below pre-stimulus level | 11% (SEM 3.5) |
| Tm3 | strong transient depolarization | hyperpolarizes below pre-stimulus level | 36.6% (SEM 7.1) |
| Tm1 | hyperpolarizes | depolarizes strongly | 26.1% (SEM 3.8) |
| Tm2 | hyperpolarizes | depolarizes strongly | 17.7% (SEM 2.3) |

- Quote (Fig. 2A): "Both Mi1 and Tm3 responded with a strong, transient depolarization at the onset of a 1 s
  light step, and then transiently hyperpolarized to below pre-stimulus levels at light offset."
- Quote (Fig. 2B): "Tm1 and Tm2 hyperpolarized at light onset, and depolarized strongly at light offset."
- On grey: "All four neurons displayed a sustained response for both brightness increments and decrements."
- **Spikes vs graded: not stated.** The text describes membrane potential, depolarization and voltage only.
- **Resting potential: not reported.** Cells were held near −60 mV with a small current; light responses
  were unchanged "while the potential was in the range of −50mV to −60mV, spanning the likely range of
  physiological resting potentials." The model's rest (−52 mV) is inside that range; its threshold (−45 mV)
  has no counterpart in the paper.
- A tonic-responding class (65% of Mi1, 18% of Tm3) was judged non-physiological and excluded.
- Not direction selective: "the amplitude of these responses was independent of the direction of motion."

**What it settles for the model:** every one of the four cells responds with **both signs**: a
depolarization to its preferred contrast and a hyperpolarization below baseline to the other. In a spiking
unit at silent rest, the hyperpolarizing half can't be expressed, and disinhibition (L1 → Mi1/Tm3) can't
produce the ON depolarization at all. A model that passes the benchmark needs these cells to sit where both
directions change output. That means either graded (non-spiking) output, or a tonic baseline rate
around which spikes go up and down. The paper doesn't choose between them.

Strother et al. 2017: full text not reachable (PubMed cookie wall, cell.com 403; no PMC copy found). Its
abstract-level content stays as in the table above.

### Still to read

1. Strother et al. 2017 full text, if a copy can be found: Mi4 and Mi9 response signs and baseline.
2. A source on spiking in medulla columnar neurons, to choose graded or tonic spiking.

## Lamina monopolar cells (L1-L3): transient light response — checked 2026-12-15

Question: v7 (medulla working point) has no light-off rebound because nothing in the visual path adapts. Is a
transient (high-pass) lamina response supported, and are there numbers to set it?

**Depth of check:** Zheng et al. read to the end of its model section (figures not readable); Rusanen & Weckström
read for about 40% verbatim, the rest only as a summary.

| Source | What it says |
|---|---|
| Zheng et al. 2006, "Feedback network controls photoreceptor output at the layer of first visual synapses in *Drosophila*", *J Gen Physiol* 127:495–510 ([PMC2151524](https://pmc.ncbi.nlm.nih.gov/articles/PMC2151524)) | Drosophila, in vivo intracellular. "LMCs of WT Drosophila responded to photoreceptor depolarizations with a graded and phasic hyperpolarization (Fig. 2 E)"; output "increasingly transient". Mostly via histamine-gated chloride channels. 10 ms pulses only. LMC resting potentials −40 to −70 mV. L1 and L2 not distinguished. No plateau, offset or time-constant numbers in the text. |
| Rusanen & Weckström 2016, "Frequency-selective transmission of graded signals in large monopolar neurons of blowfly *Calliphora vicina* compound eye", *J Neurophysiol* 115:2052–2064 ([PMC4869513](https://pmc.ncbi.nlm.nih.gov/articles/PMC4869513/)) | Blowfly. 250 ms light step (Fig. 2): L1/2 have "faster decay of the response toward the resting level than in the L3 cell"; L3 has "maintained hyperpolarization ... with a pronounced light-off spike". Rest −38.4 ± 3.2 mV (L1/2), −49.3 ± 6.5 mV (L3). Intro (citing prior work): the photoreceptor synapse acts "like a band- or high-pass filter in bright light". Their model attributes high-pass filtering partly to Kd/Ka K⁺ channels. No step-response amplitudes in the text read. |
| Laughlin & Hardie 1978, "Common strategies for light adaptation in the peripheral visual systems of fly and dragonfly", *J Comp Physiol* 128:319–340 (doi 10.1007/BF00679908) | **Not read: paywalled** (Springer login redirect, 2026-12-16; no open copy found). Known here only through citing papers: Juusola et al. 1995 cite it for synaptic adaptation at the photoreceptor → LMC synapse and for a "subtraction mechanism" (via the lamina field potential) that removes low frequencies. Dragonfly LMCs (Laughlin, other paper): on-transient, smaller plateau, positive off-transient. |
| Juusola, Uusitalo & Weckström 1995, "Transfer of graded potentials at the photoreceptor-interneuron synapse", *J Gen Physiol* 105:117–148 ([PMC2216927](https://pmc.ncbi.nlm.nih.gov/articles/PMC2216927)) | Blowfly, in vivo, photoreceptors (R1–6) and LMCs, 300 ms light steps. Read in full as text (figures only through their legends). Photoreceptors: depolarize, "saturated between 55 and 70 mV before gradually attenuating towards the plateau potentials", with "a dip, ~50 ms from the initiation of the light step". LMCs: "transient on-off-phasic polarizations"; dark-adapted on-transients "saturated even with small 2-ms light steps of 200 photons/s", 40–58 mV below rest. "The slowly decaying potentials of the photoreceptors during 300-ms steps were far less obvious in LMC responses." Light-adapted LMC on-transients 7–22 mV, cell to cell. Responses "became more transient as the background was increased" and "rapidly decayed towards the plateau". Off-transients "generally larger than the corresponding on" ones, and grew with background. LMC peaks lag photoreceptor peaks by 0.5–3.5 ms. Time-to-peak of tens of ms (Fig. 3C, 10C; values not in text). |
| Juusola & Hardie 2001, "Light adaptation in *Drosophila* photoreceptors I", *J Gen Physiol* 117:3–25 ([PMC2232468](https://pmc.ncbi.nlm.nih.gov/articles/PMC2232468)) | Drosophila photoreceptors, noise stimuli (no light steps). Read in full as text. Steady depolarization at the brightest background is "39 ± 9% (n = 14) of that of the photoreceptor's maximum impulse response in darkness". Bump duration falls from 50 ms to ~10 ms with adaptation; impulse time-to-peak from ~40 to ~20 ms. No step-response decay time constant. |
| Laughlin & Osorio 1989, "Mechanisms for neural signal enhancement in the blowfly compound eye", *J Exp Biol* 144:113–146 | Blowfly, current clamp. **Abstract only** (pasted by the user 2026-12-17; the PDF host refused automated fetches). "LMCs responded Ohmically to injected current. Voltage-sensitive conductances and feedback mechanisms driven by the potential of a single LMC played a minor role." On-response: "a large and transient conductance increase with a reversal potential close to the maximum response amplitude (30–40mV below dark resting potential)". Off: "The depolarization of the LMC in response to a decrement in light intensity was partially generated by a reduction in direct synaptic input from the photoreceptors. Changes in depolarizing conductances with positive reversal potentials played a secondary role, contributing to large-amplitude responses to dimming or light-off, and to the slow decay of the LMC response to steady illumination." "Antagonism, including lateral antagonism, operated principally by shutting down the direct photoreceptor input, presumably by presynaptic regulation." L2 more affected by lateral antagonism than L1 and L3. Conclusion: "LMCs are essentially passive integrators of a well-regulated direct input from the photoreceptors ... the intrinsic properties of photoreceptor-LMC synapses and presynaptic interactions are primarily responsible for amplification and antagonism." No time constants or off-transient amplitudes in the abstract. |
| Uusitalo, Juusola, Kouvalainen & Weckström 1995a, "Tonic transmitter release in a graded potential synapse", *J Neurophysiol* 74:470–473 (doi 10.1152/jn.1995.74.1.470, PMID 7472349) | Fly, intracellular pre- and postsynaptic recordings. **Abstract only** (NCBI E-utilities, 2026-12-17). "A large presynaptic hyperpolarization after light adaptation, caused by the activation of the electrogenic Na+/K+ pump, drastically reduced the conspicuous postsynaptic dark noise. At the same time, the postsynaptic neurons depolarized, with an increase of input resistance of 5-10 M omega." Noise spectra "suggested that the transmitter release decreased dramatically approximately 12 mV below the resting potential of the presynaptic photoreceptors." LMC responses "increased up to 9 mV with a time constant of recovery of approximately 10 s", via "the negative shift of the reversal potential of the transmitter-gated (mainly Cl-) conductance". Conclusion: "The results strongly suggest that the photoreceptor transmitter release in fly is tonic, even in dark". No fraction of maximal release. |
| Uusitalo, Juusola & Weckström 1995b, "Graded responses and spiking properties of identified first-order visual interneurons of the fly compound eye", *J Neurophysiol* 73:1782–1792 (doi 10.1152/jn.1995.73.5.1782, PMID 7623079) | Fly, intracellular. **Abstract only, truncated by PubMed at 400 words.** "A light-OFF spike was seen in one identified anatomic subtype (L3, n = 6) ... in dark-adapted conditions. Hyperpolarization of the membrane potential by current caused the identified L1 (n = 4), as well as L3 (n = 6), to produce an OFF spike". "In L2 the OFF spike or action potentials could not be elicited." Spikes up to 54 mV, up to 120 impulses/s, ~8 ms. QX-314 (Na⁺ channel blocker) "irreversibly eradicated the spikes and subthreshold depolarizations ... further injections elongated the light-ON responses and decreased or even abolished the light-OFF response." |
| Juusola, French, Uusitalo & Weckström 1996, "Information processing by graded-potential transmission through tonically active synapses", *Trends Neurosci* 19:292–297 (PMID 8799975) | Review, abstract only. Graded-potential synapses have "graded and continuous transmitter release", "multiple active zones, ribbon formations and L-type Ca2+ channels". No fly-specific numbers in the abstract. |
| Dau et al. 2016, *Front Neural Circuits* 10:19 (doi 10.3389/fncir.2016.00019) | Drosophila photoreceptors, *hdc* mutants. Read in full as text (by a fetch agent). Background only: "the communication within the photoreceptor-lamina network is graded and continuous in darkness and light" (citing Laughlin et al. 1987, Juusola et al. 1995, Uusitalo et al. 1995a,b). Its "tonic" claims are about interneuron feedback onto photoreceptors, not dark histamine release. No LMC recordings. ERG on- and off-transients come from L1/L2 (citing Coombe 1986) and are absent in *hdc*. |

**What this supports:** L1/L2 respond transiently (high-pass), with an off-transient, at least in the blowfly. The
direction of the v7 lamina adaptation change is supported. **No source read gives numbers** for plateau-to-peak ratio,
decay time or off-transient size, so the adaptation parameters are unconstrained.

**Added 2026-12-16 (Juusola et al. 1995; Juusola & Hardie 2001):**

- **Where the LMC transient comes from (blowfly).** The photoreceptor itself adapts (a peak, then a slow decay to a
  plateau), but the LMC transient is much faster than that decay and doesn't follow it. So in the blowfly the fast
  LMC on/off transient is made **at the photoreceptor → LMC synapse or in the LMC**, not inherited from the
  photoreceptor's adaptation. Proposed mechanisms in the text: the field-potential "subtraction mechanism" (Laughlin
  & Hardie 1978), and possibly slow desensitization of the histamine-gated Cl⁻ channels ("personal communication",
  so weak evidence).
- **Time scale.** LMC transients peak and decay within tens of ms. The light-step benchmark bins at 100 ms and its
  onset window is 200 ms, so it **can't resolve an LMC-scale transient**. Behnia's medulla transients (Drosophila,
  1 s steps) may be slower; their time course isn't in the text read.
- **Model input.** doomfly drives the photoreceptors with a static, saturating function of light
  (`30·L/(0.02+L)` after 10 ms smoothing, `doom_learning_v6/visual.py`). It has no adaptation: a step gives a flat
  plateau, with no peak and no decay.
- **Numbers that do exist:** Drosophila photoreceptor steady state ≈ 39 ± 9% of the dark maximum (impulse, not
  step, so only a rough peak-to-plateau ratio). Blowfly photoreceptor dip ~50 ms after step onset. No decay time
  constant for either cell class in any text read.

**Added 2026-12-17 (Laughlin & Osorio 1989, abstract only):**

- **The LMC off-depolarization is mainly a drop in direct photoreceptor input.** "Changes in depolarizing
  conductances with positive reversal potentials" (a non-photoreceptor excitatory input) are secondary. LMC
  voltage-gated conductances and self-driven feedback are "minor". This argues against an intrinsic-rebound
  mechanism (the Rusanen & Weckström 2016 K⁺ idea, or the v7 spike-triggered lamina adaptation) as the main source.
- **Inference, not stated in the abstract:** for the off-response to go *above dark rest*, the photoreceptor input
  must fall below its dark level after light-off. That requires input at rest, i.e. tonic transmitter release in the
  dark, which is then reduced (by depletion, adaptation or presynaptic shutdown) after a light period. In doomfly,
  photoreceptor drive is 0 in the dark, so this route is closed (2026-12-17 input-order entry in RESULTS.md).
- **Tonic release in darkness is not yet sourced** in anything read here. It is the next thing to check.

**Added 2026-12-17 (tonic release; Uusitalo et al. 1995a,b):**

- **Tonic release in the dark is sourced** (Uusitalo et al. 1995a, abstract). Fly LMCs show "conspicuous postsynaptic
  dark noise". Hyperpolarizing the photoreceptors removes it, depolarizes the LMCs and raises their input resistance
  by 5–10 MΩ. So in the dark there is an ongoing transmitter-gated (mainly Cl⁻) conductance on the LMCs. Release falls
  "dramatically" ~12 mV below photoreceptor rest, so the dark resting potential sits on the working part of the
  release curve and can move in both directions.
- **Still no size.** The abstracts give no fraction of maximal release at rest, and no dark synaptic conductance as a
  fraction of the light-driven one. A dark drive level in the model would therefore be a free parameter, but its
  existence and sign are sourced.
- **One slow route to an off-overshoot is sourced directly:** after light adaptation, a Na⁺/K⁺-pump hyperpolarization
  of the photoreceptors cuts release below its dark level and depolarizes LMCs. Its time constant is ~10 s, far
  slower than the tens-of-ms LMC off-transient, so it doesn't explain the transient itself.
- **Caveat on "LMCs are passive" (Laughlin & Osorio 1989).** Uusitalo et al. 1995b find voltage-gated Na⁺ channels in
  L1 and L3 (not L2): an L3 light-OFF spike in dark-adapted cells, and blocking Na⁺ channels with QX-314 "decreased
  or even abolished the light-OFF response". So an intrinsic contribution to the off-response is supported for L3
  (and L1 when hyperpolarized). Laughlin & Osorio's "minor role" may refer to recordings or cells where this didn't
  show (unknown from the abstracts).

### Still to read

1. Laughlin & Hardie 1978 needs a library copy (paywalled). Alternatives with possible open full text: Laughlin,
   Howard & Blakeslee 1987 (*Proc R Soc B*, LMC synaptic gain). Laughlin & Osorio 1989: abstract only (2026-12-17),
   full text still wanted for numbers.
2. The rest of Rusanen & Weckström 2016 (verbatim), for any numbers in later figures.
3. Tonic release in the dark: existence sourced (Uusitalo et al. 1995a). Its size relative to light-driven release
   is still wanted. Candidates: the full text of Uusitalo et al. 1995a; Laughlin, Howard & Blakeslee 1987.
