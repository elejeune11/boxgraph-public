"""Fig. 4F (PDF p. 5): the yellow bar marking the mean nearest-neighbour distance in each of the
three histograms, left to right non-binding, dynamic, covalent (x = 3, 2, 0, the gel positions
used for Fig. 5B).  The crop holds all three panels; each is calibrated on its own x ticks
(_fig4f.py).  The y labels are needed only to find each panel's axes."""
import importlib.util
from pathlib import Path

LABELS = [[0, 200, 400, 600, 800, 1000], [0, 1200, 2400, 3600, 4800, 6000], [0, 1200, 2400, 3600, 4800, 6000]]
XVALS = [3.0, 2.0, 0.0]


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_fig4f", Path(__file__).with_name("_fig4f.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.means(image, LABELS, XVALS)
