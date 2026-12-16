"""Fig. 9 A (PDF p. 21), 0 mV: open-duration histogram. See _fig9ab.py.

y ticks: labelled 0, 10, 30, 50, with unlabelled ticks between them that fall where 20, 40, 60
belong on the square-root scale; the tick at 30 runs into its label's glyphs and is not a clean
tick, so the axis is fitted on 0, 10, 20, 40, 50, 60 (the misfit checks the assignment). x ticks
as in fig9a_m90.py (origin tick = 0.01 by the even decade spacing). The label "0 mV" is blanked."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig9ab", Path(__file__).with_name("_fig9ab.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    out, _, _ = G.histogram_flat(image, [0, 10, 20, 40, 50, 60], [0.01, 0.1, 1, 10, 100],
                                 label=(230, 800, 400, 1250))
    return out
