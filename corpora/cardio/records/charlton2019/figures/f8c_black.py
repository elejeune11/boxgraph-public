"""Fig. 8C (PDF p. 12): the PPb/(SBPa - DBPa) = PPamp, black series, hollow circles (mean) with error bars (SD).

Read by the shared code in _fig8c.py (see its docstring for the calibration, how the curve is found and
the intervals). Tick labels matched: x 25-75 yr by 10; y 1-2.4 by 0.2 (1 on the bottom spine).
"""
import importlib.util
from pathlib import Path

SPEC = {'x': [25, 35, 45, 55, 65, 75], 'y': [1, 1.2, 1.4, 1.6, 1.8, 2, 2.2, 2.4], 'color': 'black'}


def read(image, at):
    spec = importlib.util.spec_from_file_location("charlton2019_fig8c", Path(__file__).with_name("_fig8c.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
