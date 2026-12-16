"""Fig. 5 (p. 9): the thin dark slate blue line (Scnn1a-Tg2), at GLIF levels 1-5. See _fig5.py.

The line is picked by its colour, (72, 61, 139): the plotted colour of the Scnn1a-Tg2 line; it is the
only line of that colour in the panel, and the Fig. 2 key (p. 6) shows Scnn1a-Tg2 in the matching
shade. The colour value is the pixel colour in this image (born-digital, flat colours).
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_fig5", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    return _f.read_thin(image, at, (72, 61, 139))
