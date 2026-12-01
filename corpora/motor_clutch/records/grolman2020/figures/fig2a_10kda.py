"""Fig. 2A (PDF p. 3): initial Young's modulus by rheology, bars with error bars, y axis
labelled 0 ... 5 kPa.  Six bars, left to right: Dynamic 5kDa (open), Covalent 5kDa (open),
Non-Binding 10kDa (black), Dynamic 10kDa (red), Dynamic bis-10kDa (open), Covalent 10kDa
(blue).  This reading: the four 10 kDa gels, x = category position (0 covalent, 1 dynamic-bis,
2 dynamic, 3 non-binding)."""
import importlib.util
from pathlib import Path

BARS = [(2, 3.0, True), (3, 2.0, False), (4, 1.0, False), (5, 0.0, False)]


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_bars", Path(__file__).with_name("_bars.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, [0, 1, 2, 3, 4, 5], BARS, cat_count=6, cat_step=2)  # minor ticks stand between the bars
