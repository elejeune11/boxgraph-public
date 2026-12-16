"""SI Fig. 11a (p. 28): the black boxes, bottom edge of the box, at GLIF levels 2-5 (the four boxes left to
right). Value: difference in AIC (GLIF_n minus GLIF1) of the model's ability to reproduce spike times. See _boxes.py (black boxes; the outliers are dark blue and drop out
of the black mask)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_boxes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_boxes.py"))
_f = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_f)


def read(image, at):
    got = _f.read(image, [str(int(float(a)) - 1) for a in at], "black", "q1", (['-10000', '-8000', '-6000', '-4000', '-2000', '0', '2000', '4000'], '6000', '-12000'))
    for g, a in zip(got, at):
        g["x"] = float(a)
    return got
