"""Fig. 9B (PDF p. 13), the bars under 'Stiffness Index, SI': relative sensitivity index I [%] to HR, SV, duration of systole, large artery diameter, PWV and peripheral vascular resistance (bars 1-6).

Read by the shared code in _fig9b.py (see its docstring for the calibration, how the curve is found and
the intervals). Tick labels matched: y [-10, 10, 20] % (0 lies under the zero line).
"""
import importlib.util
from pathlib import Path

SPEC = {'y': [-10, 10, 20]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("charlton2019_fig9b", Path(__file__).with_name("_fig9b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
