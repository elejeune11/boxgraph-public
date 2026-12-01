"""Fig. 6B (PDF p. 6): histogram of 3T3 cell orientation angles with respect to the stiffest
direction on anisotropic micropillars (number of cells per 10-degree bin, hatched bars).

Read by `read_hist` in the shared code _kit.py (method and intervals in its docstring), at the
bin centres given in `at`. CONFIG holds only what the code cannot find by itself: the printed y
tick labels matched in order to the tick marks found (10-40; 0 and 50 sit on the frame), the
labels under the left and right frame lines (-100, 100; the x axis has no tick marks), and the
largest paper gap between hatching lines inside a bar. The hash pins _kit.py: if it changes,
re-check this reading and update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "6dfb65b581f41b148a3d0b6393a9a24ec15d61eb801a5cc27afa6667aec0148d"
CONFIG = {"x_frame": [-100, 100], "xlabels": [], "ylabels": [10, 20, 30, 40],
          "gap": 30, "outline_px": 16, "tick_w": 30}


def read(image, at):
    if KIT_SHA256 != "DEV" and hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("ghibaudo2008_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_hist(image, at, CONFIG)
