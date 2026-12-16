"""Fig. 1 (p. 2): the 1:1 mixture fitted curve (thin, partly dash-dotted), traced from a
seeds at about 70, 20, 12 and 5 nM (the line is broken where markers were blanked). See _f1.py."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("mackinnon1991__f1", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_f1.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def read(image, at):
    return F.read_curve(image, at, seeds=[(3049, 1836), (1317, 1450), (1036, 1190), (793, 800)], thr=200)
