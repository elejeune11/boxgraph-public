"""Fig. S3D (PDF p. 28): mean spread area (black line) with SEM bar of the seven groups on 9.3 kPa gels: DMSO, CAL, BBS, VBL, VBL+BBS, PTX, PTX+BBS

Read by `read_means_equal_caps` in _kit2.py (method and intervals in its docstring): the mean line
and the SEM caps are drawn equally long. CONFIG holds only what the code cannot find by itself: the
printed tick labels, matched in order to the tick marks found, and the number of groups on the
categorical axis. The black threshold is lowered so the dark grey BBS dots are not taken for lines
(as for Fig. 4B).
"""
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_kit2.py")
CONFIG = {'ylabels': [0, 1000, 2000, 3000, 4000, 5000], 'n': 7, 'black': 45}


def read(image, at):
    spec = importlib.util.spec_from_file_location("prahl2018_kit2", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_means_equal_caps(image, at, CONFIG)
