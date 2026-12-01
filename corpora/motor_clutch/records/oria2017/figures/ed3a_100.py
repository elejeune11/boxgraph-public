"""ed3a_100: ED Fig. 3a, black points (100 nm), phospho-paxillin; read by read_panel in the shared code _kit.py (method and intervals in its docstring)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location('oria2017_fig_kit', Path(__file__).with_name('_kit.py'))
_kit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kit)

CONFIG = {"ylabels": [0, 1, 2, 3, 4, 5, 6], "xlabels": [0.1, 1, 10, 100], "xticks_used": 4, "series": {"colour": "black", "what": "filled"}}


def read(image, at):
    return _kit.read_panel(image, at, CONFIG)
