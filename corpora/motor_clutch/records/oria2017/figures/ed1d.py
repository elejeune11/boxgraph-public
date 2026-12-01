"""ed1d: ED Fig. 1d, black points, nanodot spacing on gels; read by read_panel in the shared code _kit.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_fig_kit', Path(__file__).with_name('_kit.py'))
_kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kit)

CONFIG = {"ylabels": [0, 20, 40, 60, 80, 100, 120, 140, 160], "xlabels": [1, 10, 100], "series": {"colour": "black", "what": "filled"}}


def read(image, at):
    return _kit.read_panel(image, at, CONFIG)
