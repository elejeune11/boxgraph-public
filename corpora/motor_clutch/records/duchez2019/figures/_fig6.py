"""Fig. 6 (PDF p. 8): U87 cells on the soft region, ensemble mean over time of (A) FMI and
(B) displacement, parallel to the gradient (dark open squares, with error bars) and
perpendicular (lighter open triangles). Read by `read_timeseries` in _kit.py at each hour.
Squares are the dark grey ink (grey < 150); triangles the lighter grey (150-222) away from
the dark ink. The triangles' error bars run along the same columns as the squares' and cross
them, so they are not read."""
import importlib.util
from pathlib import Path

# the y tick at 0 lies under the blue zero line, so it is not among the ticks found
PANELS = {"a": {"xlabels": ["5", "10", "15", "20"], "ylabels": ["0.15", "0.1", "0.05", "-0.05"]},
          "b": {"xlabels": ["5", "10", "15", "20"],
                "ylabels": ["80", "60", "40", "20", "-20", "-40"]}}
SERIES = {"parallel": {"grey": (0, 150), "shape": "square", "error_bars": True},
          "perpendicular": {"grey": (150, 222), "shape": "triangle", "error_bars": False}}


def read_panel(image, at, panel, series):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    cfg = dict(PANELS[panel], **SERIES[series], marker_px=46, band=40, axis_thr=180)
    return m.read_timeseries(image, at, cfg)
