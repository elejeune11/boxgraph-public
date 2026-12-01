"""Fig. 5A (PDF p. 8): FMI of U87, T98G, MDA-MB-231 and HT1080 cells on the soft, medium and stiff
regions, with SE error bars; 12 touching bars, four per region in the legend's order.
Read by `read_bars_fill` in _kit.py. x is the region index: 1 soft, 2 medium, 3 stiff."""
import importlib.util
from pathlib import Path


def read_line(image, k):
    """Bars of the k-th cell line in the legend (0 U87, 1 T98G, 2 MDA231, 3 HT1080)."""
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cfg = {"ylabels": ["0.20", "0.15", "0.10", "0.05", "0"], "n_bars": 12,
           "keep": [(k, 1), (4 + k, 2), (8 + k, 3)], "sat": 30}
    return m.read_bars_fill(image, cfg)
