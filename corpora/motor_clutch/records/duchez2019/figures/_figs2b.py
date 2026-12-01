"""Fig. S2B (PDF p. 17): U87 FMI on the low-stiffness (10/0.3, green) and high-stiffness (15/1.0,
red) gradient gels in the softer, stiffer and stiffest regions, with SEM error bars.
Read by `read_bars_fill` in _kit.py. x is the region index: 1 softer, 2 stiffer, 3 stiffest."""
import importlib.util
from pathlib import Path


def read_series(image, k):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cfg = {"ylabels": ["0.16", "0.14", "0.12", "0.10", "0.08", "0.06", "0.04", "0.02", "0"],
           "n_bars": 6, "keep": [(k, 1), (2 + k, 2), (4 + k, 3)], "sat": 60,
           "probe": 40}  # the bars' outline is thick at the zero line: sample the fill above it
    return m.read_bars_fill(image, cfg)
