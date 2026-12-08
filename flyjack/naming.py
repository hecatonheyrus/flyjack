"""Neuron names and groups for inspection output, following Hoeller et al. 2026.

Hoeller, Zhao, Nern, Rogers, Romani & Reiser, "The organization of visual pathways in the
Drosophila brain", Cell 189:5552 (2026), doi:10.1016/j.cell.2026.08.014 (~/doomfly/mmc11.pdf).
The paper sorts optic-lobe neurons into visual-input neurons, visual interneurons (VINs),
visual centrifugal neurons (VCNs) and visual projection neurons (VPNs), and calls the rest
central-brain neurons (CBNs). Those groups follow the MaleCNS superclass annotation, mapped
below. Its finer labels (layer, pathway classes oc1-oc9 / cc1-cc10, and which CBNs are
visual, VCBNs) are computed results in its Tables S1 and S3, which are not available here,
so they are not assigned.

Labels are for reading output only; nothing in the model or the decoder uses them.
"""

PAPER_GROUP = {
    'ol_sensory': 'visual input',
    'ol_intrinsic': 'VIN',
    'visual_projection': 'VPN',
    'visual_projection_tbc': 'VPN',
    'visual_centrifugal': 'VCN',
    'descending_neuron': 'DN',
    'descending_neuron_tbc': 'DN',
}


def paper_group(superclass):
    if not superclass:
        return 'unannotated'
    if superclass in PAPER_GROUP:
        return PAPER_GROUP[superclass]
    if superclass.startswith('cb_'):
        return 'CBN'
    return superclass  # VNC, ascending, enteric etc.: outside the paper's scope, kept as annotated
