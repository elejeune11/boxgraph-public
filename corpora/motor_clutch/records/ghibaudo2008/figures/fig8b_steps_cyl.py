"""Fig. 8B (PDF p. 7): histogram of the angles of the steps of individual 3T3 fibroblasts on an
array of cylindrical micropillars (control; number of steps per 10-degree bin, hatched bars).

Read by `read_hist` in the shared code _kit.py (method and intervals in its docstring), at the
bin centres given in `at`. CONFIG holds only what the code cannot find by itself: the printed y
tick labels (500-3000; 0 sits on the axis line; the bar of the first bin touches the y axis and
hides the lower ticks, so only the 3000 tick and the axis line are used), the
labels under the left and right frame lines (-90, 90), and the largest paper gap between
hatching lines inside a bar. The hash pins _kit.py: if it changes, re-check this reading and
update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "6dfb65b581f41b148a3d0b6393a9a24ec15d61eb801a5cc27afa6667aec0148d"
CONFIG = {"x_frame": [-90, 90], "xlabels": [], "ylabels": [500, 1000, 1500, 2000, 2500, 3000],
          "gap": 40, "outline_px": 12, "tick_w": 30, "y_top_and_axis": True}


def read(image, at):
    if KIT_SHA256 != "DEV" and hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("ghibaudo2008_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_hist(image, at, CONFIG)
