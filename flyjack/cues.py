"""Engineered stimulus encoding: the game computes the hand class, the fly sees a colour field.

The fly does not read cards or add them. The table classifies the player's
hand and shows one large image per class. This is an inferred, engineered
mapping (documented in docs/PROTOCOL.md). Game state chooses the STIMULUS
only; it never chooses, filters or corrects the ACTION.

Images are identical to doomfly's controlled cues (doom_learning_v2.vision
frame_for), so gate results measured with those cues apply to these images.
"""
import numpy as np

WIDTH, HEIGHT = 320, 240

# Hand classes. LOW and HIGH have one dominant action whatever the dealer shows:
#   LOW  = hard total 4-11: hitting can never bust, so HIT is never worse.
#   HIGH = hard total 17-20: STAND is best against every dealer upcard.
#   MID  = everything else (hard 12-16, any soft hand): dealer-dependent.
CLASSES = ('LOW', 'MID', 'HIGH')
DOMINANT = {'LOW': 'HIT', 'HIGH': 'STAND', 'MID': None}

# Default cue set (v0). Chosen from the doomfly v2 assay, where blue half-fields
# recruited distinct KC-gamma-d cells and green did not. Must be re-chosen from
# the gate results before a training campaign; see docs/PROTOCOL.md.
DEFAULT_CUES = {'LOW': 'left_blue', 'MID': 'white', 'HIGH': 'right_blue'}
BLANK = 'black'


def hand_class(player):
    total, soft = player['total'], player['soft']
    if not soft and total <= 11:
        return 'LOW'
    if not soft and 17 <= total <= 20:
        return 'HIGH'
    return 'MID'


def frame_for(label, width=WIDTH, height=HEIGHT):
    f = np.zeros((height, width, 3), dtype=np.uint8)
    if label == 'black':
        return f
    if label == 'green':
        f[:, :, 1] = 255
    elif label == 'white':
        f[:] = 255
    else:
        f[:, :, 2] = 255
        if label == 'left_blue':
            f[:, width // 2:] = 0
        elif label == 'right_blue':
            f[:, :width // 2] = 0
        elif label == 'vertical':
            f[:, (np.arange(width) // 40) % 2 == 0] = 0
        elif label == 'horizontal':
            f[(np.arange(height) // 30) % 2 == 0, :] = 0
        elif label != 'blue':
            raise ValueError(label)
    return f
