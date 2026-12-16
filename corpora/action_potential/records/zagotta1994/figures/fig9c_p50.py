"""Fig. 9 C (PDF p. 21), +50 mV panel: the cumulative first-latency curve. See _fig9c.py.

In this panel the x axis line slants down by about 15 px toward the right, so beyond about 10 ms
its lower edge lies below the row where the axis is found and reads as 6-20 px of "tick" in every
column, which joins neighbouring ticks into one group. Ticks are therefore taken as ink running
at least 30 px below the axis (the printed ticks run 80-100 px); all six, 0 to 50 ms, are then
found."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig9c", Path(__file__).with_name("_fig9c.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.read_curve(image, at, min_tick=30)
