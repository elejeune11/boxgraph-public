"""Fig. 2 (PDF p. 3), panel 'PWV vs Diameter': the line for age 25 yr (6 of 6 from the top).

Read by the shared code in _ws.py (see its docstring for the calibration, how the curve is found and
the intervals). Tick labels matched: x 0-40 mm by 5 (45 hides under the legend frame); y 6-14 m/s by 2.
"""
import importlib.util
from pathlib import Path

SPEC = {'x': [0, 5, 10, 15, 20, 25, 30, 35, 40], 'y': [6, 8, 10, 12, 14], 'index': 5}


def read(image, at):
    spec = importlib.util.spec_from_file_location("charlton2019_ws", Path(__file__).with_name("_ws.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
