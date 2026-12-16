"""Fig. 7 (p. 14), Fig. 7, centre column ('comparison'), g_cr against Ef/Es, inset (zoom near Ef/Es = 10): the black line (plane strain). See _f7.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_f7", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f7.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    Fr, x, y, note = F.calibrate_inset(image, 8, 12, 0.12, 0.16, True)
    return F.read(image, at, "black", Fr, x, y, note)
