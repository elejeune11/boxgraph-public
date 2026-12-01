"""Fig. S1 (PDF p. 16): stiffness (elastic modulus) of the fibronectin-conjugated gradient gel along
the gradient, the red open circles with their SD error bars (left axis, kPa). Read by
`read_points` in _kit.py (method in its docstring). Positions are snapped to the 150 um grid
of the x tick marks on which the points are plotted (the read position is kept in each note)."""
import importlib.util
from pathlib import Path

CONFIG = {"xlabels": ["150", "300", "450", "600", "750", "900", "1050", "1200"],
          "ylabels": ["25", "20", "15", "10", "5", "0"],
          "color": [230, 30, 30], "tol": 110, "min_area": 60, "snap": 150, "at_ticks": True}


def read(image, at):
    spec = importlib.util.spec_from_file_location("duchez_kit", Path(__file__).with_name("_kit.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_points(image, CONFIG)
