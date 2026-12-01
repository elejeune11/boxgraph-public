"""f1g_100: Fig. 1g, black filled points (100 nm), nuclear/cytosolic YAP ratio; read by read_panel in the
shared code _kit.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_fig_kit', Path(__file__).with_name('_kit.py'))
_kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kit)

CONFIG = {
    "ylabels": [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
    "xlabels": [0.1, 1, 10, 100, 1000],
    "series": {"colour": "black", "what": "filled"},
}


def read(image, at):
    return _kit.read_panel(image, at, CONFIG)
