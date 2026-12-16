"""Fig. 3 (PDF p. 5): resting and hyperemic Tmn, women and men. Four touching bars, left to right:
women resting (dark red), women hyperemic (light red), men resting (dark blue), men hyperemic (light
blue), as the labels inside the bars read. Read by _bars.py with tick labels 0, 0.25, ..., 1.5 s.

`series` picks the resting bars (1st and 3rd) or the hyperemic bars (2nd and 4th) and renumbers them
x = 1 women, 2 men.
"""
import importlib.util
from pathlib import Path


def read_series(image, series):
    spec = importlib.util.spec_from_file_location("kobayashi2015_bars", Path(__file__).with_name("_bars.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    bars = mod.read_bars(image, [0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5],
                         ["women resting", "women hyperemic", "men resting", "men hyperemic"])
    pick = bars[0::2] if series == "resting" else bars[1::2]
    out = []
    for k, rec in enumerate(pick, start=1):
        rec = dict(rec)
        rec["x"] = float(k)
        out.append(rec)
    return out
