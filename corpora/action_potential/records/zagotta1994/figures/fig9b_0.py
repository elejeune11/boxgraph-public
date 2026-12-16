"""Fig. 9 B (PDF p. 21), 0 mV: closed-duration histogram. See _fig9ab.py.

y ticks 0, 50, 100, 150 (square-root axis); x ticks as in fig9a_m90.py (origin tick = 0.01 by the
even decade spacing). The label "0 mV" is blanked."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig9ab", Path(__file__).with_name("_fig9ab.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    out, _, _ = G.histogram_flat(image, [0, 50, 100, 150], [0.01, 0.1, 1, 10, 100], label=(280, 2600, 425, 3040))
    return out
