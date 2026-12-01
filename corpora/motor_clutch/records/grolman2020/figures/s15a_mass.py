"""SI Fig. S15a (PDF p. 20): hydrogel mass at day 0 and day 3, six hatched bars outlined in the
gel's colour (left to right non-binding day 0, day 3, dynamic day 0, day 3, covalent day 0,
day 3), error bars in the same colour, individual gels as markers.  Read by _bars2.py; one
reading per gel, chosen by GEL in the calling file."""
import importlib.util
from pathlib import Path

LABELS = [0, 100, 200, 300, 400, 500, 600]
BARS = {"nb": [(0, 0.0, "black", "black"), (1, 3.0, "black", "black")],
        "dyn": [(2, 0.0, "red", "red"), (3, 3.0, "red", "red")],
        "cov": [(4, 0.0, "blue", "blue"), (5, 3.0, "blue", "blue")]}


def read_gel(image, gel):
    spec = importlib.util.spec_from_file_location("grolman2020_bars2", Path(__file__).with_name("_bars2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_bars(image, LABELS, BARS[gel])
