"""Fig. 4, bottom panel (p. 8): the open circle just under the filled one at about 0.65 uC/cm2 (the step to -10 mV, counted back from the labelled circles), which fig4_model leaves out; read at the centre of its white hole"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.3
    xa = L.Axis([L.tick_col(m, c * k, 1723 * k, 1730 * k) for c in (298, 496, 689, 879, 1071)], [1, 2, 3, 4, 5])
    ya = L.Axis([L.tick_row(m, r * k, 91 * k, 98 * k) for r in (957, 1150, 1340, 1531)] + [L.tick_row(m, 1720 * k, 900 * k, 1040 * k)], [40, 30, 20, 10, 0])
    c0, r0, c1, r1 = int(xa.px(0.5)), int(ya.px(3.5)), int(xa.px(0.8)), int(ya.px(-0.6))
    s = m[r0:r1, c0:c1]
    lab, n = L.ndimage.label(L.ndimage.binary_fill_holes(s) & ~s)
    i = 1 + int(np.argmax(np.bincount(lab.ravel())[1:]))
    r, c = L.ndimage.center_of_mass(lab == i)
    return [L.point(c0 + c, r0 + r, xa, ya, 7, note=f"hole of {int((lab == i).sum())} pixels")]
