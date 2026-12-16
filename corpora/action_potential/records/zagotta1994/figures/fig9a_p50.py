"""Fig. 9 A (PDF p. 21), +50 mV: open-duration histogram. See _fig9ab.py.

y ticks: labelled 10, 30, 50, 70 with unlabelled ticks between (20, 40, 60, 80 on the square-root
scale); those at 50 and 60 are not clean ticks at this threshold, so the axis is fitted on 0, 10,
20, 30, 40, 70, 80. x: the axis line thickens toward the right, so only the three left ticks
(origin = 0.01 by the even spacing, 0.1, 1) are clean; the decade length from them carries the
scale to the right (the misfit is reported). The label "+50 mV" is blanked."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig9ab", Path(__file__).with_name("_fig9ab.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    out, _, _ = G.histogram_flat(image, [0, 10, 20, 30, 40, 70, 80], [0.01, 0.1, 1],
                                 label=(230, 780, 390, 1410))
    return out
