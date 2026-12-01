"""Fig. 3 (PDF p. 4): mean force of 3T3 fibroblasts on continuous polyacrylamide gels, computed
by the authors from earlier studies (refs. 13, 38), against the gel's Young's modulus: grey
filled circles with grey error bars.

Read by `read_points` in the shared code _kit.py (method and intervals in its docstring). CONFIG
holds only what the code cannot find by itself: the printed tick labels matched in order to the
tick marks found (x: 20-160; y: 4-16), the marker colour class (grey) and size. The hash pins
_kit.py: if it changes, re-check this reading and update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "6dfb65b581f41b148a3d0b6393a9a24ec15d61eb801a5cc27afa6667aec0148d"
CONFIG = {"xlabels": [20, 40, 60, 80, 100, 120, 140, 160], "ylabels": [4, 8, 12, 16],
          "open_px": 44, "marker_px": 66, "tick_w": 30, "marker": "grey", "grey": (75, 160)}


def read(image, at):
    if KIT_SHA256 != "DEV" and hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("ghibaudo2008_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_points(image, at, CONFIG)
