"""Fig. 7 (p. 14), Fig. 7, centre column ('comparison'), l_cr/h against the cube root of Ef/Es, upper-left inset (zoom near 3): the black line (plane strain). See _f7.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    Fr, x, y, note = F.calibrate_inset(image, 2.75, 3.25, 11, 14, False)
    return F.read(image, at, "black", Fr, x, y, note)
