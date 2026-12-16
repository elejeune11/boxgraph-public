"""Fig. 10 A: the tops of the tails of inward current after 32 mV pulses of different
durations (the six tails that stand clear of the envelope; the two earliest, near 0.2 and
0.27 msec, merge with the rising envelope and are not read)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10tops", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10tops.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

SEEDS = [(945, 880), (1350, 512), (1805, 625), (2470, 982), (2962, 1180), (3662, 1350)]


def read(image, at):
    return F.read_tops(image, "A", (150, 1495), SEEDS)
