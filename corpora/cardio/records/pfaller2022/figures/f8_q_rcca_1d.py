"""Fig. 8 (PDF p. 15): Right common carotid, flow (bottom row): the dash-dot orange line (1D).

Read by the shared code in _panel.py (see its docstring for the calibration, the colour classes and
the intervals). Tick labels matched (this row's labels are printed left of its first panel, this
column's below its bottom panel): x [0.0, 0.25, 0.5]; y [7.5, 5.0, 2.5, 0.0].
"""
import importlib.util
from pathlib import Path

SPEC = {"curve": "1D", "x": [0.0, 0.25, 0.5], "y": [7.5, 5.0, 2.5, 0.0]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("pfaller2022_panel", Path(__file__).with_name("_panel.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
