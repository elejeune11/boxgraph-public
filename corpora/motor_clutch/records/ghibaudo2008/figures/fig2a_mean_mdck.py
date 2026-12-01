"""Fig. 2A (PDF p. 3): mean force per pillar of islands of MDCK epithelial cells against pillar
spring constant; filled squares with error bars.

Read by `read_points` in the shared code _kit.py (method and intervals in its docstring). CONFIG
holds only what the code cannot find by itself: the printed tick labels matched in order to the
tick marks found (x: 50-200, the 0 label is not printed; y: 5-25), the marker size, and the box
of the panel letter to ignore. The hash pins _kit.py: if it changes, re-check this reading and
update KIT_SHA256.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit.py")
KIT_SHA256 = "6dfb65b581f41b148a3d0b6393a9a24ec15d61eb801a5cc27afa6667aec0148d"
CONFIG = {"xlabels": [50, 100, 150, 200], "ylabels": [5, 10, 15, 20, 25],
          "open_px": 28, "marker_px": 37, "exclude": [390, 150, 560, 300]}


def read(image, at):
    if KIT_SHA256 != "DEV" and hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_kit.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("ghibaudo2008_kit", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_points(image, at, CONFIG)
