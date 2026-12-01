"""Fig. 1B right (PDF p. 3): relative CD44 density of each of the eight cell lines (bars; x = cell
line 1 KO line 1, 2 KO line 2, 3 WT line 1, 4 WT line 2, 5 KO+CD44 line 1, 6 KO+CD44 line 2,
7 WT+CD44 line 1, 8 WT+CD44 line 2, as labelled under the bars). Each line is the interval between
two x ticks; the bar is any saturated colour standing on the axis. The KO lines show no bar.
Method and intervals: _kit2.py (read_bar_categories)."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 3, 6, 9, 12, 15], "yband": [0, 0.4], "bins": [1, 2, 3, 4, 5, 6, 7, 8]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit2", Path(__file__).with_name("_kit2.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_bar_categories(image, at, CONFIG)
