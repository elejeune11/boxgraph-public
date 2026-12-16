"""Fig. 5 (p. 9): the thin indian red line (Htr3a), at GLIF levels 1-5. See _fig5.py.

The line is picked by its colour, (205, 92, 92): the plotted colour of the Htr3a line; it is the
only line of that colour in the panel, and the Fig. 2 key (p. 6) shows Htr3a in the matching
shade. The colour value is the pixel colour in this image (born-digital, flat colours).
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_thin(image, at, (205, 92, 92))
