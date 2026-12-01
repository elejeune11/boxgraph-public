"""Fig. 5 (PDF p. 7): the printed axis labels and label regions of the six panels, for reading the
open squares (data of Evans et al., ref. 9) with their error bars. Used by fig5a_data.py ...
fig5f_data.py, one per panel, which pin this file and _bw.py by their hashes.

Panel E's 150 tick is hidden under a marker, so its x labels skip it. `blank` covers the panel's
'jump / ramp' text inside the plot box.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_bw.py")
SHARED_SHA256 = "9604f20c07dd690861803c91856ecbe49faf7771bb23cd0f9136c6bd0ac9b1b7"

X5 = [0, 50, 100, 150, 200]
BASE = {"kind": "markers", "squares": True, "error_bars": True, "tick_min": 16, "marker": 64}
PANELS = {
    "A": dict(BASE, x=X5, y=[20, 10, 0], blank=[[520, 0, 1760, 400]]),
    "B": dict(BASE, x=X5, y=[100, 50, 0], blank=[[440, 0, 1700, 400]]),
    "C": dict(BASE, x=X5, y=[150, 100, 50, 0], blank=[[460, 0, 1700, 360]]),
    "D": dict(BASE, x=X5, y=[60, 40, 20, 0], blank=[[520, 0, 1730, 380]]),
    "E": dict(BASE, x=[0, 50, 100, 200], y=[150, 100, 50, 0], blank=[[330, 0, 1400, 400]]),
    "F": dict(BASE, x=X5, y=[150, 100, 50, 0], blank=[[460, 0, 1700, 380]]),
}


def read_panel(image, at, panel):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_bw.py changed; re-check these readings and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("pereverzev2005_bw", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_spec(image, at, PANELS[panel])
