"""Fig. 2B (PDF p. 3): maximal force per pillar of islands of MDCK epithelial cells against
pillar spring constant; filled squares with error bars.

Read by `read_points` in the shared code _kit.py (method and intervals in its docstring). CONFIG
holds only what the code cannot find by itself: the printed tick labels matched in order to the
tick marks found (x: 0-200, the 250 label sits on the frame; y: 0-100, the 120 label sits on the
frame), the marker size, and the box of the panel letter to ignore. The hash pins _kit.py: if it
changes, re-check this reading and update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "6dfb65b581f41b148a3d0b6393a9a24ec15d61eb801a5cc27afa6667aec0148d"
CONFIG = {"xlabels": [0, 50, 100, 150, 200], "ylabels": [0, 20, 40, 60, 80, 100],
          "open_px": 28, "marker_px": 37, "exclude": [340, 150, 480, 290]}


def read(image, at):
    if KIT_SHA256 != "DEV" and hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("ghibaudo2008_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_points(image, at, CONFIG)
