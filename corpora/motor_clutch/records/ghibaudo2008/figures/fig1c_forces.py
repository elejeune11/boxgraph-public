"""Fig. 1C (PDF p. 3): typical distribution of the traction forces under one 3T3 fibroblast on
pillars of k = 8 nN/um over one hour (number of pillar-frames per 0.2 nN bin, hatched bars).

Read by `read_hist` in the shared code _kit.py (method and intervals in its docstring), at the
bin centres given in `at`. CONFIG holds only what the code cannot find by itself: the y tick
labels matched in order to the tick marks found (1000 and 3000: the unlabelled ticks halfway
between the printed 0, 2000 and 4000; the 2000 tick runs into its label and is not found; ticks
point outwards), the
labels under the left and right frame lines (0, 8), and the largest paper gap between hatching
lines inside a bar. The hash pins _kit.py: if it changes, re-check this reading and update
KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "6dfb65b581f41b148a3d0b6393a9a24ec15d61eb801a5cc27afa6667aec0148d"
CONFIG = {"x_frame": [0, 8], "xlabels": [], "ylabels": [1000, 3000], "y_ticks_out": True,
          "tick_len": (6, 70), "gap": 30, "outline_px": 14, "tick_w": 30}


def read(image, at):
    if KIT_SHA256 != "DEV" and hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("ghibaudo2008_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_hist(image, at, CONFIG)
