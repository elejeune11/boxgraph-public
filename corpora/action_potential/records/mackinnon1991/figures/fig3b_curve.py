"""Fig. 3b (p. 3): the theory curve (Eq. 5 with the Fig. 3a parameters), traced from seeds
at about 10, 35, 75, 150, 300 and 450 nM (the line is broken at the blanked squares). See _f3b.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f3b", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f3b.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, seeds=[(528, 1725), (704, 1214), (975, 914), (1510, 758), (2564, 648), (3618, 613)])
