"""Subject-number scatter plots (Figs. 2, 4, 5 on PDF pp. 4-5): each subject is drawn as its
number in blue (rest) or red (stress), not as a marker. read_numbers in _lortie.py finds the
numbers and takes each point at the number's left edge and vertical middle, MATLAB's text()
default placement. That anchor was checked on Fig. 2, where all 14 red numbers are readable:
their mean x and y (left edge) agree with the printed Table 1 stress RPP means to about 0.1%,
while the glyph centres put x 1.8% too high. A group of numbers drawn over one another (two
subjects) is left out.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_fig", Path(__file__).with_name("_lortie.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read_group(image, x_labels, y_labels, colour):
    cal = F.calibrate(image, x_labels, y_labels)
    return F.read_numbers(image, cal, colour, anchor="left")
