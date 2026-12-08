# Provenance and third-party material

- **Blackjack engine**: the author's own project at `~/claude/blackjack` (`engine/`).
  Not copied into this repository. `bridge/build.sh` bundles it into the ignored
  `bridge/build/` and records the engine commit, uncommitted-file count, a digest of
  its TypeScript sources and the bundle digest in `bridge/build/provenance.json`.
  Every run's manifest includes that record.
- **Brain model**: the doomfly repository (`~/doomfly`), imported at run time, not
  copied. Its commit and dirty state are recorded per run. Doomfly's licences and
  third-party notices apply to it.
- **Connectome**: MaleCNS v1.0 (male-cns.janelia.org), downloaded by doomfly and
  checked against `data-provenance/malecns_v1/source.lock.json`. Not redistributed.
- **Paper used for interpretation**: Hoeller et al., The organization of visual
  pathways in the Drosophila brain, Cell 189 (2026) 5552–5570,
  doi:10.1016/j.cell.2026.08.014 (CC BY). Not redistributed.
