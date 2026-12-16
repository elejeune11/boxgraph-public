"""Fig. 7 (p. 14), Fig. 7, centre column ('comparison'), l_cr/h against the cube root of Ef/Es, main panel: the black line (plane strain). See _f7.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    Fr, x, y, note = F.calibrate_main(image, "l")
    return F.read(image, at, "black", Fr, x, y, note, max_sep=120)
