"""Fig. 7 (PDF p. 11), panel 'Brachial Diastolic Blood Pressure', simulated (right-hand plot): the solid line (mean), read at its circle markers.

Read by the shared code in _lines.py (see its docstring for the calibration, how the curve is found and
the intervals). Tick labels matched: x [30, 40, 50, 60, 70, 80] yr (20 sits on the left spine); y [60, 65, 70, 75, 80, 85, 90] mmHg.
"""
import importlib.util
from pathlib import Path

SPEC = {'x': [30, 40, 50, 60, 70, 80], 'y': [60, 65, 70, 75, 80, 85, 90], 'n_dash': 2, 'curve': 'solid', 'dash': None, 'markers': True}


def read(image, at):
    spec = importlib.util.spec_from_file_location("charlton2019_lines", Path(__file__).with_name("_lines.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
