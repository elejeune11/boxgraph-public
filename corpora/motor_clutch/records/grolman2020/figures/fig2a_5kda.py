"""Fig. 2A (PDF p. 3): as fig2a_10kda.py; this reading: the two 5 kDa gels (open bars, the
first two from the left), x = category position (0 covalent, 2 dynamic)."""
import importlib.util
from pathlib import Path

BARS = [(0, 2.0, False), (1, 0.0, False)]


def read(image, at):
    spec = importlib.util.spec_from_file_location("grolman2020_bars", Path(__file__).with_name("_bars.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read(image, [0, 1, 2, 3, 4, 5], BARS, cat_count=6, cat_step=2)  # minor ticks stand between the bars
