"""Fig. 2 (PDF p. 3), panel 'Reverse Flow Volume': the second dashed line from the top (mean + 1 SD).

Read by the shared code in _lines.py (see its docstring for the calibration, how the curve is found and
the intervals). Tick labels matched: x [30, 40, 50, 60, 70] yr; y [-0.5, 0, 0.5, 1, 1.5, 2] mL.
"""
import importlib.util
from pathlib import Path

SPEC = {'x': [30, 40, 50, 60, 70], 'y': [-0.5, 0, 0.5, 1, 1.5, 2], 'n_dash': 4, 'curve': 'dash', 'dash': 1}


def read(image, at):
    spec = importlib.util.spec_from_file_location("charlton2019_lines", Path(__file__).with_name("_lines.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
