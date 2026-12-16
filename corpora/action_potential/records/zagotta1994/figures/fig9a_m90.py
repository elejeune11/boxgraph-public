"""Fig. 9 A (PDF p. 21), -90 mV: open-duration histogram (tail openings, 140 mM K+). See _fig9ab.py.

y ticks 0, 10, 20 (square-root axis). x ticks: five pointing down, evenly spaced (593 px apart);
the four right ones are labelled 0.1, 1, 10, 100 and the one at the axis origin, unlabelled, is
0.01 by that spacing (the fit's misfit checks it). The voltage label "-90 mV" lies inside the plot
above the left bars and is blanked before the bars are looked for."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig9ab", Path(__file__).with_name("_fig9ab.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    out, _, _ = G.histogram_flat(image, [0, 10, 20], [0.01, 0.1, 1, 10, 100], label=(250, 740, 420, 1340))
    return out
