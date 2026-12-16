"""Fig. 1, right (PDF p. 7): cross-sectional area along the aortic inlet branch, the blue line
("Area from MISR", pi times the maximum inscribed sphere radius squared).

Read by the shared code in _panel.py (frame, outward tick marks, colour classes, intervals), with
this figure's own colours: pure red (hue below 10 or above 345 deg) and pure blue (225-255 deg).
Tick labels matched: x ["Inlet", 2, 4] cm, the label "Inlet" taken as branch path 0 (the start of
the branch, as the caption says); y [6, 5, 4, 3] cm^2.
"""
import importlib.util
from pathlib import Path

SPEC = {"curve": "misr", "x": [0, 2, 4], "y": [6, 5, 4, 3], "tick_min": 6,
        "bands": {"slicing": [(0, 10), (345, 360)], "misr": [(225, 255)]}}


def read(image, at):
    spec = importlib.util.spec_from_file_location("pfaller2022_panel", Path(__file__).with_name("_panel.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, SPEC)
