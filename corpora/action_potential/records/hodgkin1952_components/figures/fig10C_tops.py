"""Fig. 10 C: the tops of the tails of inward current after 51 mV pulses of different
durations (five tails; the earliest, near 0.11 msec, merges with the rising envelope and is
not read)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig10tops", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig10tops.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)

SEEDS = [(5015, 1180, 40), (5090, 920, 40),(5242, 375), (5775, 195), (6787, 1000)]


def read(image, at):
    return F.read_tops(image, "C", (4700, 1482), SEEDS)
