"""Fig. S2A (PDF p. 17): elastic modulus along the low-stiffness (10/0.3, green dots) and
high-stiffness (15/1.0, red dots) gradient gels, with SEM error bars (3 gels each).
Read by `read_points` in _kit.py: each blob of the series' colour is one dot with its bar.
The legend's dots (top left, beside "10/0.3" and "15/1.0") are left out by position."""
import importlib.util
from pathlib import Path

SERIES = {"low": {"color": [0, 128, 0]}, "high": {"color": [255, 0, 0]}}


def read_series(image, name):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cfg = {"xlabels": ["200", "400", "600", "800", "1000"],
           "ylabels": ["150", "125", "100", "75", "50", "25"],  # 0 is at the corner with the x axis
           "tol": 110, "min_area": 40, "skip": [[0, 400, 110, 160]], "yfrac": 0.3}
    cfg.update(SERIES[name])
    return m.read_points(image, cfg)
