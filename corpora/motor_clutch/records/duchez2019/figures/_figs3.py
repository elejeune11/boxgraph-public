"""Fig. S3 (PDF p. 18): BJ-5ta fibroblast FMI along (solid bars) and perpendicular to (stippled bars)
the gradient on the soft, medium and stiff regions, with SEM error bars. Read by `read_bars` in
_kit.py (black-outlined bars). x is the region index: 1 soft, 2 medium, 3 stiff."""
import importlib.util
from pathlib import Path

YLABELS = ["0.10", "0.05", "0", "-0.05"]


def read_series(image, k):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cfg = {"ylabels": YLABELS, "n_bars": 6, "keep": [(k, 1), (2 + k, 2), (4 + k, 3)], "error_bars": True}
    return m.read_bars(image, cfg)
