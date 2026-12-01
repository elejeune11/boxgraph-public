"""Fig. 8A and 8H (PDF p. 10): pairs of touching bars, control (green) then CK-666 (red), with SE
error bars. Read by `read_bars_fill` in _kit.py. x is the group index: in 8A 1 soft, 2 medium,
3 stiff; in 8H 1 blebbing, 2 lamellipodia/filopodia, 3 both."""
import importlib.util
from pathlib import Path

LABELS = {"8a": ["0.12", "0.10", "0.08", "0.06", "0.04", "0.02", "0"],
          # 8H: the 0 tick is hidden (the x axis does not reach the y axis); the 100 tick is drawn
          # about 16 px (1 %) off the even spacing of 80..20, so it is left out of the calibration
          "8h": [None, "80", "60", "40", "20"]}


def read_series(image, panel, k):
    """k = 0 control (first of each pair), 1 CK-666 (second)."""
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cfg = {"ylabels": LABELS[panel], "n_bars": 6, "keep": [(k, 1), (2 + k, 2), (4 + k, 3)], "sat": 60}
    return m.read_bars_fill(image, cfg)
