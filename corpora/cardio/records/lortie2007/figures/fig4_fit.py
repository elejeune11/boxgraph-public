"""Fig. 4 (PDF p. 5): 82Rb K1 against 13N-ammonia MBF; the solid black line, the best fit
K1 = (1 - 0.77 e^(-0.63/MBF)) MBF. The black line is the dark, colourless ink (the dotted 95%
bounds are light grey, the subject numbers blue and red). Where a glyph covers the line (near
MBF 0.7 and 2.3-2.8) the longest dark run in the column is still the line. See _lortie.py.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig", Path(__file__).with_name("_lortie.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

X_LABELS = [0, 1, 2, 3, 4]
Y_LABELS = [0, 1, 2, 3, 4]


def read(image, at):
    cal = F.calibrate(image, X_LABELS, Y_LABELS)
    return F.read_line(image, cal, F.black_mask(image), at, skip_ticks=True)
